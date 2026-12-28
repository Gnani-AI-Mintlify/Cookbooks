# 53 · Code-switched standup to decisions, blockers and tickets

Turn a Hinglish engineering standup recording into decisions, blockers and owner-assigned tasks with timestamps, a Slack digest, and Linear and Jira issue payloads. Built on Gnani Prisma v3.0 Batch and Gnani Evon v3.5.

| | |
|---|---|
| Models | Gnani Prisma v3.0 Batch (speech-to-text, speaker labels) and Gnani Evon v3.5 (LLM) |
| You need | No coding. You copy and paste commands. |
| Time | 15 minutes |

> **You'll need a Gnani API key.** Get it at [app.gnani.ai/voice](https://app.gnani.ai/voice?utm_source=github&utm_medium=cookbook&utm_campaign=gnani-cookbooks&utm_content=53-standup-action-items). New accounts get free credits, and Step 1 shows you how.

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
- [Step 6: Use your own standup](#step-6-use-your-own-standup)
- [Troubleshooting](#troubleshooting)
- [For developers](#for-developers)
- [Testing](#testing)
- [FAQ](#faq)

## What you get

Indian engineering standups sound like "API latency spike ho rahi hai, Thursday tak fix push kar denge". This cookbook turns that into clean notes:

- **Decisions** ("bring back the Redis cache, not a read replica"), with who decided and when it was said.
- **Blockers**, with who is blocked and who can unblock them.
- **Tasks** with an owner, a due date ("Thursday tak" becomes the coming Thursday) and a priority. If the day isn't clear, the ticket says "check the date". Evon can still mix up two days said close together, so read the dates before you use `--post`.
- **A per-person update**: what each person did, is doing, and is stuck on.

Every decision, blocker and task has the `[mm:ss]` timestamp where it was said, and it goes into Slack, Linear and Jira too. The per-person updates in `notes.json` have none. You get a Slack digest (`slack_digest.md` and Block Kit JSON), and issue payloads for Linear and Jira. With `--post` and your Slack, Linear or Jira keys in `.env`, it sends them too. The sample team (Rahul, Priya, Arjun) is made up.

## How it fits together

```mermaid
flowchart LR
    A[Standup recording<br/>Hinglish] --> B[Gnani Prisma v3.0 Batch<br/>speakers + timestamps<br/>team jargon]
    B -- "[00:11] Priya: ..." --> E[Gnani Evon v3.5<br/>decisions, blockers,<br/>tasks, owners]
    E --> D[Due dates<br/>resolved in code]
    D --> S[Slack digest<br/>+ Block Kit JSON]
    D --> L[Linear issues]
    D --> J[Jira issues]
    S -. --post .-> SL[(Slack)]
    L -. --post .-> LI[(Linear)]
    J -. --post .-> JI[(Jira)]
```

## Before you start

- A computer with Windows 10 or later, or macOS 12 or later.
- Your own Gnani API key (see Step 1).

## Step 1: Get your Gnani API key

Everything this cookbook makes comes from Gnani's models, so you need your own key. It takes about two minutes, and new accounts get free credits.

1. Open [app.gnani.ai/voice](https://app.gnani.ai/voice?utm_source=github&utm_medium=cookbook&utm_campaign=gnani-cookbooks&utm_content=53-standup-action-items) and sign up.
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

**3.2 Find this cookbook's folder.** Inside the unzipped folder, find the folder named `53-standup-action-items`.

**3.3 Open a terminal inside it.**

- **Windows:** open the `53-standup-action-items` folder in File Explorer. Click the address bar at the top, type `cmd` and press **Enter**. A Command Prompt opens, already inside the folder.
- **Mac:** open **Terminal** (press Cmd+Space, type Terminal, press Enter). Type `cd` followed by a space, but don't press Enter yet. Drag the `53-standup-action-items` folder from Finder into the Terminal window, then press **Enter**.

**3.4 Check you're in the right place.**

**Windows**

```bat
dir
```

**Mac**

```bash
ls
```

You should see `README.md` and `app.py` in the list. If not, go back to 3.3.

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

**4.4 Run the preview.** It goes through every step with the sample files but sends nothing to Gnani, so it needs no key. It uses the reference transcript of the sample standup and a simulated Evon answer.

**Windows**

```bat
python app.py --dry-run
```

**Mac**

```bash
python3 app.py --dry-run
```

You should see something like this (numbers can differ slightly):

```text
  transcribing: COMPLETED
[00:00] Rahul: ठीक है, standup शुरू करते हैं। मैं Rahul। कल मैंने payment webhook का retry logic merge किया। आज load test चलाऊँगा।
[00:09] Priya: Priya here। API latency spike हो रही है, p95 अब 800 ms तक जा रहा है। Thursday तक fix push कर देंगे। Blocker यह है कि staging database का access नहीं है।
[00:21] Arjun: Arjun। मैंने तय किया है कि हम Redis cache वापस लाएँगे, Postgres read replica नहीं। Priya का access मैं आज शाम तक दिलवा दूँगा।
[00:30] Rahul: ठीक है। और release अगले Monday ही रहेगी, freeze Friday को।

*Engineering standup · Tue 08 Dec*

*Decisions*
• (preview) Bring back the Redis cache instead of a Postgres read replica _(Arjun, 00:27)_
• (preview) Release stays next Monday; code freeze on Friday _(Rahul, 00:38)_

*Blockers*
• (preview) No access to the staging database _(Priya, 00:12)_

*Tasks*
• *Priya*: (preview) Fix API latency spike (p95 at 800 ms) (due 2026-12-10) _(00:12)_
• *Arjun*: (preview) Get Priya access to the staging database (due 2026-12-08) _(00:27)_
• *Rahul*: (preview) Run load test on payment webhook retries (due 2026-12-08) _(00:00)_

Files in out/dry-run/standup: transcript.txt, notes.json, slack_digest.md, slack_payload.json, linear_issues.json, jira_issues.json
[dry run] 2 request(s), 35.5 s of audio, 1 LLM call(s)
This was a preview: nothing was sent to Gnani and the audio is silent or simulated.
Get your Gnani API key at https://app.gnani.ai/voice?utm_source=github&utm_medium=cookbook&utm_campaign=gnani-cookbooks&utm_content=53-standup-action-items , then run the same command without --dry-run.
```

## Step 5: Run it with your key

**5.1 Run it for real.**

**Windows**

```bat
python app.py
```

**Mac**

```bash
python3 app.py
```

The first time, it asks for your key. Paste the key from Step 1 and press **Enter**. Nothing shows while you paste, which is normal; on Windows, right-click to paste. It checks the key with Gnani and saves it in a file called `.env` in this folder, so you only do this once. Never share `.env` or upload it to GitHub.

It transcribes the sample standup as a Batch job (usually under a minute), prints the transcript with timestamps and speakers, then the Slack digest. All files are in `out/standup/`. When you run it again, the files of the earlier standup move to a folder called `earlier_DATE-TIME` in there, with any changes you made to them.

**5.2 Open the result.**

**Windows**

```bat
start out\standup\slack_digest.md
```

**Mac**

```bash
open out/standup/slack_digest.md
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

## Step 6: Use your own standup

On a Mac, type `python3` wherever this section says `python`.

1. Record the standup with any app and save it in this folder. The file must be under 10 MB. A phone recording can pass that in 10 minutes, so make a smaller copy first with the free tool [ffmpeg](https://ffmpeg.org/download.html): `ffmpeg -i standup.m4a -vn -ac 1 -ar 16000 -b:a 32k standup.mp3` fits about 40 minutes. Change `32k` to `16k` for up to 80 minutes.
2. If you know who will speak (up to 4 people), pass their names: `python app.py standup.m4a --names "Rahul,Priya,Arjun"`. Otherwise, put your team's jargon and names in `data/glossary.txt`, one per line.
3. **Post the results.** Add any of these to `.env`, then run with `--post`:
   - `SLACK_WEBHOOK_URL` (from a Slack incoming webhook)
   - `LINEAR_API_KEY` and `LINEAR_TEAM_ID`
   - `JIRA_BASE_URL`, `JIRA_EMAIL`, `JIRA_API_TOKEN` and `JIRA_PROJECT_KEY`

Names (`--names`) and jargon keyterms can't be used together; names give better speaker labels, jargon gives better technical words.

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
| `Error: recording not found` | Check the file name and that you are in this cookbook's folder (Step 3). |
| `Error: the recording could not be transcribed (...)` | Open app.gnani.ai to see the job's error; usually the file is silent or not audio. |
| `Error: GNANI_API_KEY is not set` | Do Step 1 to get a key, then run the command again and paste it when asked. |
| `Error: the Gnani API returned 401` | The key is wrong or was deleted. Copy it again from app.gnani.ai into `.env`. |
| `Error: the Gnani API returned 403` | The message says which: the key is no longer active (copy a fresh one from app.gnani.ai into `.env`), or it has no access to this service (ask Gnani to turn it on). If neither helps, check your credits there. |
| `Error: the Gnani API returned 429` | Too many requests at once. The script already retries; wait a minute and run it again. |
| `Error: could not reach the Gnani API` | Check your internet connection, VPN or office proxy, then run it again. |

## For developers

### How it works

1. The recording goes to Prisma v3.0 Batch (`POST /stt/v3/batch/jobs`) with `with_diarization`, `format: codemix`, `language_code: hi-IN,en-IN`, and either `speaker_names` or your glossary as `keyterms`.
2. Segments become lines like `[00:11] Priya: ...`. If speakers are only numbered, Evon works out names from what is said.
3. Evon (`evon-v3.5`) returns decisions, blockers, tasks and people as JSON. Decisions, blockers and tasks each have a timestamp. If it lists no decisions, one more short question asks for just those, so some runs make two Evon calls.
4. Due dates are worked out in code. The code checks each one against the day said in that part of the recording, because Evon can send a day nobody said, or a date that is days wrong. "Next Monday" means the Monday of next week. If the day isn't clear, there is no due date: the digest and the ticket show the words and say "check the date". The Slack Block Kit message, Linear `issueCreate` inputs and Jira REST v3 issue bodies are built from the same data. Each ticket's description ends or starts with where it came from: "From standup at 00:12. Owner: Priya." `linear_issues.json` and `jira_issues.json` hold exactly what `--post` sends (Linear also gets your team ID).
5. With `--post`, each is sent with the keys in `.env`; without them, nothing leaves your computer except the Gnani calls.

### Options

Run `python app.py --help` for the same list.

| Option | Default | What it does |
|---|---|---|
| `audio` | `public/sample.wav` | standup recording |
| `--names` | - | comma-separated names of up to 4 speakers, e.g. "Rahul,Priya,Arjun" |
| `--glossary` | `data/glossary.txt` | team jargon, one term per line (used when --names is not given) |
| `--speakers` | `4` | most people in the meeting |
| `--title` | `Engineering standup` | title for the Slack digest |
| `--today` | - | pretend today is this date, YYYY-MM-DD (for testing) |
| `--post` | off | post to Slack, Linear and Jira using the keys in .env |
| `--out` | `out` | output folder |
| `--dry-run` | off | simulate Prisma and Evon |

### How Gnani Evon v3.5 is used here

- **Model and endpoint.** `evon-v3.5` through the OpenAI-compatible endpoint `https://api.vachana.ai/v1`, with the same `GNANI_API_KEY`. `gnani.LLM` in `gnani.py` wraps it.
- **No thinking pause.** Evon reasons before answering by default, and those tokens count towards `max_tokens`. These calls send `reasoning_effort: "none"` so answers start straight away, which matters for voice.
- **Structured output.** Evon returns JSON lists of decisions, blockers, tasks and per-person updates. All but the per-person updates have a timestamp from the transcript.
- **Low temperature.** Extraction and scoring calls use 0 to 0.2, so the same input gives the same result.
- **Language check.** When the reply has to be in a particular language, `gnani.ensure_language` checks the script and asks Evon once to rewrite if it answered in the wrong one.
- **Where to change the prompt.** Search the script for `llm.chat`; each call's instructions are in its `system` message.

### Change it

- **GitHub issues instead.** Map each task to `POST /repos/{owner}/{repo}/issues` with a token.
- **A daily digest.** Run it on a schedule against the latest recording and `--post` to the team channel.
- **Owner matching.** Map spoken names to Slack user IDs so the digest can @mention owners.
- **Longer meetings.** It already handles long recordings; for planning meetings, add "risks" to the Evon prompt.

### Production notes

- **Accuracy on names.** Pass `--names` when you can; it gives Prisma the speakers' names.
- **Review before posting.** Run without `--post` first and check `notes.json`.
- **Secrets.** Slack, Linear and Jira keys live in `.env`, which is never committed.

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

**Does it understand Hinglish standups?**
Yes. Prisma's code-mix output keeps technical English words in English letters.

**How are owners assigned?**
From who said it or who was asked to do it, worked out by Evon from the transcript.

**Can it post to Slack, Linear or Jira?**
Yes, with `--post` and the matching keys in `.env`.

**Does every item link back to the recording?**
Each decision, blocker and task has the `[mm:ss]` timestamp where it was said, so you can find it in the recording. It is a time, not a clickable link. If Evon gives no time for a task, the ticket says "an unknown time".

**How long can the recording be?**
The file must be under 10 MB: about 40 minutes at 32 kbps, or 80 minutes at 16 kbps. [Step 6](#step-6-use-your-own-standup) has the command that makes a smaller copy.

---

Last tested: 2026-12-21. Dry run, and a live run against the Gnani API on the sample recordings (Windows, Python 3.14).
