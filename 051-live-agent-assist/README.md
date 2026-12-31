# Live agent assist

> **Reading this in VS Code, Notepad or TextEdit?** You're looking at the raw text, full of symbols like `#`, `**`, `|` and `` ``` ``. In **VS Code**, press **Ctrl + Shift + V** (Mac: **Cmd + Shift + V**) to see the formatted page, with real headings, bold text, tables and clickable links. On GitHub the page is formatted automatically.

Show a call-centre agent live captions and a short suggestion from your own playbook while the customer is still talking.

> **See the result first:** the [test run in Step 4](#step-4-do-a-test-run) shows the captions of a sample call and the suggestions that appear.

| | |
|---|---|
| **Time needed** | About 15 minutes the first time |
| **Difficulty** | Advanced. No coding needed to run it |
| **Language of the sample** | Hindi, with English words mixed in. See [Which languages does this work with?](#which-languages-does-this-work-with) |
| **What else you need** | A web browser, which you already have |

## Contents

1. [What this does, in plain words](#what-this-does-in-plain-words)
2. [Which languages does this work with?](#which-languages-does-this-work-with)
3. [What's in this folder](#whats-in-this-folder)
4. [Before you start (one time only)](#before-you-start-one-time-only)
5. [How to copy the commands in this guide](#how-to-copy-the-commands-in-this-guide)
6. [Run it, step by step](#run-it-step-by-step)
7. [Make it your own](#make-it-your-own)
8. [Use it on live calls](#use-it-on-live-calls)
9. [If something goes wrong](#if-something-goes-wrong)
10. [How it works, in one picture](#how-it-works-in-one-picture)
11. [For developers: how the code works](#for-developers-how-the-code-works)
12. [Privacy](#privacy)
13. [Next steps](#next-steps)
14. [Common questions](#common-questions)

## What this does, in plain words

New agents often struggle on live calls and only get help afterwards. This program helps during the call. It listens to both sides, finds the right page of your **playbook** (your notes on how to handle each situation) and shows the agent what to do and what to say.

**You give it two things:**

| What | What's in it | Example |
|---|---|---|
| [samples/call_002.wav](samples/call_002.wav) | A recorded call with the agent on the left and the customer on the right, played as if it were live. | `मेरे क्रेडिट कार्ड से 2999 रुपये कट गए हैं, पर मैंने कुछ नहीं खरीदा।` ("2,999 rupees were taken from my credit card, but I didn't buy anything.") |
| [samples/playbook/](samples/playbook) | What to do in each situation, with the words customers use for it. | [card-dispute.md](samples/playbook/card-dispute.md) |

| Step | What happens | Which Gnani service does it |
|---|---|---|
| 1 | Both sides become captions as they speak. | **Prisma**, Gnani's speech-to-text service |
| 2 | Each customer sentence is matched to your playbook. | None. It happens on your computer |
| 3 | The matching page becomes one short tip and a line to say. If it doesn't fit, nothing is shown. | **Evon**, Gnani's AI writing model |
| 4 | If you want, the tip is whispered into the agent's headset. | **Timbre 3**, Gnani's text-to-speech service |

**You get:**

| You get | What it is |
|---|---|
| A live web page | Captions and suggestion cards, on the agent's screen. |
| `call_002_assist.jsonl` | A log of the captions and suggestions, with personal numbers hidden. |

The customer never hears or sees the suggestions.

## Which languages does this work with?

| What | Which languages | What to expect |
|---|---|---|
| The call | Prisma works out the Indian language by itself, mixed with English or not. | **Tested with a Hindi call.** Others are not tested. |
| The suggestions | Hindi, or add `--language` with `hi-IN`, `en-IN`, `ta-IN`, `te-IN`, `kn-IN`, `ml-IN`, `mr-IN`, `pa-IN`, `bn-IN` or `gu-IN`. | **Tested in Hindi.** Others are not tested. |
| The playbook | Instructions in English, and a `Keywords:` line in every language and script your customers use. | Tested with Hindi and Hinglish keywords. |

**Why is the sample in Hindi?** Many bank and card support calls in India are in Hindi, with English words like "credit card" and "EMI" mixed in.

## What's in this folder

| File | What it is | Do you need to change it? |
|---|---|---|
| [agent_assist.py](agent_assist.py) | **The program itself.** You run this. | No |
| [samples/playbook/](samples/playbook) | **The playbook:** four short files on card disputes, refunds, EMIs and fraud. | **Yes**, to use your own ([how](#write-your-own-playbook)) |
| [samples/call_002.wav](samples/call_002.wav) | **The sample call**, 35 seconds. Timbre 3 voices, not real people. | No |
| [samples/call_002.ref.txt](samples/call_002.ref.txt) | The words of the call, used by the test run. | No |
| [pii.py](pii.py) | Finds and hides personal details. You never run it yourself. | No |
| [gnani.py](gnani.py) | **Shared code** the program uses to talk to Prisma, Evon and Timbre. You never run it yourself. | No |
| [.env.example](.env.example) | **A template for your private API key.** You copy it to a file called `.env`. | **Yes, once** ([Step 3](#step-3-add-your-api-key)) |
| [requirements.txt](requirements.txt) | The list of Python add-ons this program needs. | No |
| [tests/](tests) and [TESTING.md](TESTING.md) | An automatic check and a checklist, for people who change the code ([how](#test-your-changes)). | No |
| `out/` | Appears after your first run. The log of each call is saved here. Test runs are kept apart, in `out/dry-run`. | No |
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

- **Windows:** open this folder (`051-live-agent-assist`) in File Explorer. Click the address bar at the top, type `powershell` and press **Enter**. A blue or black window opens, already inside this folder.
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

This runs the whole program with the sample files and pretend versions of Gnani's services. **Nothing is sent to Gnani**, and you don't need a key for this step. The part that makes it a test is `--dry-run` at the end. The playbook search is real, so you can see which page each customer sentence finds.

**Windows:**

```powershell
python agent_assist.py samples/call_002.wav --dry-run
```

**Mac:**

```bash
python3 agent_assist.py samples/call_002.wav --dry-run
```

**You should see** the captions, then the suggestions:

```text
     1.1s    agent: नमस्ते, सुरक्षा फाइनेंस में आपका स्वागत है। यह कॉल रिकॉर्ड की जा रही है।
     3.5s    agent: मैं आपकी मदद करती हूँ। कृपया अपना रजिस्टर्ड ईमेल बताइए।
     5.5s    agent: धन्यवाद अनीता जी। मैंने शिकायत दर्ज कर दी है। आपका रेफरेंस नंबर 7 7 3 4 1 है।
     9.8s customer: मेरे क्रेडिट कार्ड से 2999 रुपये कट गए हैं, पर मैंने कुछ नहीं खरीदा।
    11.5s customer: मेरा ईमेल है anita dot sharma at example dot com
    13.4s    agent: सात कामकाजी दिनों में पैसे आपके खाते में वापस आ जाएँगे।
    19.9s customer: पैसे कब तक वापस आएँगे?
  >> SUGGESTION (card-dispute.md > Customer reports a debit they did not make (unauthorised transaction)): (preview) Block the card first from the agent console (Cards > Block). Then register a dispute and give the customer the reference number. Tell them a
     say: (preview) I understand, let me help you with that.
  >> SUGGESTION (refunds.md > How long does a refund take?): (preview) Wallet refunds take up to 24 hours. Refunds to a bank account or card take 5 to 7 working days from the date the merchant starts the refund.
     say: (preview) I understand, let me help you with that.
  >> SUGGESTION (emi.md > Customer asks to change the EMI date): (preview) EMI dates can be changed once a year from the app (Loans > Change EMI date). A one-time charge of Rs 250 applies.
     say: (preview) I understand, let me help you with that.
Call ended. Captions and suggestions (10 lines, personal data masked) saved in out\dry-run\agent-assist
[dry run] 2 request(s), 72.2 s of audio, 3 LLM call(s)
This was a preview: nothing was sent to Gnani and the audio is silent or simulated.
Get your Gnani API key at https://app.gnani.ai/voice , then run the same command without --dry-run.
```

(On a Mac the folder is shown with `/` instead of `\`.) The suggestions are cut from your playbook and marked `(preview)`. The third one, about EMI dates, doesn't fit the call: in a real run, Evon drops suggestions like that.

### Step 5: Run the sample call for real

**Where to type this:** in the same terminal window as Steps 1 to 4. Check the line still starts with `(.venv)`. If you closed the window, open a new terminal in this folder ([how](#3-a-terminal-open-in-this-folder)) and run [Step 1b](#step-1-make-a-private-python-space) first.

**Windows:**

```powershell
python agent_assist.py samples/call_002.wav --web
```

**Mac:**

```bash
python3 agent_assist.py samples/call_002.wav --web
```

**Be quick with your browser:** the program prints a link, `http://localhost:8770`, and the call starts about 2 seconds later. Open the link, or hold **Ctrl** (Mac: **Cmd**) and click it.

**You should see** captions appear as people speak, and suggestion cards beside them. The call plays at normal speed, so it takes about 35 seconds. On our run there were two suggestions: one for the card dispute, and one for how long a refund takes.

Missed the start? Run the same command again.

### Step 6: Read the log

Open the `out` folder inside this folder, then `agent-assist`. You'll find:

| File | What it is | How to open it |
|---|---|---|
| **call_002_assist.jsonl** | Every caption and suggestion, one per line. | Any text editor. |

Open it from the terminal:

**Windows:**

```powershell
explorer out\agent-assist
```

**Mac:**

```bash
open out/agent-assist
```

OTPs, emails and other personal numbers are replaced with labels such as `[OTP]`. The agent's own screen shows them as they were said.

> If the Hindi text looks like strange symbols in Notepad, open the file in VS Code instead. The file itself is fine.

### Step 7 (optional): Hear the whispered tips

**Windows:**

```powershell
python agent_assist.py samples/call_002.wav --web --whisper
```

**Mac:**

```bash
python3 agent_assist.py samples/call_002.wav --web --whisper
```

Each tip is also spoken in a whisper. The tips are saved as `whisper_*.wav` files in `out/agent-assist`.

## Make it your own

### Write your own playbook

1. **Make a folder** called `my_playbook` inside this folder.
2. **Add Markdown (`.md`) files.** These are plain text files. Each situation starts with `##`.
3. **Under each `##`, add a `Keywords:` line** with the words customers really use, in every language and script they use.
4. **Below it, say what the agent should do.**

```markdown
## Customer wants to close their account
Keywords: अकाउंट बंद करना है, account band karna, close my account, नहीं चाहिए

Check for pending EMIs, offer the retention plan once, then raise the closure request.
```

> **Save it as plain text, UTF-8.** Notepad and VS Code do this by default. **In TextEdit (Mac), first choose Format > Make Plain Text**, or the program can't read the file.

**The keywords matter most.** Customers rarely use your company's words, so add phrases from real calls.

### Try it on your own call

You need a stereo recording, with the agent on one channel and the customer on the other:

**Windows:**

```powershell
python agent_assist.py my_call.wav --playbook my_playbook --web
```

**Mac:**

```bash
python3 agent_assist.py my_call.wav --playbook my_playbook --web
```

| Add | When |
|---|---|
| `--agent-channel 1` | The agent is on the right channel, not the left. |
| `--min-score 2` | Too many suggestions appear. A higher number shows fewer. |
| `--port 8771` | Another program is using the web page's address. |

## Use it on live calls

This part is for whoever looks after your phone system. The sample plays a file. On real calls, the audio comes from your phone system (Twilio Media Streams, Exotel, Asterisk AudioSocket or FreeSWITCH): call `rt.send_frames(pcm)` for each channel as the audio arrives. The web page is plain HTML and can sit in your CRM's side panel. More ideas are in [Ideas for changing it](#ideas-for-changing-it).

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
| `!! No suggestion for this line: ...` | The captions work, but Evon could not write a suggestion. | Read the rest of the line. Often the key has no access to Evon. |
| `Error: playbook folder not found ...` | The folder after `--playbook` doesn't exist. | Check its name and that it is inside this folder. |
| `Error: no playbook sections (## headings in .md files) in ...` | The folder has no `.md` files with `##` headings. | See [Write your own playbook](#write-your-own-playbook). |
| `Error: agent assist needs a stereo recording ...` | Both people are on one channel. | Use a recording with the agent and customer on separate channels. |
| The web page won't open | The page closes 30 seconds after the call ends. | Run the command again and open the link straight away. |
| A message that mentions ffmpeg and "the README's Troubleshooting" (this section) | Your recording isn't a WAV file, and ffmpeg, the free tool that converts it, isn't installed. | **Windows:** run `winget install ffmpeg`. **Mac:** install [Homebrew](https://brew.sh), then run `brew install ffmpeg`. Then open a new terminal in this folder and run [Step 1b](#step-1-make-a-private-python-space). |
| `.env.txt` instead of `.env` (Windows) | Notepad added `.txt` when saving. | Run `ren .env.txt .env` in the terminal. |

## How it works, in one picture

```mermaid
flowchart LR
    C[Live stereo call] -- agent channel --> P1[Gnani Prisma v3.0<br/>realtime]
    C -- customer channel --> P2[Gnani Prisma v3.0<br/>realtime]
    P1 -- captions --> W[Agent screen<br/>localhost web page]
    P2 -- captions --> W
    P2 -- customer sentence --> S[Search playbook]
    PB[(Playbook .md<br/>with keywords)] --> S
    S -- matching section --> E[Gnani Evon v3.5<br/>do + say]
    E --> W
    E -. --whisper .-> T[Gnani Timbre v3.0<br/>whispers tag] --> H[Agent headset]
```

Following one customer sentence:

1. **Live stereo call** is split into the agent's side and the customer's side.
2. **Prisma** captions each side separately, so it always knows who spoke.
3. **Agent screen** shows the captions.
4. **Search playbook** looks for the page that matches the customer's sentence.
5. **Evon** turns the page into what to do and what to say.
6. **Agent headset** gets the whispered tip, if you turned that on.

The same thing in time order:

```mermaid
sequenceDiagram
    participant Cust as Customer channel
    participant Prisma as Prisma v3.0
    participant Assist as agent_assist.py
    participant Evon as Evon v3.5
    participant Screen as Agent screen
    Cust->>Prisma: "कार्ड से 2999 रुपये कट गए, मैंने कुछ नहीं खरीदा"
    Prisma-->>Assist: transcript
    Assist->>Screen: caption
    Assist->>Assist: playbook match: unauthorised transaction
    Assist->>Evon: sentence + section
    Evon-->>Assist: do: block card, raise dispute / say: ...
    Assist->>Screen: suggestion card
```

## For developers: how the code works

The program is [agent_assist.py](agent_assist.py). Everything that talks to Gnani is in [gnani.py](gnani.py).

| Part | What it does |
|---|---|
| `Playbook` | Loads the `.md` files and searches them, keywords included. |
| `Board` | The local web page and its live updates. |
| `claims_done()` | Catches a suggested line that says something is already done when it isn't. |
| `run()` | Streams both channels and connects captions, search and suggestions. |
| [pii.py](pii.py) | `redact` hides personal details. `last_ask` finds the question a bare number was answering. |
| [gnani.py](gnani.py) | The shared client. It paces requests to the plan limit, retries 429 and 5xx responses with backoff, and turns API errors into one-line messages. The same file is in cookbooks 46 to 57: if you fix it in one, copy the fix to the others. |
| `--dry-run` | Built into the client: Prisma, Evon and Timbre are simulated, so the rest of the program runs unchanged. |

### What happens on each run

1. The stereo call is split into its two channels and each is streamed at real-time pace to its own `wss://api.vachana.ai/stt/v3/stream` session (`model: prisma-v3.0`, 8 kHz, telephony VAD).
2. Every transcript is pushed to the agent's screen as it was said, and written to the log masked with `pii.redact`. `pii.last_ask` finds the turn it answers, looking back past short ones like "एक मिनट", so "4719" after "OTP बताइए" becomes `[OTP]`.
3. For customer sentences of three or more words, `Playbook.search` scores the sections with BM25 against the sentence, then against the last three lines if nothing matches.
4. Evon (`evon-v3.5`) gets the sentence and the best section and returns `relevant`, `title`, `do` and `say`. Irrelevant suggestions are dropped.
5. The local web page receives captions and suggestions over Server-Sent Events. With `--whisper`, `do` is spoken by Timbre with the `<whispers>` tag at speed 1.2. The LLM step runs on Gnani Evon v3.5 with the same key, so one key covers the whole pipeline.

### How Evon is used

- **Model and endpoint.** `evon-v3.5` through the OpenAI-compatible endpoint `https://api.vachana.ai/v1`, with the same `GNANI_API_KEY`. `gnani.LLM` in `gnani.py` wraps it.
- **No thinking pause.** Evon reasons before answering by default, and those tokens count towards `max_tokens`. These calls send `reasoning_effort: "none"` so answers start straight away, which matters for voice.
- **Structured output.** Each suggestion is JSON with `relevant`, `title`, `do` and `say`; irrelevant ones are dropped before the agent sees them. If `say` tells the customer that something is already done, such as a blocked card, before anyone on the call has said so, the program asks once more, and shows no line if that one says it too.
- **Low temperature.** Extraction and scoring calls use 0 to 0.2, so the same input gives the same result.
- **Language check.** When the reply has to be in a particular language, `gnani.ensure_language` checks the script and asks Evon once to rewrite if it answered in the wrong one.
- **Where to change the prompt.** Search the script for `llm.chat`; each call's instructions are in its `system` message.

### Ideas for changing it

- **Real calls.** Replace the file with your phone system's media stream (Twilio Media Streams, Exotel, Asterisk AudioSocket, FreeSWITCH): call `rt.send_frames(pcm)` for each channel as frames arrive.
- **Your agent desktop.** The web page is plain HTML with Server-Sent Events. Point your CRM's side panel at it, or copy the `Board.push` messages into your own UI.
- **Compliance alerts too.** Run cookbook 33's checker on the agent channel in the same loop.
- **After-call summary.** At the end, send the captions to Evon for a summary and disposition code.

### Before you use it for real

- **Keywords matter.** Customers rarely use playbook words. Add the phrases from real calls to each section's `Keywords:` line every week.
- **One suggestion at a time.** Agents ignore a flood. Keep the three-word minimum, and raise `--min-score` if suggestions feel noisy.
- **Limits.** Two realtime sessions per call; plans allow a set number at once (20 on the standard plans).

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
| `call` | required | stereo call recording to play as if live (agent left, customer right) |
| `--playbook` | `samples/playbook` | folder of Markdown playbook articles |
| `--agent-channel` | `0` | channel of the agent, 0 = left |
| `--language` | `hi-IN` | language for suggestions |
| `--web` | off | show captions and suggestions on a local web page |
| `--port` | `8770` | web page port |
| `--whisper` | off | also speak a whispered tip (Timbre <whispers> tag) |
| `--min-score` | `1.0` | playbook match below which no suggestion is shown |
| `--out` | `out` | output folder |
| `--dry-run` | off | simulate Prisma, Evon and Timbre |

`python agent_assist.py --help` prints the same list.

## Privacy

Live call audio is personal data under India's Digital Personal Data Protection Act, and RBI rules apply to banks. Tell customers that a computer turns the call into text. The log and the text sent to Evon have personal numbers hidden, but **names are not hidden**, and the live audio goes to Prisma as it is. Hiding is by patterns and can miss things: see [Common questions](#common-questions). The sample voices are Timbre 3 voices, not real people.

> **Last tested:** 21 Dec 2026 with `prisma-v3.0`, `evon-v3.5` and `timbre-v3.0` on the sample files, Windows, Python 3.14. It was tested with the sample recording, not a live phone line.

## Next steps

Other Gnani cookbooks that build on this one:

- **Real-time compliance monitor for calls**, to warn when a required notice is skipped
- **Post-call QA scorecards**, to score the call afterwards
- **Live call captions for agents**, for captions without the playbook

## Common questions

- **Does the customer hear the suggestions?** No. They appear on the agent's screen, and the whispered tip goes only to the agent's headset.
- **How does it know what the customer means?** It matches each customer sentence to your playbook sections, using keywords in the languages customers speak.
- **Does it work with Hinglish?** Yes. Prisma transcribes code-mixed speech, and keyword lines can mix scripts.
- **Is the call recorded?** The call's audio is not saved. With `--whisper`, the generated tips are saved as `whisper_*.wav`: a Timbre voice reading the suggestion, never the caller. Captions and suggestions are logged with common formats of personal data masked. Names stay in the log. Masking is by patterns, so it can miss a number given one digit per turn, English tens written in Hindi script ("फोर्टी सेवन"), an email spelled letter by letter, a card number read in many small pieces, an email split over two turns with only the name in the first, an email said with a plain "at" that looks like a website ("anita at company.co.in"), or a code asked for in a language other than Hindi or English. IFSC codes, passport, voter ID, licence and vehicle numbers and passwords are masked when the caller names them, so one said without its name, or a password that is one plain word, can stay. After a question about an OTP or account, it can also mask a harmless number.
- **Can I show it inside our CRM?** Yes. The local page uses Server-Sent Events and can be embedded or replaced.

<details>
<summary><strong>Full script</strong> (the whole of agent_assist.py, for reading on the web)</summary>

```python agent_assist.py
"""Live agent assist: on-screen suggestions for a human agent while the call is happening.

Both sides of a stereo call are captioned live by Gnani Prisma v3.0 realtime (one session
per channel). Each time the customer finishes a sentence, the matching section of your
playbook is found and Gnani Evon v3.5 writes a short suggestion: what to do and a line the
agent can say. Suggestions appear in the terminal and on a local web page, and with
--whisper Gnani Timbre v3.0 speaks a whispered tip into the agent's headset.

    python agent_assist.py samples/call_002.wav --dry-run
    python agent_assist.py samples/call_002.wav --web
    python agent_assist.py samples/call_002.wav --web --whisper
"""
from __future__ import annotations

import argparse
import asyncio
import json
import math
import queue
import re
import threading
import time
from collections import Counter
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

import gnani
import pii

HERE = Path(__file__).resolve().parent
SAMPLE_RATE = 8000
LANG_NAMES = {"hi-IN": "Hindi", "en-IN": "English", "ta-IN": "Tamil", "te-IN": "Telugu", "kn-IN": "Kannada",
              "ml-IN": "Malayalam", "mr-IN": "Marathi", "pa-IN": "Punjabi", "bn-IN": "Bengali", "gu-IN": "Gujarati"}


class Playbook:
    """Markdown sections, searched with BM25 (same idea as cookbook 47)."""

    def __init__(self, folder: Path):
        if not folder.is_dir():
            raise gnani.GnaniError(f"Error: playbook folder not found: {folder}")
        self.sections = []
        for f in sorted(folder.glob("*.md")):
            title, body = f.stem, []
            for line in f.read_text(encoding="utf-8").splitlines() + ["## end"]:
                if line.startswith("## "):
                    if "".join(body).strip():
                        self.sections.append({"title": title, "text": " ".join(body).strip(), "file": f.name})
                    title, body = line[3:].strip(), []
                elif not line.startswith("# "):
                    body.append(line.strip())
        if not self.sections:
            raise gnani.GnaniError(f"Error: no playbook sections (## headings in .md files) in {folder}.")
        self.toks = [gnani.normalize(s["title"] + " " + s["text"]).split() for s in self.sections]
        df = Counter(w for t in self.toks for w in set(t))
        self.idf = {w: math.log(1 + (len(self.toks) - d + 0.5) / (d + 0.5)) for w, d in df.items()}
        self.avg = sum(map(len, self.toks)) / len(self.toks)

    def search(self, query: str) -> tuple[float, dict]:
        q = gnani.normalize(query).split()
        best = (0.0, self.sections[0])
        for t, s in zip(self.toks, self.sections):
            tf = Counter(t)
            score = sum(self.idf.get(w, 0) * tf[w] * 2.2 / (tf[w] + 1.2 * (0.25 + 0.75 * len(t) / self.avg)) for w in q)
            best = max(best, (score, s), key=lambda x: x[0])
        return best


class Board:
    """Pushes captions and suggestions to the terminal and, optionally, a local web page."""

    PAGE = """<!DOCTYPE html><html><head><meta charset="utf-8"><title>Agent assist</title>
<style>body{font:16px system-ui,sans-serif;margin:0;display:grid;grid-template-columns:1fr 24rem;height:100vh}
#cap{overflow:auto;padding:1rem}#sug{background:#f4f7ff;overflow:auto;padding:1rem;border-left:1px solid #ccd}
.c{margin:.3rem 0}.customer{color:#0b4f9c}.agent{color:#333}.s{background:#fff;border-radius:8px;padding:.7rem;margin-bottom:.8rem;box-shadow:0 1px 3px #0002}
.s b{display:block;margin-bottom:.3rem}.say{font-style:italic;margin-top:.4rem}.src{color:#777;font-size:.8em}</style></head>
<body><div id="cap"><h3>Live captions</h3></div><div id="sug"><h3>Suggestions</h3></div>
<script>const es=new EventSource('/events');es.onmessage=e=>{const m=JSON.parse(e.data);
if(m.kind==='caption'){const d=document.createElement('div');d.className='c '+m.who;d.textContent=m.who+': '+m.text+(m.romanised&&m.romanised!==m.text?'  ('+m.romanised+')':'');cap.append(d);cap.scrollTop=1e9;}
else{const d=document.createElement('div');d.className='s';d.innerHTML='<b></b><div class=do></div><div class=say></div><div class=src></div>';
d.querySelector('b').textContent=m.title;d.querySelector('.do').textContent=m.do;d.querySelector('.say').textContent=m.say?'Say: '+m.say:'';
d.querySelector('.src').textContent=m.source||'';sug.prepend(d);}};</script></body></html>"""

    def __init__(self, port: int | None):
        self.clients: list[queue.Queue] = []
        if port:
            board = self

            class Handler(BaseHTTPRequestHandler):
                def log_message(self, *a):
                    pass

                def do_GET(self):
                    if self.path == "/events":
                        self.send_response(200)
                        self.send_header("Content-Type", "text/event-stream")
                        self.send_header("Cache-Control", "no-cache")
                        self.end_headers()
                        q: queue.Queue = queue.Queue()
                        board.clients.append(q)
                        try:
                            while True:
                                self.wfile.write(f"data: {q.get()}\n\n".encode())
                                self.wfile.flush()
                        except Exception:
                            board.clients.remove(q)
                        return
                    body = Board.PAGE.encode()
                    self.send_response(200)
                    self.send_header("Content-Type", "text/html; charset=utf-8")
                    self.end_headers()
                    self.wfile.write(body)

            server = ThreadingHTTPServer(("127.0.0.1", port), Handler)
            threading.Thread(target=server.serve_forever, daemon=True).start()
            print(f"Open http://localhost:{port} to see the agent's screen.")

    def push(self, msg: dict) -> None:
        data = json.dumps(msg, ensure_ascii=False)
        for q in list(self.clients):
            q.put(data)


# "Your card has been blocked", "कार्ड ब्लॉक कर दिया है". Not "will be blocked", "once it is blocked" or "कर दिया जाएगा".
DONE_RE = re.compile(r"(?<!once )(?<!after )(?<!when )(?<!if )\b(?:has|have|is|are|was|were|we've|i've|we|i)\b(?: (?:been|now|already|just|also))* "
                     r"(?:blocked|cancelled|canceled|refunded|sent|registered|raised|reversed|credited|resolved|fixed)\b"
                     r"|(?:ब्लॉक|ब्लाक|रजिस्टर|दर्ज|रद्द|कैंसल|कैंसिल|रिफंड|वापस|भेज|ठीक|block|register|refund|cancel)\s+(?:(?:कर|हो|भेज)\s+)?"
                     r"(?:दिया|दी|दिए|दिये|गया|गई|गयी|गए|चुक\S*)(?!\S)(?!\s+जा)", re.I)


def claims_done(say, earlier: str) -> bool:
    """True if a suggested line tells the customer something is already done, and nobody on the call has said so."""
    found = DONE_RE.search(re.sub(r"\b(once|after|when|if) (?:the |your |my )?\w+ (?=(?:is|has|was)\b)", r"\1 ", str(say or ""), flags=re.I))
    return bool(found) and not DONE_RE.search(earlier)


def mock_suggest(messages: list[dict]) -> str:
    text = messages[-1]["content"]
    section = text.split("Playbook section:", 1)[-1].strip().splitlines()
    body = " ".join(section[1:])
    first = re.sub(r"^Keywords:[^.]*?\s{2,}", "", body).strip() or body
    return json.dumps({"relevant": True, "title": section[0][:60] if section else "Suggestion",
                       "do": "(preview) " + first[:140], "say": "(preview) I understand, let me help you with that."},
                      ensure_ascii=False)


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(description="Live suggestions for a human agent: Prisma v3.0 captions -> Evon v3.5 -> screen and whisper.")
    p.add_argument("call", help="stereo call recording to play as if live (agent left, customer right)")
    p.add_argument("--playbook", default=str(HERE / "samples" / "playbook"), help="folder of Markdown playbook articles")
    p.add_argument("--agent-channel", type=int, default=0, help="channel of the agent, 0 = left (default 0)")
    p.add_argument("--language", default="hi-IN", choices=gnani.LANGUAGES, help="language for suggestions (default hi-IN)")
    p.add_argument("--web", action="store_true", help="show captions and suggestions on a local web page")
    p.add_argument("--port", type=int, default=8770, help="web page port (default 8770)")
    p.add_argument("--whisper", action="store_true", help="also speak a whispered tip (Timbre <whispers> tag)")
    p.add_argument("--min-score", type=float, default=1.0, help="playbook match below which no suggestion is shown (default 1.0)")
    p.add_argument("--out", default="out", help="output folder (default out)")
    p.add_argument("--dry-run", action="store_true", help="simulate Prisma, Evon and Timbre")
    return p


async def run(args) -> None:
    book = Playbook(Path(args.playbook))
    stereo, sr = gnani.load_audio(args.call, mono=False)
    if stereo.shape[1] < 2:
        raise gnani.GnaniError("Error: agent assist needs a stereo recording with the agent and customer on separate channels.")
    if sr != SAMPLE_RATE:
        stereo = gnani.resample(stereo, sr, SAMPLE_RATE)
    client = gnani.Gnani(dry_run=args.dry_run, min_interval=0)
    llm = gnani.LLM(dry_run=args.dry_run, usage=client.usage, mock=mock_suggest)
    board = Board(args.port if args.web else None)
    play = gnani.player() if args.whisper else None
    out_dir = Path(args.out) / ("dry-run" if args.dry_run else "") / "agent-assist"
    out_dir.mkdir(parents=True, exist_ok=True)
    log = open(out_dir / f"{Path(args.call).stem}_assist.jsonl", "w", encoding="utf-8")
    ref = gnani.ref_text_for(args.call) or ""
    said = {who.lower(): "\n".join(t for w, t in gnani.parse_speaker_lines(ref) if w.lower() == who.lower())
            for who in ("agent", "customer")}
    if args.web:
        await asyncio.sleep(2.0)                                  # time to open the page
    started = time.monotonic()
    recent: list[str] = []
    recent_masked: list[str] = []                                 # the same turns, safe to send and save
    suggested: set[str] = set()                                   # playbook sections already suggested in this call
    events: asyncio.Queue = asyncio.Queue()

    async def listen(label: str, channel: int):
        async with gnani.PrismaRealtime(client, sample_rate=SAMPLE_RATE, language=args.language,
                                        vad="telephony", mock_text=said.get(label) or None, label=label) as rt:
            task = asyncio.create_task(rt.stream_pcm(stereo[:, channel], realtime=not args.dry_run))
            async for event in rt.events():
                await events.put(event)
            await task

    async def suggest(text: str, at: float, masked: str, earlier: str):
        score, section = book.search(text)
        if score < args.min_score:                                # try again with the last few lines for context
            score, section = book.search(" ".join(recent[-3:]))
        if score < args.min_score or section["title"] in suggested:   # one suggestion per playbook section per call
            return
        messages = [
            {"role": "system", "content": (
                "You help a human call-centre agent during a live call. Using ONLY the playbook section, give one short "
                f"suggestion in {LANG_NAMES[args.language]} (or English for system names). Set relevant to false unless "
                "the section is about the problem or request in what the customer just said. A customer giving a detail "
                "the agent asked for (an email, a number, a name), saying yes or no, or making small talk is never "
                'relevant. Return JSON: {"relevant": true|false, "title": "3 to 6 words", '
                '"do": "what to do, one sentence", "say": "one sentence the agent can say"}')},
            {"role": "user", "content": f"Earlier in the call: {earlier}\n"
                                        f"Customer just said: {masked}\n\n"
                                        f"Playbook section: {section['title']}\n{section['text']}"}]
        reply = await asyncio.to_thread(llm.chat_json, messages, max_tokens=250, temperature=0.2)
        if reply.get("relevant") is not True:
            return
        if claims_done(reply.get("say"), earlier):             # "we have blocked your card", before anyone has: ask once more
            messages += [{"role": "assistant", "content": json.dumps(reply, ensure_ascii=False)},
                         {"role": "user", "content": "Nothing has been done yet, but your say tells the customer it has. Return the same JSON with "
                          "say rewritten as what the agent is about to do: 'I will block your card now', 'मैं अभी आपका कार्ड ब्लॉक करती हूँ'."}]
            again = await asyncio.to_thread(llm.chat_json, messages, max_tokens=250, temperature=0.2)
            said = again.get("say")
            reply["say"] = said if said and not claims_done(said, earlier) else ""   # no line is better than a false one
        suggested.add(section["title"])
        msg = {"kind": "suggestion", "at": round(at, 1), "title": reply.get("title", section["title"]),
               "do": reply.get("do", ""), "say": reply.get("say", ""), "source": f"{section['file']} > {section['title']}"}
        board.push(msg)
        print(f"  >> SUGGESTION ({msg['source']}): {msg['do']}")
        if msg["say"]:
            print(f"     say: {msg['say']}")
        log.write(json.dumps(msg, ensure_ascii=False) + "\n")
        if args.whisper and msg["do"]:
            audio = await asyncio.to_thread(client.tts_pcm, "<whispers> " + msg["do"][:200], "Tarika", args.language, 1.2, 24000)
            gnani.write_wav(out_dir / f"whisper_{int(at * 10):05d}.wav", audio, 24000)
            if play:
                play(audio, 24000, blocking=False)

    customer_channel = 1 - args.agent_channel
    listeners = [asyncio.create_task(listen("agent", args.agent_channel)),
                 asyncio.create_task(listen("customer", customer_channel))]
    pending = []

    failures: list[str] = []

    async def try_suggest(text: str, at: float, masked: str, earlier: str):
        """A failed suggestion must not stop the captions, but the agent has to know that help isn't coming."""
        try:
            await suggest(text, at, masked, earlier)
        except Exception as exc:
            failures.append(str(exc).removeprefix("Error: ") or exc.__class__.__name__)
            if len(failures) == 1:
                print(f"  !! No suggestion for this line: {failures[0]}")
                board.push({"kind": "suggestion", "at": round(at, 1), "title": "Suggestions are not working",
                            "do": failures[0], "say": "", "source": "agent assist"})

    async def drain():
        while True:
            event = await events.get()
            if event.get("type") != "transcript" or not event.get("text"):
                continue
            who, text = event["label"], event["text"]
            at = event.get("at_s", time.monotonic() - started)
            board.push({"kind": "caption", "who": who, "text": text, "romanised": gnani.romanise(text)})
            masked = pii.redact(text, asked=pii.last_ask(recent))[0]   # a bare "4719" is an OTP if the agent just asked for one
            log.write(json.dumps({"kind": "caption", "who": who, "at": round(at, 1), "text": masked},
                                 ensure_ascii=False) + "\n")
            print(f"  {at:6.1f}s {who:>8}: {text}")
            earlier = " / ".join(recent_masked[-3:])
            recent.append(text)
            recent_masked.append(masked)
            if who == "customer" and len(text.split()) >= 3:
                pending.append(asyncio.create_task(try_suggest(text, at, masked, earlier)))

    if args.dry_run:                       # a dry run is instant, so put the two channels back in time order
        await asyncio.gather(*listeners)
        collected = []
        while not events.empty():
            collected.append(events.get_nowait())
        for e in sorted(collected, key=lambda e: e.get("at_s", 0)):
            events.put_nowait(e)
        drainer = asyncio.create_task(drain())
        while not events.empty():
            await asyncio.sleep(0.01)
    else:
        drainer = asyncio.create_task(drain())
        await asyncio.gather(*listeners)
    await asyncio.sleep(0.5)
    drainer.cancel()
    await asyncio.gather(*pending)
    log.close()
    n = sum(1 for _ in open(out_dir / f"{Path(args.call).stem}_assist.jsonl", encoding="utf-8"))
    print(f"Call ended. Captions and suggestions ({n} lines, personal data masked) saved in {out_dir}")
    if failures:
        print(f"Warning: {len(failures)} suggestion(s) failed. First reason: {failures[0]}")
    gnani.print_usage(client.usage, args.dry_run)
    if args.web and not args.dry_run:
        print("The web page stays open for 30 seconds.")
        await asyncio.sleep(30)


def main() -> None:
    asyncio.run(run(build_parser().parse_args()))


if __name__ == "__main__":
    gnani.run_main(main)
```

</details>
