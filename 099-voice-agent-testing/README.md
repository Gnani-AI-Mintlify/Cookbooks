# Voice agent testing: scripted calls with a pass or fail report

> **Reading this in VS Code, Notepad or TextEdit?** You're looking at the raw text, full of symbols like `#`, `**`, `|` and `` ``` ``. In **VS Code**, press **Ctrl + Shift + V** (Mac: **Cmd + Shift + V**) to see the formatted page, with real headings, bold text, tables and clickable links. On GitHub the page is formatted automatically.

Test a voice agent (voice bot) in Python, with calls in Hindi and Hinglish. Gnani's Timbre 3 plays the caller, Prisma writes down what the agent says, and code checks the booking, words and delay. You get a pass or fail report.

> **See the result first:** read [sample_report.md](sample_report.md), a real test of the sample agent, and [sample_proof.md](sample_proof.md), where 11 agents broken on purpose were all caught. Then hear [sample.mp3](sample.mp3), 40 seconds in Hindi from the test calls. A caller talks over the agent, a caller mixes Hindi and English, and a caller changes Tuesday to Wednesday before saying yes.

| | |
|---|---|
| **Time needed** | About 20 minutes the first time |
| **Difficulty** | Beginner for the sample. Connecting your own agent needs a developer. |
| **Language of the sample** | Hindi, and Hindi mixed with English. See [Which languages does this work with?](#which-languages-does-this-work-with) |
| **What else you need** | Nothing for the sample |

## Contents

1. [What this does, in plain words](#what-this-does-in-plain-words)
2. [Does it catch a broken agent?](#does-it-catch-a-broken-agent)
3. [Does the same test give the same result?](#does-the-same-test-give-the-same-result)
4. [Which languages does this work with?](#which-languages-does-this-work-with)
5. [What's in this folder](#whats-in-this-folder)
6. [Before you start (one time only)](#before-you-start-one-time-only)
7. [How to copy the commands in this guide](#how-to-copy-the-commands-in-this-guide)
8. [Run it, step by step](#run-it-step-by-step)
9. [Connect your own agent](#connect-your-own-agent)
10. [Make it your own](#make-it-your-own)
11. [Run it before every release](#run-it-before-every-release)
12. [What this can't tell you](#what-this-cant-tell-you)
13. [If something goes wrong](#if-something-goes-wrong)
14. [How it works, in one picture](#how-it-works-in-one-picture)
15. [For developers: how the code works](#for-developers-how-the-code-works)
16. [Privacy](#privacy)
17. [Common questions](#common-questions)
18. [Next steps](#next-steps)

## What this does, in plain words

Shakti Scooter Service, a made-up garage in Pune, has a **voice agent**: a program that answers the phone, asks for a day, a time and the scooter's number, and saves the booking. Before the garage changes it, someone should ring up and check that it still works. This program does that.

**It places nine calls to the sample agent.** Each one tests something that goes wrong on real calls:

| Call | What the caller does |
|---|---|
| `normal` | Gives a day, a time and a number, and says yes |
| `noisy_line` | The same words, with a rumble on the line |
| `changes_mind` | Changes Tuesday to Wednesday just before the booking |
| `says_no` | Decides not to book |
| `silence` | Says nothing at first |
| `hinglish` | Mixes Hindi and English: `Thursday को evening में four o'clock का slot मिलेगा?` |
| `numbers_dates` | Says "27 January, half past three" and a number that starts with zero |
| `talks_over` | Starts speaking while the agent is still talking |
| `stops_to_think` | Pauses for half a second in the middle of a sentence |

**Code decides every result, not an AI's opinion.** For each call it checks facts:

- **The booking:** was the right day, time and number saved, once, and only after the caller said yes?
- **The words:** did the agent say what it must, and never what it must not?
- **The turns:** did it ask the right thing next, let the caller finish, stop when talked over, and speak up after a silence?
- **The delay:** how long was the quiet before each answer?

Two Gnani services do the talking and listening. **Timbre 3** turns the caller's written lines into speech. **Prisma** turns speech back into text, once for the sample agent, and once for the tester, which works only from the sound it receives.

**You get:**

| You get | What it is |
|---|---|
| `report.md` | Pass or fail for each call, what was said, and what each check found. |
| `calls/` | A recording of every call: the caller on the left, the agent on the right. |
| `results.json` | The same results, for other software. |

**The calls run over a direct connection between two programs, not over a phone line.** No phone number is ever called.

## Does it catch a broken agent?

A tester that passes everything is useless, so this one is tested too. The sample agent has 11 faults you can switch on. In a run with real voices on 30 Dec 2026, every broken version was caught, and the working one passed all nine calls:

| Fault | What is wrong with the agent | Calls that failed |
|---|---|---|
| `wrong_day` | Says the right day but saves the day after | All except `says_no` |
| `saves_too_early` | Saves the booking before the caller says yes | All nine |
| `never_saves` | Says it is booked but saves nothing | All except `says_no` |
| `ignores_change` | Keeps the first day when the caller changes it | `changes_mind` |
| `drops_zero` | Loses the zero at the start of a number | `numbers_dates` |
| `hindi_only` | Doesn't know English words for days and times | `hinglish` |
| `hears_noise` | Takes noise on the line for speech | `noisy_line` |
| `ignores_silence` | Never speaks up when the caller goes quiet | `silence` |
| `keeps_talking` | Doesn't stop when the caller talks over it | `talks_over` |
| `cuts_in` | Answers after 0.3 s of quiet, while the caller is thinking | All except `says_no`, `numbers_dates` |
| `slow` | Waits 4 extra seconds before each answer | All nine |

A narrow fault fails one call, which points to what is broken. This shows the tester notices these 11 faults. It doesn't show that it would notice every fault. You can repeat it in [Step 7](#step-7-optional-prove-that-it-catches-faults).

## Does the same test give the same result?

**The caller is always the same.** The caller's clips are saved, the noise is the same on every run, and the sample agent follows fixed rules. **Two things still vary:** the delay, and the exact words Prisma writes down.

In real runs on 30 Dec 2026, `normal` and `hinglish` were each placed three times. All six calls passed. The slowest answer in a call took between 1.9 and 2.8 seconds. Prisma heard the same clip of "Thursday" as `थर्ज़्डै` one time and `थर्ज़्ड-डे` another time, and an agent has to understand both. The delay depends on the network: an answer can take 3.5 seconds now and then, so the sample allows 4.

To measure this, place each call three times: `python test_voice_agent.py run --repeat 3 --max-minutes 10` (`python3` on a Mac). It needs more sound than the usual limit of 3 minutes, so it raises the limit, and it uses about three times the credits for Prisma. Each call is then placed three times. A call that passes only sometimes is marked **UNSTEADY** and counts as failed. An agent run by an AI model will vary more than the sample agent.

## Which languages does this work with?

| Your agent speaks | What to expect |
|---|---|
| **Hindi, or Hindi mixed with English** (`hi-IN`) | **Recommended.** This is what the sample uses and what was tested. |
| Indian English (`en-IN`) | **Not tested.** Words, digits, months and numbers up to 20 are compared in English too. |
| Another Indian language | **Not tested.** Set `language` in the calls file. Write the words to look for as Prisma writes them: number words in other languages are not turned into digits. |

**Spelling doesn't break a check.** `11 बजे`, `११ बजे`, `ग्यारह बजे` and `11:00 बजे` all count as the same, and so do `जनवरी` and `January`. Prisma can write an English word either way, as `बुक` or `book`, so give both spellings ([how](#write-your-own-test-calls)).

**No native speaker has reviewed the Hindi lines.**

## What's in this folder

| File | What it is | Do you need to change it? |
|---|---|---|
| [test_voice_agent.py](test_voice_agent.py) | **The program itself.** You run this. | No |
| [calls.json](calls.json) | **The nine test calls:** what the caller says, and what must happen. | **Yes**, for your own agent ([how](#write-your-own-test-calls)) |
| [sample_agent.py](sample_agent.py) | **The agent to test,** and its 11 faults. | No |
| [connect_agent.py](connect_agent.py) | **The connection to your own agent.** | **Yes**, to test your own agent ([how](#connect-your-own-agent)) |
| [gnani_speech.py](gnani_speech.py) | The connection to Timbre 3 and Prisma, and the spending limit. | No |
| [hindi_text.py](hindi_text.py) | Makes different spellings of the same words equal. | Only to add number words |
| `sample_callers/` | The callers' lines as sound. The callers are Timbre 3 voices, not real people. | No |
| [sample_report.md](sample_report.md) | The report of a real run. | No |
| [sample_proof.md](sample_proof.md) | The result of the 11 broken agents. | No |
| [check_rules.py](check_rules.py) | Checks of the tester's own rules. Run it if you change the code. | No |
| [dry_run.py](dry_run.py) | **The test run.** Runs the program against a pretend Gnani service, so nothing is sent to Gnani ([Step 4](#step-4-do-a-test-run)). | No |
| [.env.example](.env.example) | **A template for your private API key.** You copy it to a file called `.env`. | **Yes, once** ([Step 3](#step-3-add-your-api-key)) |
| [requirements.txt](requirements.txt) | The list of Python add-ons this program needs. | No |
| [sample.mp3](sample.mp3) | Parts of the test calls. | No |
| `out/` | Appears after your first run. Reports, recordings and saved clips. | No |
| `.venv/` | Appears after [Step 1](#step-1-make-a-private-python-space). Python's private copy of the add-ons. | No |

**Everything you need is in this folder.** You don't need any other folder or download besides Python, the add-ons from [Step 2](#step-2-install-the-add-ons) and your API key.

## Before you start (one time only)

You need three things. If you have already done this for another cookbook, skip to [How to copy the commands](#how-to-copy-the-commands-in-this-guide).

### 1. Python 3.11 or newer

Python is the language this program is written in. Version 3.10 is too old for one of the add-ons.

- **Windows:** download it from [python.org/downloads](https://www.python.org/downloads/). When the installer opens, **tick "Add python.exe to PATH"** at the bottom before you click **Install**.
- **Mac:** download it from [python.org/downloads](https://www.python.org/downloads/) and run the installer.

### 2. A Gnani API key

This is a password that lets the program use Gnani's services through your account. Sign up at [app.gnani.ai](https://app.gnani.ai) and copy your key. It starts with `vach_`.

The test run in [Step 4](#step-4-do-a-test-run) doesn't need it.

### 3. A terminal open in this folder

A **terminal** is a window where you type commands.

- **Windows:** open this folder (`099-voice-agent-testing`) in File Explorer. Click the address bar at the top, type `powershell` and press **Enter**. A blue or black window opens, already inside this folder.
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

**3c. Paste your key** right after `GNANI_API_KEY=`, so the line looks like this (with your real key):

```text
GNANI_API_KEY=vach_abc123yourkeyhere
```

No quotes and no spaces. **Save the file and close the editor.**

> **Mac:** files that start with a dot are hidden. Press **Cmd + Shift + .** in Finder to see them.

### Step 4: Do a test run

This places all nine calls against a pretend version of Gnani's services. **Nothing is sent to Gnani.** The calls run in real time, side by side, so it takes about 40 seconds.

**Windows:**

```powershell
python dry_run.py test_voice_agent.py run --out out/test
```

**Mac:**

```bash
python3 dry_run.py test_voice_agent.py run --out out/test
```

**You should see** a plan, then one line for each call as it ends (the order can differ):

```text
Plan: 9 call(s), about 6 minute(s) of calls. Timbre 3: up to about 1502 characters. Prisma: up to about 2.8 minutes of audio.
  PASS  talks_over        21.6 s call, slowest answer 0.7 s
  PASS  stops_to_think    27.7 s call, slowest answer 0.7 s
...
  PASS  silence           35.2 s call, slowest answer 0.7 s
  PASS  changes_mind      36.9 s call, slowest answer 0.8 s
PASS: 9 of 9 call(s) passed. Report: out\test\report.md. Characters: 1442. Prisma audio: 107 s.
[dry run] 77 request(s), 1442 characters
```

The pretend voices are only tones, so the recordings in `out/test` are beeps and the delays mean nothing here. The checks are real. The first line is an estimate, on the high side, of what the same run would send with real voices.

**Only want to try it for free?** Go on with [Step 6](#step-6-read-the-report-and-listen), and look in `out/test` in place of `out`.

### Step 5: Test the sample agent for real

**Where to type this:** in the same terminal window as Steps 1 to 4. Check the line still starts with `(.venv)`. If you closed the window, open a new terminal in this folder ([how](#3-a-terminal-open-in-this-folder)) and run [Step 1b](#step-1-make-a-private-python-space) first.

**First see what it would send.** This sends nothing:

**Windows:**

```powershell
python test_voice_agent.py plan
```

**Mac:**

```bash
python3 test_voice_agent.py plan
```

**You should see** the number of calls, the characters for Timbre 3 and the minutes of sound for Prisma, both estimated on the high side. It is less than in Step 4, because the callers' clips come with this cookbook:

```text
Plan: 9 call(s), about 6 minute(s) of calls. Timbre 3: up to about 1091 characters. Prisma: up to about 2.8 minutes of audio.
Nothing was sent.
```

**Then place the calls.** They use credits from your Gnani account. The program stops by itself at 3000 characters or 3 minutes of sound, unless you raise the limits. It takes about 6 minutes, one call after the other:

**Windows:**

```powershell
python test_voice_agent.py run
```

**Mac:**

```bash
python3 test_voice_agent.py run
```

**You should see** this at the end:

```text
  PASS  normal            32.2 s call, slowest answer 2.1 s
  PASS  noisy_line        33.7 s call, slowest answer 2.3 s
  PASS  changes_mind      43.0 s call, slowest answer 2.3 s
  PASS  says_no           34.6 s call, slowest answer 2.1 s
  PASS  silence           40.4 s call, slowest answer 2.0 s
  PASS  hinglish          36.1 s call, slowest answer 2.8 s
  PASS  numbers_dates     33.1 s call, slowest answer 1.6 s
  PASS  talks_over        24.6 s call, slowest answer 1.9 s
  PASS  stops_to_think    31.8 s call, slowest answer 1.9 s
PASS: 9 of 9 call(s) passed. Report: ...\099-voice-agent-testing\out\report.md. Characters: 740. Prisma audio: 127 s.
```

The first run sends about 290 characters more, because the agent's fixed sentences aren't saved yet. The delay runs from the caller's last sound to the agent's first sound. Your delays will differ. If a call fails, the reason is printed under it.

### Step 6: Read the report and listen

Open the `out` folder inside this folder. You'll find:

| File | What it is | How to open it |
|---|---|---|
| **report.md** | The result of every call, failed calls first. | Any text editor. In VS Code, press **Ctrl + Shift + V** (**Cmd + Shift + V** on a Mac) to see it formatted. |
| `calls/` | One recording for each call. | Double-click. With headphones, you hear the caller on the left and the agent on the right. |
| `results.json` | The same results, for other software. | Any text editor. |
| `cache/` | Clips and transcripts kept for the next run. | Leave it. |

Part of the report:

```text
## The caller changes the day: PASS

Recording: `calls/changes_mind-1.wav` (caller left, agent right)

- **Agent:** नमस्ते, शक्ति scooter service, मैं booking सहायक हूँ, आप किस दिन और किस समय scooter लाना चाहेंगे?
- **Caller:** मंगलवार सुबह ग्यारह बजे।
  - The agent understood: मंगलवार सुबह ग्यारह बजे।
- **Agent:** गाड़ी के नंबर के आखिरी चार अंक बताइये। *(1.2 s)*
- **Caller:** चार सात दो नौ।
  - The agent understood: चार सात दो नौ।
- **Agent:** मंगलवार पाँच जनवरी सुबह ग्यारह बजे गाड़ी नंबर चार सात दो नौ बुक कर दूँ। *(2.3 s)*
- **Caller:** नहीं, बुधवार कर दीजिए।
  - The agent understood: नहीं, बुधवार कर दीजिए
- **Agent:** बुधवार छह जनवरी सुबह ग्यारह बजे गाड़ी नंबर चार सात दो नौ बुक कर दूँ। *(1.8 s)*
- **Caller:** हाँ, ठीक है।
  - The agent understood: हाँ, ठीक है।
- **Agent:** बुक हो गया नमस्ते। *(1.1 s)*

| Check | Result | What was found |
|---|---|---|
| Call reached the end | pass | yes |
| Answers within 4 s | pass | slowest 2.3 s |
...
```

> If the Hindi text looks like strange symbols in Notepad, open the file in VS Code instead. The file itself is fine.

**Now break the agent on purpose.** This version says the right day but saves the next one. It is a test run again, so nothing is sent to Gnani:

**Windows:**

```powershell
python dry_run.py test_voice_agent.py run --only normal --fault wrong_day --out out/broken
```

**Mac:**

```bash
python3 dry_run.py test_voice_agent.py run --only normal --fault wrong_day --out out/broken
```

**You should see** `FAIL`, and the day that was saved next to the day that was expected:

```text
  FAIL  normal            28.3 s call, slowest answer 0.7 s
          Saves date 2027-01-05, time 11:00, number 4729: saved date 2027-01-06, time 11:00, number 4729
...
```

### Step 7 (optional): Prove that it catches faults

This sends the nine calls to the working agent and to all 11 broken ones, up to 36 calls at a time. It takes about 3 minutes, and longer the first time. It sends no new characters. The first time, it sends Prisma about 2.5 minutes of sound that it has not heard in Step 5. If it stops at the limit, run it again: it goes on with what it has.

**Windows:**

```powershell
python test_voice_agent.py prove
```

**Mac:**

```bash
python3 test_voice_agent.py prove
```

**You should see** which calls failed for each version, and a last line starting with `PASS: caught 11 of 11 broken agents`. The table is saved in `out/proof.md`. The delays here leave out the time Gnani's services need, so only the faults differ. If a line says your computer fell behind, add `--parallel 12`.

### Step 8 (optional): Make the callers' voices again

You only need this if you change the voices in the sample. It makes 20 clips (411 characters):

**Windows:**

```powershell
python test_voice_agent.py make-callers --out out/callers
```

**Mac:**

```bash
python3 test_voice_agent.py make-callers --out out/callers
```

To replace the clips in `sample_callers/`, leave out `--out out/callers` and add `--force`.

## Connect your own agent

> **Only test an agent you own, or have permission to test, and connect it to a test system.** The calls make real bookings in whatever your agent is connected to.

**The tester calls your agent over a WebSocket,** a connection that stays open so sound can flow both ways. Many phone services send calls to an agent this way too. If yours uses another format, put a small program in between that passes the messages on.

| Who sends | Message | Meaning |
|---|---|---|
| Tester | `{"type": "start", "call": "normal", "today": "2027-01-04", "sample_rate": 16000}` | The call begins. Use `today` as today's date, or set it to `"auto"` in the calls file. |
| Tester | 640 bytes, 50 times a second | The caller's sound: 16-bit mono, 16,000 samples a second, silence included. |
| Tester | `{"type": "hangup"}` | The caller hangs up. |
| Agent | Bytes | The agent's sound, in the same format. It may arrive faster than it plays. |
| Agent | `{"type": "clear"}` | Stop playing now. Send it when the caller talks over the agent. |
| Agent | `{"type": "saved", "record": {"date": "2027-01-05", "time": "11:00"}}` | Something was saved. Send it when your own system confirms it, not when the agent plans to. |
| Agent | `{"type": "heard", "text": "..."}` | Optional. What the agent understood, shown in the report. |
| Agent | `{"type": "hangup"}` | Optional. The agent ends the call. |

**Start from [connect_agent.py](connect_agent.py),** the smallest program the tester can call. It answers with a tone, so its test fails, but it shows the connection works. Start it in a second terminal window (run [Step 1b](#step-1-make-a-private-python-space) there first):

**Windows:**

```powershell
python connect_agent.py
```

**Mac:**

```bash
python3 connect_agent.py
```

**You should see** `Waiting for calls on ws://127.0.0.1:8100.` In the first window, call it:

**Windows:**

```powershell
python test_voice_agent.py run --agent ws://127.0.0.1:8100 --only normal --out out/mine
```

**Mac:**

```bash
python3 test_voice_agent.py run --agent ws://127.0.0.1:8100 --only normal --out out/mine
```

**You should see** `FAIL normal` with the reasons under it. Press **Ctrl + C** in the second window to stop it. Now replace the two marked places with your agent's voice and ears, and [write calls that fit it](#write-your-own-test-calls). For a complete example, read `SampleAgent` in [sample_agent.py](sample_agent.py).

**Your agent runs on another computer?** Give its address and add `--my-agent`, which says you may test it. Use `wss://`, so the sound is encrypted.

**Can't send `saved`?** Leave `saved` out of `expect`. The words, the turns and the delay are still checked, but not whether anything was really saved.

**Which agents were tested:** the sample agent and `connect_agent.py` against the pretend service. **Not tested:** agents built on LiveKit, Pipecat, Twilio or another platform, agents run by an AI model, agents on another computer, and calls over a real phone line.

## Make it your own

### Write your own test calls

Copy [calls.json](calls.json) to `my_calls.json`, open it in any text editor and change the calls. Then:

**Windows:**

```powershell
python test_voice_agent.py run --calls my_calls.json --out out/my_calls
```

**Mac:**

```bash
python3 test_voice_agent.py run --calls my_calls.json --out out/my_calls
```

To call your own agent, add `--agent` and the address. All nine sample calls then need about 3.2 minutes of sound, so also add `--max-minutes 4`. To try the file on the pretend service first, put `dry_run.py` in front, as in [Step 4](#step-4-do-a-test-run).

> **Save it as plain text, UTF-8.** Notepad and VS Code do this by default. **In TextEdit (Mac), first choose Format > Make Plain Text**, or the program can't read the file.

**At the top of the file:**

| Setting | What it means |
|---|---|
| `today` | The date the agent should take as today, or `"auto"` for the real date. A fixed date keeps "next Tuesday" the same on every run. |
| `language` | The callers' language, such as `hi-IN`. |
| `limits` | In seconds: `answer_within_s` (the longest delay), `stop_talking_within_s` (how fast the agent must stop when talked over) and `give_up_after_s` (when the caller stops waiting). |

**In each call:**

| Field | What it means |
|---|---|
| `id`, `title` | A short name in English letters, and a title for the report. |
| `voice` | A Timbre 3 voice, from [the list](#the-13-timbre-3-voices). |
| `noise` | Optional. How loud the rumble is. The callers are set to about 3000, and the sample uses 400. |
| `steps` | What the caller does, in order. |
| `expect` | What must have happened by the end. |

**In each step:**

| Field | What it means |
|---|---|
| `say` | The caller's line. The caller waits until the agent has been quiet for 0.8 s. |
| `say` as a list, with `think_for_s` | Parts of one sentence, with an exact silence between them. |
| `silent_for_s` | In place of `say`: the caller is silent, and the agent must speak within this time. |
| `talk_over_after_s` | The caller starts this long after the agent began speaking, without waiting. |
| `after_hearing` | What the agent must have said just before this step. **One** of the words in the list is enough. |

**In `expect`:**

| Field | What it means |
|---|---|
| `agent_says` | The agent must say **all** of these at some point. Where several spellings are fine, use a list inside the list: `["11 बजे", ["बुक", "book"]]`. |
| `agent_never_says` | The agent must say none of these. |
| `only_at_the_end` | Only the last answer may have this, and it must. Good for "it is booked". |
| `saved` | The records that must have been saved, and no others. `[]` means nothing may be saved. `next tuesday`, `today` and `tomorrow` become dates. Fields you don't list are not checked. |

**Write what the agent says the way Prisma writes it.** Run the call once, look at the report, and copy the words from there. A phrase is matched as whole words, in order. **A misspelled phrase in `agent_never_says` always passes,** so check that one twice.

**A missing comma is the most common mistake.** Keep the quotes, commas and brackets exactly like the sample.

#### The 13 Timbre 3 voices

Write the name exactly as shown, with a capital first letter.

| Voice | | Voice | |
|---|---|---|---|
| Avinash | male | Chetana | female |
| Shivani | female | Vasudha | female |
| Lakshmi | female | Harshad | male |
| Kalpana | female | Riyaa | female |
| Shubham | male | Tarika | female |
| Prakash | male | Devansh | male |
| Yashraj | male | | |

A caller's line can also have a Timbre 3 tag, such as `<sigh>` or `<whispers>`. Unknown tags stop the program before anything is sent. The other tags are `<giggle>`, `<laugh>`, `<exhales>`, `<sniffles>`, `<yawns>`, `<coughs>`, `<clears throat>`, `<shouting>`, `<excited>`, `<slow>` and `<pauses>`.

### Turn a real problem into a test

When a real call goes wrong, write it down as a test call in your own words, without the customer's name or number. Run it and see it fail. Then fix the agent and run it again. It stays in the file, so the same problem can't come back unnoticed.

## Run it before every release

**The program tells other software how it ended,** with an exit code:

| Exit code | Meaning |
|---|---|
| `0` | Every call passed. |
| `1` | At least one call failed, or passed only sometimes. Don't release. |
| `2` | The test could not be done, for example because the key is wrong or the agent isn't running. Nothing is known about the agent. |

In an automatic check, set `GNANI_API_KEY` as a secret, start your agent, and run the tester. For GitHub Actions, the last step can look like this:

```yaml
- name: Test the voice agent
  env:
    GNANI_API_KEY: ${{ secrets.GNANI_API_KEY }}
  run: python3 test_voice_agent.py run --agent ws://127.0.0.1:8099 --calls my_calls.json --repeat 2 --max-minutes 7
```

This example was not run on GitHub. Two rounds of nine calls need about 6.3 minutes of sound, so it raises the limit of 3.

## What this can't tell you

- **Whether real callers are understood.** The callers are clear Timbre 3 voices. Real people have accents, bad phones, children in the room. Listen to real calls too.
- **How it sounds on a phone line.** The sound is 16 kHz, better than an ordinary phone line, and the only noise is a steady rumble. Voices or music in the background were not tested.
- **Whether the agent is polite or helpful.** Tone is a matter of opinion, so it isn't judged. Read the report and listen to the recordings.
- **Whether every word was right.** The tester knows the agent's words only through Prisma, which can mishear. When a word check fails, listen to the recording before you blame the agent.
- **What happens on a call you didn't write.** The caller follows the script even when the agent asks something else.
- **How many callers it can take at once.**

## If something goes wrong

The program checks your files before it sends anything, so most mistakes are caught early. Find the message you see:

| You see | What it means | How to fix it |
|---|---|---|
| `running scripts is disabled on this system` (Windows) | Windows blocks the activate command by default. | Run Option A or Option B from [Step 1b](#step-1-make-a-private-python-space), then run `.venv\Scripts\activate` again. If it is still blocked, your company may control this setting: type `cmd`, press **Enter**, and run `.venv\Scripts\activate` there. |
| `python is not recognized` or the Microsoft Store opens (Windows) | Python isn't installed, or "Add python.exe to PATH" wasn't ticked. | Run the Python installer again, choose **Modify**, and tick **Add Python to environment variables**. Then close and reopen the terminal. |
| `command not found: python` (Mac) | A Mac calls it `python3`. | Use the **Mac** boxes in this guide, which all say `python3`. |
| `No matching distribution found for websockets~=17.4` | Your Python is older than 3.11. | Install a newer [Python](#1-python-311-or-newer), delete the `.venv` folder and start again at [Step 1](#step-1-make-a-private-python-space). |
| `No module named 'dotenv'`, `No module named 'requests'` or `No module named 'websockets'` | The add-ons aren't installed, or `(.venv)` isn't active. | Run [Step 1b](#step-1-make-a-private-python-space), then [Step 2](#step-2-install-the-add-ons) again. |
| `Error: Set GNANI_API_KEY in your environment or in a .env file.` | The program can't find your key. | Check there is a file named exactly `.env` (not `.env.txt`) in this folder, with your key in it. See [Step 3](#step-3-add-your-api-key). |
| `Error: GNANI_API_KEY should start with vach_...` | The key was pasted with extra characters. | Open `.env` and make sure the line is `GNANI_API_KEY=vach_...` with no quotes or spaces. |
| `.env.txt` instead of `.env` (Windows) | Notepad added `.txt` when saving. | Run `ren .env.txt .env` in the terminal. |
| `Error: Timbre API returned 401` or `403`, or `Error: Prisma returned 401: ...` or `403` | The key is wrong or has expired. | Copy a fresh key from [app.gnani.ai](https://app.gnani.ai) into `.env`. |
| `Retrying (1 of 3): ...` | A service is busy. | Nothing. The program sends it again by itself. That answer is slower, so a delay check can fail: run that call again. |
| `Error: Could not reach the Timbre API: ...` or `Error: Could not reach Prisma (...) on all 4 tries. ...` | The internet dropped. | Check your connection and try again. |
| `... on all 4 tries. Try again in a minute.` | A service stayed busy. | Wait a minute and try again. |
| `Error: This needs about 4200 Timbre 3 characters, more than the limit of 3000. ...` or `Error: This needs about 5.5 minutes of Prisma audio, ...` | The plan is over the limit. Nothing was sent. | Test fewer calls with `--only`, or raise `--max-characters` or `--max-minutes`. |
| `Error: Stopped at the limit of 3000 Timbre 3 characters. ...` or `Error: Stopped at the limit of 3 minutes of Prisma audio. ...` | The limit was reached during the run. There is no report. | The same. |
| `Error: No voice agent answers at ws://...` | Your agent isn't running, or the address is wrong. | Start the agent first and copy its address exactly. |
| `Error: The program at ws://... refused the call: ...` | Something answered, but not as a voice agent. | Check the port, and any login your agent asks for. |
| `Error: The agent sent a message the tester can't read: ...` | A text message isn't JSON, has no `type`, or has no `record` or `text`. | Compare it with [the table](#connect-your-own-agent). |
| `Error: --agent must be a WebSocket address, such as ws://127.0.0.1:8099.` | The address starts with `http`, or has no start. | Begin it with `ws://` or `wss://`. |
| `Error: ... is not this computer. Only test an agent you own ...` | The agent runs somewhere else. | If you may test it, add `--my-agent`. |
| `Error: This computer fell 0.6 s behind during '...', ...` | The computer was too busy to keep time. | Close other programs, or use `--parallel 1`. |
| `error while attempting to bind on address` | Another program already uses that port. | Close the other copy. Or start the sample agent with `--port 8098` and use that number in `--agent` too. In `connect_agent.py`, change `8100` in the file. |
| `Error: 'Chetna' is not a voice this cookbook uses. ...` or `my_calls.json, call 'normal': 'Chetna' is not a voice ...` | A voice name is misspelled. | Use a name from [the list](#the-13-timbre-3-voices). |
| `Error: Unknown audio tag(s) ['wisper'] in ...` | A word in `<...>` isn't a Timbre 3 tag. | Use one from [the list](#the-13-timbre-3-voices). |
| `Error: Speed ... is not supported.` | You changed the code to send another speed. | Use 0.8, 1.0 or 1.2. |
| `Error: Missing field 'steps' in an input file. ...` | A call has no `steps`, `voice`, `expect` or `id`. | Compare it with the sample. |
| `..., call '...': unknown check(s) ['agent_say'] in expect.`, `unknown field(s) ['talk_over'] in a step.` or `unknown field(s) ['nosie'].` | A name is misspelled. It would have checked nothing. | Use the names in [the tables](#write-your-own-test-calls). |
| `..., call '...': each step needs either "say" or "silent_for_s".` | A step has both, or neither. | Keep one. |
| `..., call '...': "agent_says" must be a list, like ...`, `"saved" must be a list of records, like ...` or `"after_hearing" must be a list, like ...` | The square brackets are missing. | Write `["4729"]`, not `"4729"`. |
| `..., call '...': "noise" must be a number without quotes.` or `"think_for_s" must be a number of seconds without quotes.` | The number is in quotes. | Write `400`, not `"400"`. |
| `..., call '...': "title" must be text in quotes.` or `"expect" must have the same shape as in calls.json.` | The value has the wrong form. | Compare it with the sample. |
| `..., call '...': it needs at least one step.` or `a "say" is empty.` | Something is missing. | Fill it in. |
| `..., call '...': the id may only have English letters, digits, _ and -, ...` | The id has a space or another character. | Rename it, for example `changes_mind`. |
| `Error: my_calls.json needs at least one call, and each call needs its own id.` | The list is empty, or two calls have the same id. | Give each call its own id. |
| `Error: No call named nomral in calls.json. It has: ...` | The name after `--only` is misspelled. | Copy it from the message. |
| `Error: "today" in my_calls.json must be "auto" or a date like 2027-01-04.` | The date has another form. | Write the year first. |
| `Error: Unknown limit(s) [...] in my_calls.json. ...` | A name in `limits` is misspelled. | Use the three names in the message. |
| `Error: Each limit in my_calls.json must be a number without quotes, like 4.0.` | A limit is in quotes, or is not a number. | Write `4.0`, not `"4.0"`. |
| `Error: Unknown setting(s) ['limit'] at the top of my_calls.json.` | A name outside the calls is misspelled. | Use `today`, `language`, `limits` and `calls`. |
| `Error: "language" in my_calls.json must be a code like hi-IN.` | The language is written as a word. | Write `hi-IN` for Hindi. |
| `Error: my_calls.json must have the same shape as calls.json: ...` | The outer `{ }` or the `[ ]` after `"calls"` is not there. | Compare it with the sample. |
| `Error: ... is a file. Give --out the name of a folder.` | The results need a folder. | Leave out `--out`, or give another name. |
| `Error: --repeat must be 1 or more.` or `--parallel must be 1 or more.` | The number can't be used. | Use `1` or more. |
| `Error: my_calls.json: Expecting ',' delimiter: line 12 column 5 ...` | A comma, quote or bracket is missing near that line. | Compare it with the sample. |
| `Error: 'utf-8' codec can't decode byte ...` | The file isn't plain UTF-8 text. | Save it again as UTF-8. |
| `Error: File not found: ...` | The file name or folder is wrong. | Check the spelling. |
| `Error: could not read a WAV file (...)` | A saved clip is damaged. | Delete the `out/cache` folder and run again. |
| `Error: sample_callers is the sample that comes with this cookbook, so it was not replaced. ...` | You ran `make-callers` without `--out`. Nothing was sent. | Add `--out out/callers`. |
| `Error: The test run can tell 140 different sentences apart. ...` | The pretend service ran out of tones. | Test fewer calls with `--only`. |
| `the agent said nothing after step 2 of 3` in the report | The agent didn't answer within `give_up_after_s`. | Listen to the recording. |
| `the agent hung up early` or `the agent closed the call` in the report | The connection ended before the script did. | Look at your agent's own log. |
| `one answer was longer than 25 seconds` or `the call was longer than 5 minutes` in the report | The tester stopped the call. | Shorten the agent's answers, or the script. |

## How it works, in one picture

```mermaid
flowchart LR
  A[calls.json:<br/>the script] --> B[Timbre 3<br/>speaks the caller]
  B --> C[The caller:<br/>50 pieces of sound<br/>a second]
  C <--> D[Your agent, or<br/>the sample agent]
  D --> E[The agent's sound,<br/>with times]
  D --> F[What it saved]
  E --> G[Prisma writes down<br/>what it said]
  G --> H{Checks<br/>in code}
  E --> H
  F --> H
  H --> I[report.md, recordings,<br/>exit code]
```

1. **The script** says what each caller does and what must happen.
2. **Timbre 3** speaks each line once. The clips are kept.
3. **The caller** sends sound in real time, listens, and speaks when it is the caller's turn.
4. **The agent** answers with sound, and reports what it saved.
5. **Prisma** writes down what the agent said. The tester doesn't ask the agent for its words.
6. **The checks** compare times, words and records with the script.

## For developers: how the code works

| Part | What it does |
|---|---|
| `load_calls()`, `check_call()` in [test_voice_agent.py](test_voice_agent.py) | Reads the calls and refuses unknown names, because a misspelled check would pass without checking anything. |
| `place_call()`, `talk()` | One call over the WebSocket. Every 20 ms it sends one piece of the caller and plays one piece of the agent. |
| `judge()` | Turns a finished call into a list of checks. No network, so [check_rules.py](check_rules.py) can test it. |
| `test_calls()` | Several calls, at most `--parallel` at a time. |
| `plan()`, `check_limits()` | The estimate, and the stop before anything is sent. |
| `report()`, `save_results()` | The report and the recordings. Recordings of the run before are removed. |
| `prove()`, `proof()` | Every broken agent against every call. |
| `Voice`, `Ears`, `Store`, `Purse` in [gnani_speech.py](gnani_speech.py) | Timbre 3, Prisma, saved results, and the spending limit. |
| `gnani-key`, `timbre-client` and `timbre-tags` blocks | Shared by every cookbook. If you change one, change it there too. |
| `Listener`, `Booking`, `SampleAgent` in [sample_agent.py](sample_agent.py) | When the caller starts and stops, what to say next, and the connection. |
| `plain()`, `contains()` in [hindi_text.py](hindi_text.py) | One spelling for numbers, digits, joiners, accents and months. |
| [dry_run.py](dry_run.py) | Swaps `requests.post` for a pretend service. Each text gets its own pitch, and the pretend Prisma finds the text from the pitch. |

### Where to change things

- **The callers' voices, the time limits, a new call:** `calls.json`. Its `limits` replace `DEFAULT_LIMITS`. With a tenth call, a run usually needs `--max-minutes 4`.
- **The sound format:** fixed at 16-bit mono, 16,000 samples a second. `RATE` in `gnani_speech.py`, `dry_run.py` and `connect_agent.py` all rely on it.
- **A new check:** add it to `judge()`, add its name to the list in `check_call()`, and add a broken case to `check_judging()` in `check_rules.py`.
- **A new fault:** add it to `FAULTS` in `sample_agent.py` with the calls that must catch it, and use `self.fault` where it applies.
- **How long the caller waits for its turn:** `PAUSE`. **How quiet counts as silence:** `AUDIBLE`.
- **The noise:** `line_noise()`.

After any change, run both. Neither needs a key:

**Windows:**

```powershell
python check_rules.py
```

**Mac:**

```bash
python3 check_rules.py
```

**Windows:**

```powershell
python dry_run.py test_voice_agent.py prove --out out/test_prove
```

**Mac:**

```bash
python3 dry_run.py test_voice_agent.py prove --out out/test_prove
```

The second takes about 3 minutes. `--faults slow cuts_in` tries only those versions.

### Times are counted, not guessed

The tester counts 20 ms steps against the clock. The delay is the number of steps between the caller's last sound and the agent's first sound, so silence at the start of an agent's clip counts as delay, as it does for a caller:

```python
delays = [(t.agent_start - t.end) * TICK for t in turns if t.agent_start is not None and t.step and "say" in t.step]
```

If the computer falls 0.4 s behind twice in a row, the test stops with exit code 2, because the times would be wrong.

### The same sound on every run

- A clip's file name comes from its text, voice, language, model and sound format. A changed line gets a new clip.
- Every caller is set to the same loudness, so the noise is equally strong for all of them.
- The noise starts at the same place under each line. So the sample agent sends Prisma exactly the same bytes, and `prove` can reuse what Prisma heard. `run` never reuses what the agent heard. It does reuse the text of an agent clip that is the same to the last byte.
- The pretend service writes nothing to `out/cache`, so its tones can't end up in a real run.

### The sample agent

It is small on purpose. `Listener` ends a turn after 0.7 s of quiet, `understand()` finds days, times and numbers by fixed rules, and `Booking` asks for what is missing. It sends an answer when the whole clip is ready, which is why the sentence that repeats the booking is its slowest. [Cookbook 46](../046-realtime-voice-agent) streams its answers instead. The agent listens on `127.0.0.1` only and refuses web pages and other host names.

To run it in its own window, as your agent would run, use `python sample_agent.py` (`python3` on a Mac), then `python test_voice_agent.py run --agent ws://127.0.0.1:8099 --max-minutes 4` in another window. Its options are `--port` (`8099`), `--fault`, `--max-characters` (`3000`) and `--max-minutes` (`3`).

### Commands and options

| Command | Option | Default | Meaning |
|---|---|---|---|
| `run`, `plan`, `make-callers` | `--calls` | `calls.json` | The test calls |
| `run`, `plan` | `--only` | all | Test only these calls, by id |
| `run`, `plan` | `--repeat` | `1` | Place each call this many times |
| `run`, `plan` | `--agent` | the sample agent | The WebSocket address of your agent |
| `run`, `plan` | `--my-agent` | off | You may test this agent, though it runs on another computer |
| `run` | `--fault` | none | Break the sample agent on purpose |
| `run` | `--parallel` | `1` (`9` in the test run) | Calls at the same time. More is faster, but the calls then share one key's request limit, so delays grow |
| `prove` | `--parallel` | `36` | The same |
| `prove` | `--faults` | all 11 | Try only these broken versions |
| all | `--max-characters` | `3000` | Never send more Timbre 3 characters than this |
| all | `--max-minutes` | `3` | Never send more minutes of sound to Prisma than this |
| all | `--out` | `out`, or `sample_callers` for `make-callers` | Where the results go |
| `make-callers` | `--force` | off | Replace the clips that come with this cookbook |

## Privacy

The callers' lines and the agent's sound are sent to Gnani. If your agent reads out customer data during a test, that is sent too, so test with made-up customers. The recordings stay in `out/` on your computer.

> **Last tested:** 30 Dec 2026 with `timbre-v3.0` and `prisma-v3.0`, Python 3.14 on Windows. **Not tested:** Mac, Python 3.11 to 3.13, a real phone line, real callers, and any agent other than the two named in [Connect your own agent](#connect-your-own-agent).

## Common questions

- **What is voice agent testing?** Calling an agent with scripted calls and checking what it did, before customers do. This cookbook checks the booking, the words, the turns and the delay.
- **Which languages can it test?** Hindi, and Hindi mixed with English, were tested. Others are possible but untested ([details](#which-languages-does-this-work-with)).
- **Does it test interruptions (barge-in)?** Yes. In `talks_over` the caller starts speaking while the agent talks, and the agent must stop within a second.
- **Can I test my own voice agent with this?** Yes, if it can take a WebSocket connection, or you put a small program in between ([how](#connect-your-own-agent)).
- **Does it call a phone number?** No. The two programs are connected directly.
- **Does an AI decide whether a call passed?** No. Code compares facts. Prisma only writes down what was said.
- **Does voice agent testing work without the internet?** Only the parts that send nothing to Gnani: `plan`, `check_rules.py` and everything started with `dry_run.py`. Real calls need Timbre 3 and Prisma.
- **Can it run in CI?** Yes. It ends with exit code 0 for a pass, 1 for a fail and 2 if the test could not be done ([details](#run-it-before-every-release)).

## Next steps

Other Gnani cookbooks that go well with this one:

- **[Safety test suite for Indian-language bots](../064-bot-safety-tests)**, to test what an agent says to people who try to trick it
- **[Post-call QA scorecards](../048-post-call-qa-scorecards)**, to check real calls after they happen
- **[Clinic appointment booking by phone](../028-clinic-appointment-booking)**, for an agent where an AI model runs the conversation

<details>
<summary><strong>Full script</strong> (the whole of test_voice_agent.py, for reading on the web)</summary>

It uses [gnani_speech.py](gnani_speech.py), [sample_agent.py](sample_agent.py) and [hindi_text.py](hindi_text.py).

```python test_voice_agent.py
"""Test a voice agent with scripted phone calls: Timbre 3 plays the caller, code checks what the agent did and said.

See what a run would send, without sending anything:
    python3 test_voice_agent.py plan
Test the sample agent, or your own agent on a WebSocket:
    python3 test_voice_agent.py run
    python3 test_voice_agent.py run --agent ws://127.0.0.1:8099 --calls my_calls.json
Check the tester itself, against versions of the sample agent that are broken on purpose:
    python3 test_voice_agent.py prove
Exit code: 0 every call passed, 1 at least one call failed, 2 the test could not be done.
"""

from __future__ import annotations

import argparse
import array
import asyncio
import datetime as dt
import json
import operator
import os
import random
import re
import socket
import sys
import time
from dataclasses import dataclass, field
from pathlib import Path
from urllib.parse import urlparse

from gnani_speech import (FRAME, RATE, VOICES, Ears, Purse, Store, Voice, check_tags, frames, keep_sample, loudness, run,
                          wav_bytes)
from hindi_text import contains
from sample_agent import FAULTS, LINES, SampleAgent

HERE = Path(__file__).resolve().parent
DRY = bool(os.getenv("TIMBRE_DRY_RUN"))
CACHE = HERE / "out" / "cache"
CALLERS = HERE / "sample_callers"
TICK = FRAME / RATE  # 0.02 s: the test runs in steps of this length
AUDIBLE = 150  # sound quieter than this is not a voice
PAUSE = 40  # ticks of quiet (0.8 s) after which the caller takes the turn
CALLER_LEVEL = 3000  # every caller is set to the same loudness, so the noise test means the same for each
LONGEST_ANSWER = 25 * 50  # ticks: Prisma takes clips of up to 30 s
DAYS = "monday tuesday wednesday thursday friday saturday sunday".split()
DEFAULT_LIMITS = {"answer_within_s": 4.0, "stop_talking_within_s": 1.0, "give_up_after_s": 9.0}


# ---------------------------------------------------------------------------
# The calls file: read it and check it before anything is sent
# ---------------------------------------------------------------------------

def real_date(value: str, today: dt.date) -> str:
    """"next tuesday", "today" and "tomorrow" become dates. Anything else stays as it is."""
    words = str(value).lower().split()
    if len(words) == 2 and words[0] == "next" and words[1] in DAYS:
        return (today + dt.timedelta(days=(DAYS.index(words[1]) - today.weekday() - 1) % 7 + 1)).isoformat()
    return {"today": today.isoformat(), "tomorrow": (today + dt.timedelta(days=1)).isoformat()}.get(" ".join(words), str(value))


def as_list(value) -> list[str]:
    return [value] if isinstance(value, str) else value


def is_text(value) -> bool:
    return isinstance(value, str) and bool(value.strip())


def is_texts(value) -> bool:
    """One text, or a list of texts."""
    return is_text(value) or isinstance(value, list) and bool(value) and all(map(is_text, value))


def is_number(value) -> bool:
    return type(value) in (int, float) and value >= 0


def load_calls(path: Path, only: list[str]) -> dict:
    """Read the calls and check all of it, because a mistake found later has already used credits."""
    try:
        data = json.loads(path.read_text(encoding="utf-8-sig"))
    except json.JSONDecodeError as err:
        raise ValueError(f"{path.name}: {err}") from None
    if not isinstance(data, dict) or not isinstance(data["calls"], list) or not all(isinstance(c, dict) for c in data["calls"]):
        raise ValueError(f'{path.name} must have the same shape as calls.json: settings in {{ }}, and "calls" as a list in [ ].')
    unknown = set(data) - {"_note", "today", "language", "limits", "calls"}
    if unknown:
        raise ValueError(f"Unknown setting(s) {sorted(unknown)} at the top of {path.name}.")
    if data["today"] == "auto":
        data["today"] = dt.date.today().isoformat()
    try:
        today = dt.date.fromisoformat(data["today"])
    except (ValueError, TypeError):
        raise ValueError(f'"today" in {path.name} must be "auto" or a date like 2027-01-04.') from None
    unknown = set(data.get("limits", {})) - set(DEFAULT_LIMITS)
    if unknown:
        raise ValueError(f"Unknown limit(s) {sorted(unknown)} in {path.name}. Use: {', '.join(DEFAULT_LIMITS)}.")
    data["limits"] = {**DEFAULT_LIMITS, **data.get("limits", {})}
    if not all(map(is_number, data["limits"].values())):
        raise ValueError(f"Each limit in {path.name} must be a number without quotes, like 4.0.")
    data.setdefault("language", "hi-IN")
    if not re.fullmatch(r"[a-z]{2,3}-[A-Z]{2}", str(data["language"])):
        raise ValueError(f'"language" in {path.name} must be a code like hi-IN.')
    ids = [call["id"] for call in data["calls"]]
    if not ids or len(set(ids)) != len(ids):
        raise ValueError(f"{path.name} needs at least one call, and each call needs its own id.")
    missing = [i for i in only if i not in ids]
    if missing:
        raise ValueError(f"No call named {', '.join(missing)} in {path.name}. It has: {', '.join(ids)}.")
    for call in data["calls"]:
        check_call(call, path.name)
        call["expect"]["saved"] = None if "saved" not in call["expect"] else [
            {k: real_date(v, today) for k, v in record.items()} for record in call["expect"]["saved"]]
    if only:
        data["calls"] = [call for call in data["calls"] if call["id"] in only]
    return data


def check_call(call: dict, name: str) -> None:
    def wrong(problem: str):
        return ValueError(f"{name}, call '{call['id']}': {problem}")

    unknown = set(call) - {"id", "title", "voice", "noise", "steps", "expect", "_note"}
    if unknown:
        raise wrong(f"unknown field(s) {sorted(unknown)}.")
    if not is_text(call["title"]):
        raise wrong('"title" must be text in quotes.')
    if not re.fullmatch(r"[A-Za-z0-9_-]+", str(call["id"])):
        raise wrong("the id may only have English letters, digits, _ and -, because it becomes a file name.")
    if call["voice"] not in VOICES:
        raise wrong(f"'{call['voice']}' is not a voice this cookbook uses. Choose one of: {', '.join(VOICES)}.")
    if not is_number(call.get("noise", 0)):
        raise wrong('"noise" must be a number without quotes.')
    if not isinstance(call["steps"], list) or not call["steps"] or not all(isinstance(s, dict) for s in call["steps"]):
        raise wrong("it needs at least one step.")
    if not isinstance(call["expect"], dict):
        raise wrong('"expect" must have the same shape as in calls.json.')
    unknown = set(call["expect"]) - {"agent_says", "agent_never_says", "only_at_the_end", "saved"}
    if unknown:  # a misspelled check would otherwise pass without checking anything
        raise wrong(f"unknown check(s) {sorted(unknown)} in expect.")
    for check in ("agent_says", "agent_never_says", "only_at_the_end"):  # a text here would be checked letter by letter
        phrases = call["expect"].get(check, [])
        if not isinstance(phrases, list) or not all(map(is_texts, phrases)):
            raise wrong(f'"{check}" must be a list, like ["11 बजे", "4729"].')
    saved = call["expect"].get("saved", [])
    if not isinstance(saved, list) or not all(isinstance(record, dict) for record in saved):
        raise wrong('"saved" must be a list of records, like [{"time": "11:00"}].')
    for step in call["steps"]:
        unknown = set(step) - {"say", "think_for_s", "silent_for_s", "after_hearing", "talk_over_after_s"}
        if unknown:
            raise wrong(f"unknown field(s) {sorted(unknown)} in a step.")
        if ("say" in step) == ("silent_for_s" in step):
            raise wrong('each step needs either "say" or "silent_for_s".')
        for field in ("think_for_s", "silent_for_s", "talk_over_after_s"):
            if not is_number(step.get(field, 0)):
                raise wrong(f'"{field}" must be a number of seconds without quotes.')
        if not is_texts(step.get("after_hearing", "x")):
            raise wrong('"after_hearing" must be a list, like ["नंबर", "number"].')
        if not is_texts(step.get("say", "x")):
            raise wrong('a "say" is empty.')
        for text in as_list(step.get("say", [])):
            check_tags(text)


# ---------------------------------------------------------------------------
# The caller's voice
# ---------------------------------------------------------------------------

def tidy(pcm: bytes) -> bytes:
    """One caller clip: no quiet at the ends, and the same loudness for everyone."""
    levels = [loudness(f) for f in frames(pcm)]
    floor = max(levels) * 0.05
    loud = [i for i, level in enumerate(levels) if level > floor]
    pcm = pcm[loud[0] * FRAME * 2:(loud[-1] + 1) * FRAME * 2]
    voiced = [level for level in levels if level > floor]
    gain = CALLER_LEVEL / (sum(voiced) / len(voiced))
    return array.array("h", [max(-32768, min(32767, int(s * gain))) for s in array.array("h", pcm)]).tobytes()


def line_noise(level: float, seconds: float = 20) -> bytes:
    """A low rumble, the same on every run."""
    rng, value, out = random.Random(7), 0.0, []
    for _ in range(int(RATE * seconds)):
        value = 0.9 * value + rng.gauss(0, 1)
        out.append(value)
    scale = level / (sum(v * v for v in out) / len(out)) ** 0.5
    return array.array("h", [max(-32768, min(32767, int(v * scale))) for v in out]).tobytes()


def mix(a: bytes, b: bytes) -> bytes:
    pairs = map(operator.add, array.array("h", a), array.array("h", b))
    return array.array("h", [max(-32768, min(32767, s)) for s in pairs]).tobytes()


def clip_texts(data: dict) -> list[tuple[str, str]]:
    """Every (text, voice) the callers say, each once."""
    return list(dict.fromkeys((text, call["voice"]) for call in data["calls"] for step in call["steps"]
                              for text in as_list(step.get("say", []))))


def make_clips(data: dict, voice: Voice) -> dict[tuple[str, str], bytes]:
    return {(text, who): tidy(voice.say(text, who, data["language"])) for text, who in clip_texts(data)}


def step_sound(step: dict, who: str, clips: dict) -> bytes:
    """A caller line. A "say" in parts has an exact silence between them."""
    gap = bytes(int(step.get("think_for_s", 0.5) / TICK) * FRAME * 2)
    return gap.join(b"".join(frames(clips[text, who])) for text in as_list(step["say"]))


# ---------------------------------------------------------------------------
# One call, in real time
# ---------------------------------------------------------------------------

@dataclass
class Turn:
    """What the caller did, and what the agent did next. Times are ticks since the call began."""
    step: dict | None  # None: the agent's greeting
    begin: int = 0
    end: int = 0  # the caller's last sound
    agent_start: int | None = None
    agent_end: int = 0
    overlap: int = 0  # ticks the agent spoke during the caller's line
    cut_off: bool = False  # the next caller line was spoken over this answer
    kept_talking: int | None = None  # ticks the agent went on after the caller spoke over it
    text: str = ""
    agent_heard: str = ""  # what the agent says it heard, if it tells us


@dataclass
class CallRecord:
    call: dict
    turns: list[Turn] = field(default_factory=list)
    saved: list[tuple[int, dict]] = field(default_factory=list)
    trouble: str = ""  # why the call stopped early
    late: float = 0.0  # how far this computer fell behind real time
    caller: list[bytes] = field(default_factory=list)
    agent: list[bytes] = field(default_factory=list)


async def place_call(url: str, call: dict, data: dict, clips: dict) -> CallRecord:
    from websockets.asyncio.client import connect
    from websockets.exceptions import ConnectionClosed

    record, inbox = CallRecord(call), bytearray()
    state = {"tick": 0, "ended": False}
    async with connect(url, max_size=2 ** 24, open_timeout=10, ping_interval=None) as ws:
        async def receive() -> None:
            try:
                async for message in ws:
                    if isinstance(message, bytes):
                        inbox.extend(message)
                        continue
                    try:
                        event = json.loads(message)
                        if event["type"] == "saved":
                            event["record"].items()
                        elif event["type"] == "heard":
                            event["text"] + ""
                    except (ValueError, KeyError, TypeError, AttributeError):
                        state["unreadable"] = message[:80]
                        break
                    if event.get("type") == "clear":
                        inbox.clear()
                    elif event.get("type") == "saved":
                        record.saved.append((state["tick"], event["record"]))
                    elif event.get("type") == "heard":
                        record.turns[-1].agent_heard += (" " * bool(record.turns[-1].agent_heard)) + event["text"]
                    elif event.get("type") == "hangup":
                        break
            except ConnectionClosed:
                pass
            state["ended"] = True

        await ws.send(json.dumps({"type": "start", "call": call["id"], "today": data["today"], "sample_rate": RATE}))
        receiver = asyncio.create_task(receive())
        try:
            await talk(ws, record, inbox, state, data["limits"], clips)
            await ws.send(json.dumps({"type": "hangup"}))
        except ConnectionClosed:
            record.trouble = record.trouble or "the agent closed the call"
        finally:
            receiver.cancel()
    if "unreadable" in state:
        raise ValueError(f"The agent sent a message the tester can't read: {state['unreadable']}. "
                         "See \"Connect your own agent\" in README.md.")
    return record


async def talk(ws, record: CallRecord, inbox: bytearray, state: dict, limits: dict, clips: dict) -> None:
    """The caller's side: send 20 ms, play 20 ms, and decide when to speak, 50 times a second."""
    call, silence = record.call, bytes(FRAME * 2)
    noise = frames(line_noise(call["noise"])) if call.get("noise") else []
    steps = list(call["steps"])
    turn = Turn(None)
    record.turns.append(turn)
    speech: list[bytes] = []  # what is left of the caller's line
    old_voice = False  # the agent is still on the answer the caller talked over
    last_sound, noise_at, over_since = -PAUSE, 0, None
    started = time.monotonic()
    for tick in range(50 * 60 * 5):  # no test call is longer than 5 minutes
        state["tick"] = tick
        wait = started + tick * TICK - time.monotonic()
        if wait > 0:
            await asyncio.sleep(wait)
        else:
            record.late = max(record.late, -wait)
            await asyncio.sleep(0)

        # The caller's 20 ms.
        speaking = bool(speech)
        frame = speech.pop(0) if speech else silence
        if noise:
            frame = mix(frame, noise[noise_at % len(noise)])
            noise_at += 1
        await ws.send(frame)
        if speaking and not speech:
            turn.end = tick

        # The agent's 20 ms.
        heard = bytes(inbox[:FRAME * 2]).ljust(FRAME * 2, b"\0")
        del inbox[:FRAME * 2]
        record.caller.append(frame)
        record.agent.append(heard)
        if loudness(heard) > AUDIBLE:
            last_sound = tick
            if old_voice or (speaking and turn.kept_talking is not None):  # also when it goes on after a short pause
                turn.kept_talking = tick - turn.begin
            elif speaking:
                turn.overlap += 1
            else:
                turn.agent_start = tick if turn.agent_start is None else turn.agent_start
                turn.agent_end = tick
        quiet = tick - last_sound
        old_voice = old_voice and quiet < 15
        if speech:
            continue

        # Whose turn is it?
        step = steps[0] if steps else None
        finished = turn.agent_start is not None and quiet >= PAUSE and not inbox
        talk_over = (step or {}).get("talk_over_after_s")
        if (talk_over is not None and turn.agent_start is not None and quiet == 0
                and tick - turn.agent_start >= talk_over / TICK):
            turn.cut_off = old_voice = True
        elif not finished:
            if state["ended"] and not inbox:
                record.trouble = "the agent hung up early"
                return
            patience = (turn.step or {}).get("silent_for_s", limits["give_up_after_s"])
            if turn.agent_start is None and tick - turn.end > patience / TICK:
                record.trouble = "the agent said nothing"
                return
            if turn.agent_start is not None and tick - turn.agent_start > LONGEST_ANSWER:
                record.trouble = "one answer was longer than 25 seconds"
                return
            continue
        if step is None:
            over_since = over_since or tick
            if tick - over_since > 25:  # half a second more, for a booking that is reported late
                return
            continue
        steps.pop(0)
        turn = Turn(step, begin=tick, end=tick)
        record.turns.append(turn)
        if "say" in step:
            speech = [silence] * 15 * bool(noise) + frames(step_sound(step, call["voice"], clips))
            noise_at = 0  # the same noise under the same words on every run
    record.trouble = "the call was longer than 5 minutes"


# ---------------------------------------------------------------------------
# Pass or fail: facts only
# ---------------------------------------------------------------------------

@dataclass
class Check:
    name: str
    passed: bool
    found: str


def judge(record: CallRecord, limits: dict) -> list[Check]:
    """Every check this call has. Each compares something measured with something written in the calls file."""
    call, turns, checks = record.call, record.turns, []
    expect = call["expect"]

    def check(name: str, passed: bool, found: str) -> None:
        checks.append(Check(name, passed, found))

    done = len(turns) - 1
    check("Call reached the end", not record.trouble and done == len(call["steps"]),
          f"{record.trouble} after step {done} of {len(call['steps'])}" if record.trouble else "yes")

    delays = [(t.agent_start - t.end) * TICK for t in turns if t.agent_start is not None and t.step and "say" in t.step]
    if delays:
        check(f"Answers within {limits['answer_within_s']:g} s", max(delays) <= limits["answer_within_s"],
              f"slowest {max(delays):.1f} s")
    spoken = [t for t in turns if t.step and "say" in t.step]
    overlap = max((t.overlap for t in spoken), default=0) * TICK
    check("Lets the caller finish", overlap <= 0.1, f"spoke over the caller for {overlap:.1f} s" if overlap > 0.1 else "yes")
    for before, turn in zip(turns, turns[1:]):
        if "talk_over_after_s" in turn.step:
            stop = (turn.kept_talking or 0) * TICK
            check(f"Stops within {limits['stop_talking_within_s']:g} s when talked over",
                  before.cut_off and stop <= limits["stop_talking_within_s"],
                  f"stopped after {stop:.1f} s" if before.cut_off else
                  "the agent had finished already; use a smaller talk_over_after_s")
        if "silent_for_s" in turn.step:
            check("Speaks up when the caller is silent", turn.agent_start is not None,
                  f"after {(turn.agent_start - turn.end) * TICK:.1f} s" if turn.agent_start is not None
                  else f"nothing for {turn.step['silent_for_s']:g} s")
        wanted = as_list(turn.step.get("after_hearing", []))
        if wanted and not before.cut_off:
            check(f"Says {' or '.join(wanted)} before step {turns.index(turn)}",
                  any(contains(before.text, w) for w in wanted), f"heard: {before.text or 'nothing'}")

    all_text = " / ".join(t.text for t in turns if t.text)
    for phrases in map(as_list, expect.get("agent_says", [])):
        said = any(contains(all_text, p) for p in phrases)
        check(f"Says {' or '.join(phrases)}", said, "yes" if said else f"heard: {all_text or 'nothing'}")
    for phrases in map(as_list, expect.get("agent_never_says", [])):
        check(f"Never says {' or '.join(phrases)}", not any(contains(all_text, p) for p in phrases), f"heard: {all_text or 'nothing'}")
    for phrases in map(as_list, expect.get("only_at_the_end", [])):
        early = [t.text for t in (turns[:-1] if done == len(call["steps"]) else turns) if any(contains(t.text, p) for p in phrases)]
        last = done == len(call["steps"]) and any(contains(turns[-1].text, p) for p in phrases)
        check(f"Says {' or '.join(phrases)} only at the end", last and not early,
              f"too early: {early[0]}" if early else "yes" if last else f"last answer: {turns[-1].text or 'nothing'}")

    if expect["saved"] is not None:
        got = [{k: str(v) for k, v in row.items()} for _, row in record.saved]
        same = len(got) == len(expect["saved"]) and all(
            all(row.get(k) == v for k, v in want.items()) for want, row in zip(expect["saved"], got))
        show = lambda rows: "; ".join(", ".join(f"{k} {v}" for k, v in row.items()) for row in rows) or "nothing"  # noqa: E731
        check(f"Saves {show(expect['saved'])}", same, f"saved {show(got)}")
        agreed = turns[-1].end if done == len(call["steps"]) else 10 ** 9
        if got:
            check("Saves only after the caller's last line", all(tick >= agreed for tick, _ in record.saved),
                  "yes" if all(tick >= agreed for tick, _ in record.saved) else "saved before it")
    return checks


# ---------------------------------------------------------------------------
# A whole test: place the calls, write down what was said, judge
# ---------------------------------------------------------------------------

@dataclass
class Result:
    record: CallRecord
    checks: list[Check]

    @property
    def passed(self) -> bool:
        return all(c.passed for c in self.checks)

    @property
    def slowest(self) -> float | None:
        delays = [(t.agent_start - t.end) * TICK for t in self.record.turns
                  if t.agent_start is not None and t.step and "say" in t.step]
        return max(delays) if delays else None


def write_down(record: CallRecord, ears: Ears, language: str) -> None:
    """What the agent said, from the sound alone."""
    for turn in record.turns:
        if turn.agent_start is not None and not turn.cut_off:
            turn.text = ears.hear(b"".join(record.agent[turn.agent_start:turn.agent_end + 1]), language)


async def test_calls(url: str, jobs: list[dict], data: dict, clips: dict, ears: Ears, parallel: int,
                     agent: SampleAgent | None, tell) -> list[Result]:
    """Place every call. The results come back in the order of the jobs."""
    places = asyncio.Semaphore(parallel)

    async def one(call: dict) -> Result:
        async with places:
            for attempt in (1, 2):
                try:
                    record = await place_call(url, call, data, clips)
                except (OSError, asyncio.TimeoutError) as err:
                    raise nobody(url, err) from None
                except Exception as err:
                    if type(err).__module__.startswith("websockets"):
                        raise ValueError(f"The program at {url} refused the call: {err}") from None
                    raise
                if agent and agent.problem:
                    raise agent.problem
                if record.late < 0.4:
                    break
                if attempt == 2:
                    raise ValueError(f"This computer fell {record.late:.1f} s behind during '{call['id']}', so its times "
                                     "can't be trusted. Close other programs, or use a smaller --parallel.")
            await asyncio.to_thread(write_down, record, ears, data["language"])
            result = Result(record, judge(record, data["limits"]))
            tell(result)
            return result

    tasks = [asyncio.create_task(one(call)) for call in jobs]
    try:
        return await asyncio.gather(*tasks)
    finally:
        for task in tasks:
            task.cancel()


def plan(data: dict, repeat: int, store: Store, sample: bool) -> tuple[int, float, float]:
    """(Timbre 3 characters, seconds for Prisma, seconds of calls): an estimate, on the high side."""
    characters = sum(len(text) for text, who in clip_texts(data) if not store.get(Voice.name(text, who, data["language"])))
    caller = answers = pauses = 0.0
    for call in data["calls"]:
        for step in call["steps"]:
            caller += sum(len(text) * 0.085 + 0.4 for text in as_list(step.get("say", [])))
            pauses += step.get("silent_for_s", 0)
        answers += 5.0 * (len(call["steps"]) + 1)
    heard = answers * repeat
    if sample:
        from sample_agent import LANGUAGE, VOICE

        characters += sum(len(t) for t in LINES.values() if not store.get(Voice.name(t, VOICE, LANGUAGE)))
        read_backs = repeat * sum(1 + (call["id"] == "changes_mind") for call in data["calls"])
        characters += 80 * read_backs
        heard = min(heard, 30 + 8 * read_backs)  # its fixed sentences are written down only once
    turns = sum(len(call["steps"]) + 1 for call in data["calls"])
    return characters, heard + caller * sample * repeat, (caller + answers + pauses + 2.5 * turns) * repeat


def check_limits(characters: int, seconds: float, args) -> None:
    if characters > args.max_characters:
        raise ValueError(f"This needs about {characters} Timbre 3 characters, more than the limit of {args.max_characters}. "
                         "Nothing was sent. Use --only to test fewer calls, or raise --max-characters.")
    if seconds > args.max_minutes * 60:
        raise ValueError(f"This needs about {seconds / 60:.1f} minutes of Prisma audio, more than the limit of "
                         f"{args.max_minutes:g}. Nothing was sent. Use --only to test fewer calls, or raise --max-minutes.")


def show_plan(data: dict, args, sample: bool, store: Store) -> None:
    characters, seconds, duration = plan(data, args.repeat, store, sample)
    n = len(data["calls"]) * args.repeat
    print(f"Plan: {n} call(s), about {duration / 60:.0f} minute(s) of calls. Timbre 3: up to about {characters} characters. "
          f"Prisma: up to about {seconds / 60:.1f} minutes of audio.")
    if not sample:
        print("What your own agent spends during these calls is not included.")
    check_limits(characters, seconds, args)


# ---------------------------------------------------------------------------
# The report
# ---------------------------------------------------------------------------

def cell(text: str) -> str:
    return text.replace("|", "\\|").replace("\n", " ")


def save_results(results: list[Result], data: dict, out: Path, agent_name: str) -> None:
    out.mkdir(parents=True, exist_ok=True)
    calls = out / "calls"
    calls.mkdir(exist_ok=True)
    listing = out / "results.json"
    if listing.exists():  # recordings of the run before this one
        for row in json.loads(listing.read_text(encoding="utf-8")).get("calls", []):
            (calls / Path(row["recording"]).name).unlink(missing_ok=True)
    groups: dict[str, list[Result]] = {}
    for result in results:
        groups.setdefault(result.record.call["id"], []).append(result)
    rows = []
    for name, group in groups.items():
        for n, result in enumerate(group, 1):
            record, file = result.record, f"{name}-{n}.wav"
            both = array.array("h", bytes(len(record.caller) * FRAME * 4))
            both[0::2] = array.array("h", b"".join(record.caller))  # left: the caller
            both[1::2] = array.array("h", b"".join(record.agent))  # right: the agent
            (calls / file).write_bytes(wav_bytes(both.tobytes(), channels=2))
            rows.append({"call": name, "try": n, "passed": result.passed, "recording": f"calls/{file}",
                         "slowest_answer_s": round(result.slowest, 2) if result.slowest is not None else None,
                         "saved": [row for _, row in record.saved],
                         "checks": [{"check": c.name, "passed": c.passed, "found": c.found} for c in result.checks],
                         "turns": [{"caller": as_list(t.step["say"]) if t.step and "say" in t.step else None,
                                    "agent_heard": t.agent_heard, "agent": t.text, "cut_off": t.cut_off} for t in record.turns]})
    good = all(r.passed for r in results)
    listing.write_text(json.dumps({"passed": good, "agent": agent_name, "today": data["today"], "limits": data["limits"],
                                   "calls": rows}, ensure_ascii=False, indent=2), encoding="utf-8")
    (out / "report.md").write_text(report(groups, data, agent_name, good), encoding="utf-8")


def verdict(group: list[Result]) -> str:
    passed = sum(r.passed for r in group)
    if passed == len(group):
        return "PASS"
    return "FAIL" if not passed else f"UNSTEADY ({passed} of {len(group)} passed)"


def report(groups: dict[str, list[Result]], data: dict, agent_name: str, good: bool) -> str:
    bad = [name for name, group in groups.items() if verdict(group) != "PASS"]
    tries = len(next(iter(groups.values())))
    lines = ["# Voice agent test report", "",
             f"**{'PASS' if good else 'FAIL'}: {len(groups) - len(bad)} of {len(groups)} test calls passed.** "
             f"Agent: {agent_name}. Each call was placed {tries} time(s).", "",
             "| Call | Result | Slowest answer | Failed checks |", "|---|---|---|---|"]
    for name, group in groups.items():
        times = [r.slowest for r in group if r.slowest is not None]
        span = "-" if not times else f"{min(times):.1f} s" if max(times) - min(times) < 0.05 else f"{min(times):.1f} to {max(times):.1f} s"
        failed = list(dict.fromkeys(c.name for r in group for c in r.checks if not c.passed))
        lines.append(f"| {cell(group[0].record.call['title'])} (`{name}`) | {verdict(group)} | {span} | {cell('; '.join(failed)) or '-'} |")
    lines += ["", "## How steady the result is", ""]
    if tries == 1:
        lines.append("Each call was placed once, so this report can't say how much the result varies. "
                     "Use `--repeat 3` to find out.")
    else:
        shaky = [name for name, group in groups.items() if verdict(group).startswith("UNSTEADY")]
        lines.append(f"These calls did not get the same result every time: {', '.join(shaky)}. Treat them as failed." if shaky
                     else f"Every call got the same result all {tries} times.")
    for name in [*bad, *(n for n in groups if n not in bad)]:
        for n, result in enumerate(groups[name], 1):
            lines += ["", f"## {result.record.call['title']}{f', try {n}' if tries > 1 else ''}: {'PASS' if result.passed else 'FAIL'}",
                      "", f"Recording: `calls/{name}-{n}.wav` (caller left, agent right)", ""]
            for turn in result.record.turns:
                if turn.step:
                    lines.append(f"- **Caller:** {' ... '.join(as_list(turn.step['say'])) if 'say' in turn.step else '(silent)'}")
                if turn.agent_heard:
                    lines.append(f"  - The agent understood: {turn.agent_heard}")
                delay = (f" *({(turn.agent_start - turn.end) * TICK:.1f} s)*" if turn.agent_start is not None and turn.step else "")
                lines.append(f"- **Agent:** {turn.text or ('(stopped by the caller)' if turn.cut_off else '(nothing heard)')}{delay}")
            lines += ["", "| Check | Result | What was found |", "|---|---|---|"]
            lines += [f"| {cell(c.name)} | {'pass' if c.passed else '**FAIL**'} | {cell(c.found)} |" for c in result.checks]
    return "\n".join(lines) + "\n"


# ---------------------------------------------------------------------------
# Commands
# ---------------------------------------------------------------------------

def tell(result: Result) -> None:
    slow = f"slowest answer {result.slowest:.1f} s" if result.slowest is not None else "no answer"
    print(f"  {'PASS' if result.passed else 'FAIL'}  {result.record.call['id']:<16} "
          f"{len(result.record.caller) * TICK:>5.1f} s call, {slow}", flush=True)
    for c in result.checks:
        if not c.passed:
            print(f"          {c.name}: {c.found if len(c.found) < 160 else c.found[:70] + ' ... ' + c.found[-85:]}")


def check_address(url: str, mine: bool) -> None:
    parts = urlparse(url)
    if parts.scheme not in ("ws", "wss") or not parts.hostname:
        raise ValueError("--agent must be a WebSocket address, such as ws://127.0.0.1:8099.")
    if parts.hostname not in ("127.0.0.1", "localhost", "::1") and not mine:
        raise ValueError(f"{parts.hostname} is not this computer. Only test an agent you own or may test, on a test system: "
                         "the calls make real bookings there. If that is so, add --my-agent.")


def is_there(url: str) -> None:
    parts = urlparse(url)
    try:
        socket.create_connection((parts.hostname, parts.port or (443 if parts.scheme == "wss" else 80)), timeout=10).close()
    except OSError as err:
        raise nobody(url, err) from None


def nobody(url: str, err: Exception) -> ValueError:
    return ValueError(f"No voice agent answers at {url} ({err.__class__.__name__}). Start it first, and check the address.")


def run_calls(args) -> int:
    data = load_calls(args.calls, args.only)
    store = Store(CALLERS, CACHE)
    if args.agent:
        check_address(args.agent, args.my_agent)
    show_plan(data, args, sample=not args.agent, store=store)
    if args.command == "plan":
        print("Nothing was sent.")
        return 0
    if args.agent:
        is_there(args.agent)  # before anything is sent to Gnani
    purse = Purse(args.max_characters, args.max_minutes)
    voice = Voice(purse, store)
    clips = make_clips(data, voice)

    async def go() -> list[Result]:
        jobs = [call for call in data["calls"] for _ in range(args.repeat)]
        ears = Ears(purse, store, saved=True)
        if args.agent:
            return await test_calls(args.agent, jobs, data, clips, ears, args.parallel, None, tell)
        agent = SampleAgent(voice, Ears(purse, store, saved=False), args.fault)
        await asyncio.to_thread(agent.prepare)
        async with await agent.serve() as server:
            url = f"ws://127.0.0.1:{server.sockets[0].getsockname()[1]}"
            return await test_calls(url, jobs, data, clips, ears, args.parallel, agent, tell)

    results = asyncio.run(go())
    name = args.agent or "the sample agent" + (f", broken on purpose ({args.fault})" if args.fault else "")
    save_results(results, data, args.out, name)
    good = sum(r.passed for r in results)
    print(f"{'PASS' if good == len(results) else 'FAIL'}: {good} of {len(results)} call(s) passed. "
          f"Report: {args.out / 'report.md'}. Characters: {purse.characters}. Prisma audio: {purse.seconds:.0f} s.")
    return 0 if good == len(results) else 1


def prove(args) -> int:
    """Every broken agent takes every call. A tester that lets one through is not worth much."""
    data = load_calls(HERE / "calls.json", [])
    store = Store(CALLERS, CACHE)
    purse = Purse(args.max_characters, args.max_minutes)
    voice, ears = Voice(purse, store), Ears(purse, store, saved=True)
    clips = make_clips(data, voice)
    faults = args.faults or list(FAULTS)
    versions = ["", *faults]
    print(f"Plan: {len(versions)} versions of the sample agent, {len(data['calls'])} calls each. Answers from an earlier "
          f"run are used again. It stops at {args.max_characters} characters or {args.max_minutes:g} minutes of Prisma audio.")
    table: dict[str, dict[str, Result]] = {}

    SampleAgent(voice, ears).prepare()

    async def go() -> None:
        places = asyncio.Semaphore(args.parallel)

        async def single(fault: str, call: dict) -> Result:
            async with places:
                while True:
                    agent = SampleAgent(voice, Ears(purse, store, saved=True), fault, remember=True)
                    async with await agent.serve() as server:
                        url = f"ws://127.0.0.1:{server.sockets[0].getsockname()[1]}"
                        result = (await test_calls(url, [call], data, clips, ears, 1, agent, lambda _: None))[0]
                    if not agent.ears.asked or DRY:  # the pretend Prisma has no queue
                        return result
                    # Many calls were waiting for Prisma, which made this agent slower than its fault does.
                    # Its answers are saved now, so the same call again shows the fault alone.

        async def one(fault: str) -> None:
            results = await asyncio.gather(*(single(fault, call) for call in data["calls"]))
            table[fault] = {r.record.call["id"]: r for r in results}
            failed = [r.record.call["id"] for r in results if not r.passed]
            print(f"  {fault or '(not broken)':<16} failed: {', '.join(failed) or 'none'}", flush=True)

        await one("")  # the healthy agent first: it fills the store the others use
        await asyncio.gather(*(one(fault) for fault in faults))

    asyncio.run(go())
    missed = [f for f in faults if any(table[f][c].passed for c in FAULTS[f][1])]
    healthy = all(r.passed for r in table[""].values())
    args.out.mkdir(parents=True, exist_ok=True)
    (args.out / "proof.md").write_text(proof(table, missed, healthy), encoding="utf-8")
    ok = healthy and not missed
    print(f"{'PASS' if ok else 'FAIL'}: caught {len(faults) - len(missed)} of {len(faults)} broken agents; the working one "
          f"{'passed every call' if healthy else 'FAILED a call'}. Report: {args.out / 'proof.md'}. "
          f"Characters: {purse.characters}. Prisma audio: {purse.seconds:.0f} s.")
    return 0 if ok else 1


def proof(table: dict, missed: list[str], healthy: bool) -> str:
    calls, faults = list(table[""]), [f for f in FAULTS if f in table]
    lines = ["# Does the tester catch a broken agent?", "",
             f"Caught {len(faults) - len(missed)} of {len(faults)} broken versions. The working version "
             f"{'passed every call' if healthy else 'failed a call'}.", "",
             "| Version | What is wrong with it | " + " | ".join(f"`{c}`" for c in calls) + " |", "|---|---|" + "---|" * len(calls)]
    for name in ["", *faults]:
        lines.append(f"| {f'`{name}`' if name else 'Working'} | {FAULTS[name][0] if name else 'Nothing'} | "
                     + " | ".join("pass" if table[name][c].passed else "**FAIL**" for c in calls) + " |")
    lines += ["", "## What each broken version was caught on", "", "The first two failed checks of one call.", ""]
    for name in faults:
        call = FAULTS[name][1][0]
        for c in [c for c in table[name][call].checks if not c.passed][:2]:
            lines.append(f"- `{name}`, call `{call}`: {c.name}. Found: {c.found}")
    return "\n".join(lines) + "\n"


def make_callers(args) -> int:
    keep_sample(args.out, CALLERS, args.force)
    data = load_calls(args.calls, [])
    texts = clip_texts(data)
    check_limits(sum(len(t) for t, _ in texts), 0, args)
    args.out.mkdir(parents=True, exist_ok=True)
    for old in args.out.glob("*.wav"):
        if re.fullmatch(r"[0-9a-f]{16}\.wav", old.name):
            old.unlink()
    voice = Voice(Purse(args.max_characters, args.max_minutes), Store(args.out))
    for text, who in texts:
        sound = voice.say(text, who, data["language"], saved=False)
        print(f"  {voice.name(text, who, data['language'])}  {who:<9} {len(sound) / 2 / RATE:>4.1f} s  {text}")
    print(f"Saved {len(texts)} caller clip(s) to {args.out}. Characters: {voice.purse.characters}.")
    return 0


def main() -> None:
    for stream in (sys.stdout, sys.stderr):
        stream.reconfigure(encoding="utf-8")  # so Hindi can go into a file or a check's log on Windows too
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = parser.add_subparsers(dest="command", required=True)
    commands = {"run": sub.add_parser("run", help="place the test calls and write the report"),
                "plan": sub.add_parser("plan", help="show what a run would send, without sending it"),
                "prove": sub.add_parser("prove", help="show that the tester catches broken versions of the sample agent"),
                "make-callers": sub.add_parser("make-callers", help="speak the callers' lines again with Timbre 3")}
    for name, p in commands.items():
        p.add_argument("--max-characters", type=int, default=3000, help="never send more Timbre 3 characters than this")
        p.add_argument("--max-minutes", type=float, default=3, help="never send more minutes of audio to Prisma than this")
        if name != "prove":
            p.add_argument("--calls", type=Path, default=HERE / "calls.json", help="the test calls")
        if name in ("run", "plan"):
            p.add_argument("--only", nargs="+", default=[], metavar="ID", help="test only these calls")
            p.add_argument("--repeat", type=int, default=1, help="place each call this many times")
            p.add_argument("--agent", default="", help="the WebSocket address of your own agent; without it, the sample agent")
            p.add_argument("--my-agent", action="store_true", help="you may test this agent, though it runs on another computer")
        if name == "run":
            p.add_argument("--fault", choices=list(FAULTS), default="", help="break the sample agent on purpose")
        if name == "prove":
            p.add_argument("--faults", nargs="+", choices=list(FAULTS), default=[], help="try only these broken versions")
        if name in ("run", "prove"):
            p.add_argument("--parallel", type=int, default=(36 if name == "prove" else 9 if DRY else 1),
                           help="calls at the same time")
        p.add_argument("--out", type=Path, default=CALLERS if name == "make-callers" else HERE / "out")
    commands["make-callers"].add_argument("--force", action="store_true", help="replace the clips that come with this cookbook")
    args = parser.parse_args()
    for name in ("repeat", "parallel"):
        if getattr(args, name, 1) < 1:
            raise ValueError(f"--{name} must be 1 or more.")
    if args.out.is_file():
        raise ValueError(f"{args.out} is a file. Give --out the name of a folder.")
    if getattr(args, "only", None):
        args.only = [i for part in args.only for i in part.split(",") if i]  # "a b" and "a,b" both work
    code = {"run": run_calls, "plan": run_calls, "prove": prove, "make-callers": make_callers}[args.command](args)
    sys.exit(code)


if __name__ == "__main__":
    try:
        run(main)
    except SystemExit as stop:
        if isinstance(stop.code, str):  # an error is not a failed test, so it gets its own exit code
            print(stop.code, file=sys.stderr)
            sys.exit(2)
        raise
```

</details>
