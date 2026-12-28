# 48 · Post-call QA scorecards with a spoken manager digest

Score every recorded call against your QA rubric, with the transcript line that proves each score, and give the manager a one-minute spoken summary in their language. Built on Gnani Prisma v3.0 Batch, Gnani Evon v3.5 and Gnani Timbre v3.0.

| | |
|---|---|
| Models | Gnani Prisma v3.0 Batch (speech-to-text), Gnani Evon v3.5 (LLM), Gnani Timbre v3.0 (text-to-speech) |
| You need | No coding. You copy and paste commands. |
| Time | 15 minutes |

> **You'll need a Gnani API key.** Get it at [app.gnani.ai/voice](https://app.gnani.ai/voice?utm_source=github&utm_medium=cookbook&utm_campaign=gnani-cookbooks&utm_content=48-post-call-qa-scorecards). New accounts get free credits, and Step 1 shows you how.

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
- [Step 6: Use your own rubric and calls](#step-6-use-your-own-rubric-and-calls)
- [Troubleshooting](#troubleshooting)
- [For developers](#for-developers)
- [Testing](#testing)
- [FAQ](#faq)

## What you get

Managers can audit only a tiny share of calls, so coaching misses most problems. This cookbook scores every call:

- Prisma Batch transcribes a folder of calls with agent and customer labelled.
- Common formats of personal data (phone and landline, account, card, Aadhaar, PAN, email, UPI ID, customer ID, OTP, PIN and CVV) are masked before anything goes to the LLM. A bare answer such as "चार सात एक नौ" is masked too, when the agent had just asked for it.
- Evon scores the agent on each point of your rubric (0 not done, 1 partly, 2 fully), **quoting the transcript line and its `[mm:ss]` timestamp** behind each score, with a romanised copy for reviewers who don't read the script, and suggests one coaching tip per call.
- Critical points (like the recording disclosure) flag the whole call when missed.
- `scorecards.csv` has one row per call, ready for Excel or a dashboard.
- Evon writes a short digest of the batch, and Timbre speaks it in the manager's language: `manager_digest.wav`.

One of the three sample calls skips the recording disclosure on purpose, so you can see a critical miss.

Each call gets a **PASS or FAIL** (at least `--pass-mark` percent, 70 by default, and no critical miss) and its own scorecard file in `scorecards/`, so you can drop in a single recording too.

> **Privacy.** Call recordings are personal data under India's DPDP Act, and RBI guidelines apply to banks. Personal data is masked before scoring, but the recordings themselves still need consent and secure handling. The sample calls are synthetic: scripted, and voiced with Gnani Timbre.

## How it fits together

```mermaid
flowchart LR
    C[Call recordings] --> B[Gnani Prisma v3.0 Batch<br/>agent and customer]
    B -- turns --> M[Mask PII]
    M --> E[Gnani Evon v3.5<br/>score vs rubric<br/>quote evidence]
    RB[rubric.json] --> E
    E --> CSV[scorecards.csv]
    E -- averages --> D[Gnani Evon v3.5<br/>90-word digest]
    D --> T[Gnani Timbre v3.0<br/>manager's language]
    T --> W[manager_digest.wav]
```

## Before you start

- A computer with Windows 10 or later, or macOS 12 or later.
- Your own Gnani API key (see Step 1).

## Step 1: Get your Gnani API key

Everything this cookbook makes comes from Gnani's models, so you need your own key. It takes about two minutes, and new accounts get free credits.

1. Open [app.gnani.ai/voice](https://app.gnani.ai/voice?utm_source=github&utm_medium=cookbook&utm_campaign=gnani-cookbooks&utm_content=48-post-call-qa-scorecards) and sign up.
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

**3.2 Find this cookbook's folder.** Inside the unzipped folder, find the folder named `48-post-call-qa-scorecards`.

**3.3 Open a terminal inside it.**

- **Windows:** open the `48-post-call-qa-scorecards` folder in File Explorer. Click the address bar at the top, type `cmd` and press **Enter**. A Command Prompt opens, already inside the folder.
- **Mac:** open **Terminal** (press Cmd+Space, type Terminal, press Enter). Type `cd` followed by a space, but don't press Enter yet. Drag the `48-post-call-qa-scorecards` folder from Finder into the Terminal window, then press **Enter**.

**3.4 Check you're in the right place.**

**Windows**

```bat
dir
```

**Mac**

```bash
ls
```

You should see `README.md` and `qa_scorecards.py` in the list. If not, go back to 3.3.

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

**4.4 Run the preview.** It goes through every step with the sample files but sends nothing to Gnani, so it needs no key. It simulates Prisma, Evon and Timbre. The preview scores come from simple phrase checks, so you can see the scorecard layout.

**Windows**

```bat
python qa_scorecards.py samples/calls --names samples/names.txt --dry-run
```

**Mac**

```bash
python3 qa_scorecards.py samples/calls --names samples/names.txt --dry-run
```

You should see something like this (numbers can differ slightly):

```text
  transcribing: COMPLETED
  call_001: PASS 100%
      pass greeting               [00:00] done
      pass recording_disclosure   [00:00] done
      pass identity_check         [00:10] done
      pass clear_next_step        [00:31] done
      pass courtesy               [00:31] done
  call_002: PASS 100%
      pass greeting               [00:00] done
      pass recording_disclosure   [00:00] done
      pass identity_check         [00:14] done
      pass clear_next_step        [00:25] done
      pass courtesy               [00:25] done
  sales_call: FAIL 12%  CRITICAL MISS: recording_disclosure
      pass greeting               [00:00] done
      MISS recording_disclosure   not found in the call
      MISS identity_check         not found in the call
      MISS clear_next_step        not found in the call
      MISS courtesy               not found in the call
Average 71%, 1 call(s) with a critical miss.
Digest: आज 3 कॉल की जाँच हुई। औसत स्कोर 71 प्रतिशत रहा। 1 कॉल में ज़रूरी बात छूट गई। सबसे कमज़ोर हिस्सा: recording_disclosure।
Files in out/dry-run/qa: scorecards.csv, scorecards.json, manager_digest.wav
[dry run] 3 request(s), 118 characters, 116.8 s of audio, 4 LLM call(s)
This was a preview: nothing was sent to Gnani and the audio is silent or simulated.
Get your Gnani API key at https://app.gnani.ai/voice?utm_source=github&utm_medium=cookbook&utm_campaign=gnani-cookbooks&utm_content=48-post-call-qa-scorecards , then run the same command without --dry-run.
```

## Step 5: Run it with your key

**5.1 Run it for real.**

**Windows**

```bat
python qa_scorecards.py samples/calls --names samples/names.txt
```

**Mac**

```bash
python3 qa_scorecards.py samples/calls --names samples/names.txt
```

The first time, it asks for your key. Paste the key from Step 1 and press **Enter**. Nothing shows while you paste, which is normal; on Windows, right-click to paste. It checks the key with Gnani and saves it in a file called `.env` in this folder, so you only do this once. Never share `.env` or upload it to GitHub.

It transcribes the 3 calls as one Batch job, scores each with Evon, and writes `scorecards.csv`, `scorecards.json` (with the quoted evidence) and `manager_digest.wav` to `out/qa/`. Play the digest to hear the summary in Hindi. For a Tamil-speaking manager add `--manager-language ta-IN`.

A Batch job can wait in Gnani's queue for a few minutes before it starts; the program keeps checking, so leave it running. On the sample calls, expect `call_001` and `call_002` to pass and `sales_call` to fail on the missing recording disclosure (it was written that way). In a real run on 21 December 2026 they scored 100%, 88% and 19%. Exact scores vary a little between runs, because Evon does the scoring.

**5.2 Open the result.**

**Windows**

```bat
start out\qa\manager_digest.wav
```

**Mac**

```bash
open out/qa/manager_digest.wav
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

## Step 6: Use your own rubric and calls

On a Mac, type `python3` wherever this section says `python`.

1. Copy `samples/rubric.json` and write your own criteria. Each needs an `id`, a `weight`, and a `description` written the way you'd explain it to a new QA analyst. Mark must-haves with `"critical": true`. `look_for` phrases are optional examples.
2. Put a day's calls in a folder (each under 10 MB; for a bigger one, make a smaller copy with [ffmpeg](https://ffmpeg.org/download.html): `ffmpeg -i call.wav -ar 16000 -b:a 32k call.mp3`, then move the big file out of the folder) and run `python qa_scorecards.py my-calls --rubric my-rubric.json --names customer-names.txt`. Put one name per line in `customer-names.txt`, and list each name in both scripts (`रमेश` and `Ramesh`), because Prisma can write a name either way.
3. Before trusting the scores, have a QA analyst score 10 calls by hand and compare. Adjust descriptions where Evon and the analyst disagree.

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
| `Error: folder not found` | Check the folder name and that you are in this cookbook's folder (Step 3). |
| `Error: no recordings in` | The folder has no audio files. |
| `Error: rubric not found` | Check the path passed with `--rubric`. |
| `Error: no calls could be scored` | No call was transcribed. Check the messages above for the reason. |
| `Error: GNANI_API_KEY is not set` | Do Step 1 to get a key, then run the command again and paste it when asked. |
| `Error: the Gnani API returned 401` | The key is wrong or was deleted. Copy it again from app.gnani.ai into `.env`. |
| `Error: the Gnani API returned 403` | The message says which: the key is no longer active (copy a fresh one from app.gnani.ai into `.env`), or it has no access to this service (ask Gnani to turn it on). If neither helps, check your credits there. |
| `Error: the Gnani API returned 429` | Too many requests at once. The script already retries; wait a minute and run it again. |
| `Error: could not reach the Gnani API` | Check your internet connection, VPN or office proxy, then run it again. |

## For developers

### How it works

1. All calls are sent as one Prisma v3.0 Batch job (`with_diarization`, `is_multi_channel` for stereo, `format: codemix`).
2. Each turn is labelled Agent or Customer and masked with `pii.redact`. `pii.last_ask` finds the turn it answers, looking back past short ones like "एक मिनट", so "4719" after "OTP बताइए" becomes `[OTP]`.
3. `score_call` sends the masked transcript and the rubric to Evon (`evon-v3.5`, temperature 0, JSON output). Scores are clamped to 0 to 2 and weighted into a percentage. A critical criterion scored 0 flags the call.
4. Averages per criterion go back to Evon, which writes a digest under 90 words in the manager's language. Timbre (`timbre-v3.0`) speaks it. The LLM step runs on Gnani Evon v3.5 with the same key, so one key covers the whole pipeline.

### Options

Run `python qa_scorecards.py --help` for the same list.

| Option | Default | What it does |
|---|---|---|
| `calls` | required | a call recording, or a folder of them (each under 10 MB) |
| `--pass-mark` | `70` | percent needed to pass, with no critical miss |
| `--rubric` | `samples/rubric.json` | QA rubric JSON |
| `--names` | - | text file of customer names to mask before scoring |
| `--mono` | off | recordings are mono (both speakers on one channel) |
| `--manager-language` | `hi-IN` | language of the spoken digest |
| `--voice` | `Avinash` | digest voice |
| `--out` | `out` | output folder |
| `--dry-run` | off | simulate Prisma, Evon and Timbre |

### How Gnani Evon v3.5 is used here

- **Model and endpoint.** `evon-v3.5` through the OpenAI-compatible endpoint `https://api.vachana.ai/v1`, with the same `GNANI_API_KEY`. `gnani.LLM` in `gnani.py` wraps it.
- **No thinking pause.** Evon reasons before answering by default, and those tokens count towards `max_tokens`. These calls send `reasoning_effort: "none"` so answers start straight away, which matters for voice.
- **Structured output.** Scores come back as JSON with a score, timestamp, quoted evidence and comment per criterion; the code clamps scores to 0 to 2 and works out pass or fail itself.
- **Low temperature.** Extraction and scoring calls use 0 to 0.2, so the same input gives the same result.
- **Language check.** When the reply has to be in a particular language, `gnani.ensure_language` checks the script and asks Evon once to rewrite if it answered in the wrong one.
- **Where to change the prompt.** Search the script for `llm.chat`; each call's instructions are in its `system` message.

### Change it

- **Agent names.** Add an `agent` column by reading it from your call file names or CRM, then group the averages by agent.
- **Daily run.** Schedule it every morning on yesterday's calls and email `manager_digest.wav`.
- **Sentiment.** Add a criterion such as "customer ended the call satisfied" and let Evon score it from the customer's turns.
- **Calibration set.** Keep 20 hand-scored calls with their scores and rerun them whenever you change the rubric.

### Production notes

- **Evidence.** Every score comes with a quoted line in `scorecards.json`, so an agent can see why they lost a point.
- **Consistency.** Scoring runs at temperature 0. Re-scoring the same call should give the same result.
- **Data.** Only masked text goes to the LLM, but masking is by patterns and can miss an unusual format: a number given one digit per turn, English tens written in Hindi script ("फोर्टी सेवन"), an email spelled letter by letter, a card number read in many small pieces, an email split over two turns with only the name in the first, an email said with a plain "at" that looks like a website ("anita at company.co.in"), a code asked for in a language other than Hindi or English, or a name, address or date of birth you didn't list. IFSC codes, passport, voter ID, licence and vehicle numbers and passwords are masked when the caller names them, so one said without its name, or a password that is one plain word, can stay. After a question about an OTP or account, it can also mask a harmless number. Keep `scorecards.json` under the same access controls as the recordings.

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

**How is each call scored?**
Evon scores the agent 0, 1 or 2 on each rubric point and quotes the transcript line behind the score.

**Is personal data sent to the LLM?**
Not in the common formats: phone, account, card and other numbers, emails, and the names you list, are masked first. No pattern catches everything, so check a few masked transcripts yourself.

**What is a critical miss?**
A rubric point marked critical that scored 0. It flags the whole call.

**Which language is the digest in?**
Any of the 10 Timbre languages, set with `--manager-language`.

**Can I use my own rubric?**
Yes. Write it as JSON with an id, weight and description for each point.

---

Last tested: 2026-12-21. Dry run, and a live run against the Gnani API on the sample calls (Windows, Python 3.14).
