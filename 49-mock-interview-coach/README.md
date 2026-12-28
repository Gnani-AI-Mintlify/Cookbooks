# 49 · Mock interview coach

Practise a job interview out loud: an AI interviewer asks the questions, listens to your answers, and gives you a score, spoken feedback and a stronger sample answer. Built on Gnani Timbre v3.0, Gnani Prisma v3.0 and Gnani Evon v3.5.

| | |
|---|---|
| Models | Gnani Timbre v3.0 (text-to-speech), Gnani Prisma v3.0 (speech-to-text), Gnani Evon v3.5 (LLM) |
| You need | No coding. A microphone to practise for real. |
| Time | 10 minutes |

> **You'll need a Gnani API key.** Get it at [app.gnani.ai/voice](https://app.gnani.ai/voice?utm_source=github&utm_medium=cookbook&utm_campaign=gnani-cookbooks&utm_content=49-mock-interview-coach). New accounts get free credits, and Step 1 shows you how.

## Contents

- [What you get](#what-you-get)
- [How it fits together](#how-it-fits-together)
- [Before you start](#before-you-start)
- [Step 1: Get your Gnani API key](#step-1-get-your-gnani-api-key)
- [Try Gnani in 30 seconds](#try-gnani-in-30-seconds)
- [Step 2: Install Python](#step-2-install-python)
- [Step 3: Open this folder in a terminal](#step-3-open-this-folder-in-a-terminal)
- [Step 4: Install and preview](#step-4-install-and-preview)
- [Step 5: Run it with your key](#step-5-run-it-with-your-key)
- [Step 6: Practise for your own interview](#step-6-practise-for-your-own-interview)
- [Troubleshooting](#troubleshooting)
- [For developers](#for-developers)
- [Testing](#testing)
- [FAQ](#faq)

## What you get

Candidates rarely get to rehearse an interview and hear honest feedback. This coach:

- **asks each question out loud** in a natural voice, and says up front that it is an AI
- **listens to your full answer**, even past 30 seconds (long answers are split at pauses with context carried across)
- **scores it from 1 to 5** against what a good answer covers, which you write for each question
- **speaks two sentences of feedback** straight away: the score and the most useful tip
- **saves a written report** with what went well, what to improve and a stronger sample answer for every question

The sample is a bank customer-support interview in English. Any role and any of the 10 languages work.

## How it fits together

```mermaid
flowchart LR
    J[interview.json<br/>questions + what a<br/>good answer covers] --> T1[Gnani Timbre v3.0<br/>asks]
    T1 --> U[You answer<br/>out loud]
    U --> P[Gnani Prisma v3.0<br/>split at pauses]
    P -- your answer --> E[Gnani Evon v3.5<br/>score 1-5, tips,<br/>stronger answer]
    E -- 2 sentences --> T2[Gnani Timbre v3.0<br/>spoken feedback]
    E --> R[report.md]
```

## Before you start

- A computer with Windows 10 or later, or macOS 12 or later.
- Your own Gnani API key (see Step 1).
- A microphone, to answer out loud with `--mic`.

## Step 1: Get your Gnani API key

Everything this cookbook makes comes from Gnani's models, so you need your own key. It takes about two minutes, and new accounts get free credits.

1. Open [app.gnani.ai/voice](https://app.gnani.ai/voice?utm_source=github&utm_medium=cookbook&utm_campaign=gnani-cookbooks&utm_content=49-mock-interview-coach) and sign up.
2. Open the **API keys** page and create a key.
3. Copy the key and keep it somewhere private, such as a note only you can see. You'll paste it in Step 5.

Treat the key like a password: don't share it or put it in code you upload.

## Try Gnani in 30 seconds

Before installing anything, hear Gnani speak and listen, with your key from Step 1 and the `curl` command that comes with Windows 10+ and every Mac. Open a terminal (Step 3.3 shows how) and run these one at a time, putting your key in place of `paste-your-key-here`.

**1. Remember your key for this terminal window**

**Windows**

```bat
set GNANI_API_KEY=paste-your-key-here
```

**Mac**

```bash
export GNANI_API_KEY=paste-your-key-here
```

**2. Make Gnani Timbre speak.** It saves and plays `hello.wav`.

**Windows**

```bat
curl -s https://api.vachana.ai/api/v1/tts/inference -H "X-API-Key-ID: %GNANI_API_KEY%" -H "Content-Type: application/json" -d "{\"text\":\"Namaste! Yeh Gnani Timbre ki awaaz hai.\",\"voice\":\"Shivani\",\"model\":\"timbre-v3.0\",\"language\":\"hi-IN\",\"audio_config\":{\"container\":\"wav\",\"sample_rate\":24000}}" -o hello.wav && start hello.wav
```

**Mac**

```bash
curl -s https://api.vachana.ai/api/v1/tts/inference -H "X-API-Key-ID: $GNANI_API_KEY" -H "Content-Type: application/json" -d '{"text":"Namaste! Yeh Gnani Timbre ki awaaz hai.","voice":"Shivani","model":"timbre-v3.0","language":"hi-IN","audio_config":{"container":"wav","sample_rate":24000}}' -o hello.wav && open hello.wav
```

**3. Make Gnani Prisma listen to that file.** It prints the transcript as JSON.

**Windows**

```bat
curl -s https://api.vachana.ai/stt/v3 -H "X-API-Key-ID: %GNANI_API_KEY%" -F audio_file=@hello.wav -F model=prisma-v3.0 -F language_code=indic-auto
```

**Mac**

```bash
curl -s https://api.vachana.ai/stt/v3 -H "X-API-Key-ID: $GNANI_API_KEY" -F audio_file=@hello.wav -F model=prisma-v3.0 -F language_code=indic-auto
```

If you hear the voice and see the words come back, your key works and you're ready for the full cookbook below.

## Step 2: Install Python

Python runs these scripts. You need version 3.9 or later. Not sure if you have it? Carry on to Step 3, and if a command in Step 4 says `command not found` or `not recognized`, come back here.

**Windows**

1. Go to [python.org/downloads](https://www.python.org/downloads/) and click the yellow **Download Python** button.
2. Run the installer. On the first screen, tick **Add python.exe to PATH**, then click **Install Now**.

**Mac**

1. Go to [python.org/downloads](https://www.python.org/downloads/) and click the yellow **Download Python** button.
2. Open the downloaded file and follow the installer.
3. When it finishes, a Finder window opens. Double-click **Install Certificates.command** in it. This lets Python make secure connections.

## Step 3: Open this folder in a terminal

A terminal is a window where you type commands. Each grey box below holds one command: copy it, paste it into the terminal, press **Enter**, and wait until the terminal is ready for the next one (the line ending in `>` or `%` comes back).

> If you're reading this file in a text editor rather than on GitHub, each box shows up as lines starting with three backticks (```). Copy only the command between them, never the backtick lines.

**3.1 Get the files.** On this repository's GitHub page, click the green **Code** button, then **Download ZIP**. Unzip it:

- **Windows:** right-click the ZIP, choose **Extract All**, then **Extract**. (Opening the ZIP without extracting won't work.)
- **Mac:** double-click the ZIP.

**3.2 Find this cookbook's folder.** Inside the unzipped folder, find the folder named `49-mock-interview-coach`.

**3.3 Open a terminal inside it.**

- **Windows:** open the `49-mock-interview-coach` folder in File Explorer. Click the address bar at the top, type `cmd` and press **Enter**. A Command Prompt opens, already inside the folder.
- **Mac:** open **Terminal** (press Cmd+Space, type Terminal, press Enter). Type `cd` followed by a space, but don't press Enter yet. Drag the `49-mock-interview-coach` folder from Finder into the Terminal window, then press **Enter**.

**3.4 Check you're in the right place.**

**Windows**

```bat
dir
```

**Mac**

```bash
ls
```

You should see `README.md` and `interview_coach.py` in the list. If not, go back to 3.3.

## Step 4: Install and preview

**4.1 Make a private space for this cookbook** (a virtual environment). This takes a few seconds.

**Windows**

```bat
python -m venv .venv
```

**Mac**

```bash
python3 -m venv .venv
```

**4.2 Turn it on.**

**Windows**

```bat
.venv\Scripts\activate
```

**Mac**

```bash
source .venv/bin/activate
```

You'll now see `(.venv)` at the start of the line. It stays on until you close the terminal.

<details>
<summary><b>Windows: using PowerShell instead of Command Prompt?</b></summary>

Command Prompt (Step 3.3) needs nothing extra. PowerShell blocks the activate command by default and says "running scripts is disabled on this system". Run **one** of these two, then do Step 4.2 again.

**Option A: allow scripts in this window only.** Nothing changes for good. Run it again in every new window.

```powershell
Set-ExecutionPolicy -Scope Process Bypass -Force
```

**Option B: allow scripts in general.** You run it once and it covers every PowerShell window you open from now on, for your Windows account only. Unsigned scripts downloaded from the internet stay blocked. To undo it later, run `Set-ExecutionPolicy -Scope CurrentUser Undefined -Force`.

```powershell
Set-ExecutionPolicy -Scope CurrentUser RemoteSigned -Force
```

</details>

**4.3 Install what it needs.** This takes up to a minute.

**Windows**

```bat
pip install -r requirements.txt
```

**Mac**

```bash
pip install -r requirements.txt
```

It ends with `Successfully installed ...`. If you also see `[notice] A new release of pip is available`, ignore it.

**4.4 Run the preview.** It goes through every step with the sample files but sends nothing to Gnani, so it needs no key. It uses the sample recorded answers and simulates Prisma, Evon and Timbre.

**Windows**

```bat
python interview_coach.py samples/support_executive.json --answers samples/answers --dry-run
```

**Mac**

```bash
python3 interview_coach.py samples/support_executive.json --answers samples/answers --dry-run
```

You should see something like this (numbers can differ slightly):

```text
  coach: Hello, I'm your practice interviewer. I'm an AI, so treat this as rehearsal. I'll ask three questions. Take your time with each answer.
  coach: Tell me about yourself and why you want this role.
  you: Hi, I am Kavya. I worked for two years in a telecom call centre handling billing questions. I want to move to banking because I like solving money problems for people.
  coach: (preview) That answer scores 4 out of 5. Add one specific example next time.
  coach: A customer is angry because money was debited twice. How do you handle the call?
  you: First I would let the customer speak and say sorry for the trouble. Then I would check the transactions and tell them the extra amount will come back in five to seven days.
  coach: (preview) That answer scores 4 out of 5. Add one specific example next time.
  coach: A caller asks you to share their OTP over the phone to speed things up. What do you do?
  you: I would tell them I cannot take the OTP and that the bank never asks for it.
  coach: (preview) That answer scores 2 out of 5. Add one specific example next time.
  coach: That's the end of the practice. Your overall score is 10 out of 15. Your written feedback is saved.
Overall 10/15. Written feedback: out/dry-run/interviews/support_executive_20261208-153210.md
[dry run] 11 request(s), 679 characters, 33.3 s of audio, 3 LLM call(s)
This was a preview: nothing was sent to Gnani and the audio is silent or simulated.
Get your Gnani API key at https://app.gnani.ai/voice?utm_source=github&utm_medium=cookbook&utm_campaign=gnani-cookbooks&utm_content=49-mock-interview-coach , then run the same command without --dry-run.
```

## Step 5: Run it with your key

**5.1 Run it for real.**

**Windows**

```bat
python interview_coach.py samples/support_executive.json --mic
```

**Mac**

```bash
python3 interview_coach.py samples/support_executive.json --mic
```

The first time, it asks for your key. Paste the key from Step 1 and press **Enter**. Nothing shows while you paste, which is normal; on Windows, right-click to paste. It checks the key with Gnani and saves it in a file called `.env` in this folder, so you only do this once. Never share `.env` or upload it to GitHub.

It asks the first question out loud. Answer it, then stay quiet for two seconds so it knows you've finished. After each answer you hear a score and a tip. The written feedback is saved in `out/interviews/` after each question, so a practice that stops halfway keeps the answers you already gave. Open the `.md` file to read it.

No microphone? Try the sample answers: `python interview_coach.py samples/support_executive.json --answers samples/answers`.

**5.2 Open the result.**

**Windows**

```bat
start out\interviews
```

**Mac**

```bash
open out/interviews
```

**If the key step doesn't work.** Press **Ctrl+C** to stop. Then put the key in the settings file yourself, with these two commands:

**Windows**

```bat
copy .env.example .env
```

**Mac**

```bash
cp .env.example .env
```

**Windows**

```bat
notepad .env
```

**Mac**

```bash
open -e .env
```

In the window that opens, paste your key straight after `GNANI_API_KEY=` with no spaces, so the line looks like `GNANI_API_KEY=abc123...`. Save, close the window, and run the Step 5.1 command again.

**Coming back later.** Open a terminal in this folder again (Step 3.3), turn the virtual environment back on (Step 4.2), then run the command you want. You don't need to repeat 4.1 or 4.3.

## Step 6: Practise for your own interview

On a Mac, type `python3` wherever this section says `python`.

Copy `samples/support_executive.json` and change it:

```json
{
  "role": "Data analyst (fintech)",
  "language": "en-IN",
  "voice": "Harshad",
  "intro": "Hello, I'm your practice interviewer. I'm an AI...",
  "questions": [
    {"id": "q1", "ask": "Walk me through a dashboard you built.",
     "good_answer": "Business question, data sources, key metric, one decision it changed."}
  ]
}
```

The `good_answer` line is what the coach compares your answer with, so make it specific. For a Hindi interview set `"language": "hi-IN"` and write the questions in Hindi. Then run `python interview_coach.py my-interview.json --mic`.

## Troubleshooting

| If you see | Do this |
|---|---|
| `running scripts is disabled on this system` (Windows) | You're in PowerShell, which blocks the activate command by default. Type `cmd`, press **Enter**, and do Step 4.2 again, or use one of the two PowerShell options under Step 4.2. |
| `'python' is not recognized` (Windows) or `command not found: python3` (Mac) | Python isn't installed, or the terminal was open before you installed it. Redo Step 2 (on Windows, tick **Add python.exe to PATH**), then close the terminal and open a new one. |
| `A Mac pop-up asks to install command line developer tools` | Click **Install**, wait for it to finish, then run the command again. |
| `No such file or directory` or `The system cannot find the path specified` after `cd` | The folder isn't where the command expects. Use the drag-and-drop or address-bar method in Step 3.3 instead. |
| `can't open file ... No such file or directory` when running a `.py` command | The terminal isn't inside this cookbook's folder. Check with Step 3.4: you should see `README.md` in the list. |
| `No module named ...` | The virtual environment is off. Do Step 4.2 again (you should see `(.venv)`), then Step 4.3. |
| `error: externally-managed-environment` when installing | The virtual environment is off. Do Step 4.2 first, then run Step 4.3 again. |
| `[notice] A new release of pip is available` | Nothing is wrong. You can ignore it. |
| `SSL: CERTIFICATE_VERIFY_FAILED` (Mac) | Open Finder > Applications > the Python 3 folder, double-click **Install Certificates.command**, then run the command again. |
| `It asks for the key again, or says the key was not accepted` | Use the settings-file method under "If the key step doesn't work" in Step 5. |
| `Error: use --mic to answer out loud, or --answers with a folder of recordings` | Add `--mic`, or `--answers` followed by a folder of recordings. |
| `Error: interview file not found` | Check the file name and that you are in this cookbook's folder (Step 3). |
| `Error: GNANI_API_KEY is not set` | Do Step 1 to get a key, then run the command again and paste it when asked. |
| `Error: the Gnani API returned 401` | The key is wrong or was deleted. Copy it again from app.gnani.ai into `.env`. |
| `Error: the Gnani API returned 403` | The message says which: the key is no longer active (copy a fresh one from app.gnani.ai into `.env`), or it has no access to this service (ask Gnani to turn it on). If neither helps, check your credits there. |
| `Error: the Gnani API returned 429` | Too many requests at once. The script already retries; wait a minute and run it again. |
| `Error: could not reach the Gnani API` | Check your internet connection, VPN or office proxy, then run it again. |
| `Error: microphone input needs the sounddevice package` | Run `pip install sounddevice` with the virtual environment turned on (Step 4.2). |
| `The microphone hears nothing` | On a Mac, open System Settings > Privacy & Security > Microphone and turn on Terminal, then close and reopen Terminal. On Windows, open Settings > Privacy > Microphone and allow desktop apps. Use headphones so it doesn't hear its own voice. |

## For developers

### How it works

1. Each question is spoken with Timbre (`POST /api/v1/tts/inference`, `model: timbre-v3.0`).
2. Your answer is recorded until you pause for two seconds, then cut at pauses into pieces under 25 seconds. Each piece goes to Prisma (`POST /stt/v3`, `model: prisma-v3.0`) with the previous text as `previous_text`.
3. Evon (`evon-v3.5`) gets the question, what a good answer covers and your answer, and returns JSON with a score, what went well, what to improve, a stronger answer and two spoken sentences.
4. The spoken sentences go back through Timbre; everything else goes into the report. The LLM step runs on Gnani Evon v3.5 with the same key, so one key covers the whole pipeline.

### Options

Run `python interview_coach.py --help` for the same list.

| Option | Default | What it does |
|---|---|---|
| `interview` | required | interview JSON: role, questions and what good answers cover |
| `--answers` | - | folder of recorded answers named <question id>.wav, instead of a microphone |
| `--mic` | off | answer out loud through your microphone |
| `--max-answer` | `120` | longest answer in seconds with --mic |
| `--out` | `out` | output folder |
| `--dry-run` | off | simulate Prisma, Evon and Timbre |

### How Gnani Evon v3.5 is used here

- **Model and endpoint.** `evon-v3.5` through the OpenAI-compatible endpoint `https://api.vachana.ai/v1`, with the same `GNANI_API_KEY`. `gnani.LLM` in `gnani.py` wraps it.
- **No thinking pause.** Evon reasons before answering by default, and those tokens count towards `max_tokens`. These calls send `reasoning_effort: "none"` so answers start straight away, which matters for voice.
- **Structured output.** Feedback comes back as JSON with a score, tips, a stronger answer and two spoken sentences.
- **Low temperature.** Extraction and scoring calls use 0 to 0.2, so the same input gives the same result.
- **Language check.** When the reply has to be in a particular language, `gnani.ensure_language` checks the script and asks Evon once to rewrite if it answered in the wrong one.
- **Where to change the prompt.** Search the script for `llm.chat`; each call's instructions are in its `system` message.

### Change it

- **Follow-up questions.** After each answer, ask Evon for one follow-up question based on what you said, and speak it before moving on.
- **Delivery feedback.** Count filler words ("um", "matlab", "basically") and words per minute from the transcript and add them to the report.
- **Campus programmes.** Load question banks per role and share the reports with placement cells.
- **Harder interviewer.** Change the system prompt in `main()` from "encouraging but honest" to "strict panel interviewer".

### Production notes

- **Long answers.** There's no 30-second limit on answers; they are split at pauses automatically.
- **Privacy.** Answers can include personal details. Reports stay on the candidate's computer.
- **Fairness.** Scores are guidance from an AI, not a hiring decision. Say so if you offer it to candidates.

The shared client `gnani.py` paces requests to the plan limit, retries 429 and 5xx responses with backoff, and turns API errors into one-line messages. The same file is copied into cookbooks 46 to 57: if you fix it in one, copy the fix to the others.

## Testing

`TESTING.md` in this folder lists what to check by hand. To run the automatic check:

**Windows**

```bat
python tests/test_smoke.py
```

**Mac**

```bash
python3 tests/test_smoke.py
```

It runs the sample in preview mode. Add `--live` to run it for real with your key.

## FAQ

**Can I answer for more than 30 seconds?**
Yes. Answers up to two minutes are split at pauses and transcribed with context carried across.

**What does the feedback include?**
A 1 to 5 score, what went well, what to improve and a stronger sample answer.

**Can I practise in Hindi?**
Yes. Set the interview's language to `hi-IN` and write the questions in Hindi.

**Does the coach say it is an AI?**
Yes, in its introduction.

**Where is the written feedback?**
In a Markdown file in `out/interviews/`, one per practice session. It is updated after every question. If the practice stopped early, the file says "Not finished" and has no overall score.

---

Last tested: 2026-12-21. Dry run, and a live run against the Gnani API on the sample recordings (Windows, Python 3.14).
