# 55 · Pronunciation and shadowing coach for Indian languages

Learners of Hindi, Tamil or Kannada hear a phrase spoken naturally, say it back, and see word by word what came through and what didn't, with tips and a slow clip to repeat after. Built on Gnani Timbre v3.0, Gnani Prisma v3.0 and Gnani Evon v3.5.

| | |
|---|---|
| Models | Gnani Timbre v3.0, Gnani Prisma v3.0 and Gnani Evon v3.5 (LLM) |
| You need | No coding. A microphone to practise for real. |
| Time | 10 minutes |

> **You'll need a Gnani API key.** Get it at [app.gnani.ai/voice](https://app.gnani.ai/voice?utm_source=github&utm_medium=cookbook&utm_campaign=gnani-cookbooks&utm_content=55-pronunciation-coach). New accounts get free credits, and Step 1 shows you how.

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
- [Step 6: Practise your own phrases](#step-6-practise-your-own-phrases)
- [Troubleshooting](#troubleshooting)
- [For developers](#for-developers)
- [Testing](#testing)
- [FAQ](#faq)

## What you get

People learning a new Indian language rarely get to hear a phrase, try it, and know exactly which word went wrong. This coach:

- **Speaks the phrase** with Timbre, in a natural voice (`--slow` for a slower version).
- **Listens to your attempt** with Prisma, without hints, so mistakes aren't hidden.
- **Compares word by word**: each word is marked said, missed, or heard as something else.
- **Gives tips** from Evon for the problem words: syllables, long or short vowels, stress, with a romanised spelling.
- **Makes a shadowing clip**: each problem word slowly, then the whole phrase slowly, to repeat after.

Because many learners can't read the script yet, every phrase and everything heard is also shown romanised. You get `report.html` with coloured words and all three clips. The phrases are in `data/phrases.json`: three each in Hindi, Tamil and Kannada.

What it measures is whether each word was understood by a speech recogniser: a good practice signal, not a phonetic score from a speech therapist.

## How it fits together

```mermaid
flowchart LR
    PH[phrases.json<br/>Hindi, Tamil, Kannada] --> TB[Gnani Timbre v3.0<br/>native reference]
    TB --> L[Learner listens<br/>and says it back]
    L --> P[Gnani Prisma v3.0<br/>no hints]
    P --> D[Word-by-word diff<br/>ok, missed, heard as]
    D --> E[Gnani Evon v3.5<br/>tips per word]
    D --> SH[Gnani Timbre v3.0<br/>slow shadowing clip]
    E --> R[report.html<br/>+ romanised text]
    SH --> R
```

## Before you start

- A computer with Windows 10 or later, or macOS 12 or later.
- Your own Gnani API key (see Step 1).
- A microphone, to practise with `--mic`.

## Step 1: Get your Gnani API key

Everything this cookbook makes comes from Gnani's models, so you need your own key. It takes about two minutes, and new accounts get free credits.

1. Open [app.gnani.ai/voice](https://app.gnani.ai/voice?utm_source=github&utm_medium=cookbook&utm_campaign=gnani-cookbooks&utm_content=55-pronunciation-coach) and sign up.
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

**3.2 Find this cookbook's folder.** Inside the unzipped folder, find the folder named `55-pronunciation-coach`.

**3.3 Open a terminal inside it.**

- **Windows:** open the `55-pronunciation-coach` folder in File Explorer. Click the address bar at the top, type `cmd` and press **Enter**. A Command Prompt opens, already inside the folder.
- **Mac:** open **Terminal** (press Cmd+Space, type Terminal, press Enter). Type `cd` followed by a space, but don't press Enter yet. Drag the `55-pronunciation-coach` folder from Finder into the Terminal window, then press **Enter**.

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

**4.4 Run the preview.** It goes through every step with the sample files but sends nothing to Gnani, so it needs no key. It uses a sample attempt that skips one word on purpose, so you can see how a missed word is shown.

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
Phrase: मुझे स्टेशन जाने का रास्ता बताइए  (Please tell me the way to the station)
        mujhe steshan jaane kaa raastaa bataaie
Heard: मुझे स्टेशन का रास्ता बताइए
       mujhe steshan kaa raastaa bataaie
  ok    मुझे  mujhe
  ok    स्टेशन  steshan
  MISSED जाने  jaane
  ok    का  kaa
  ok    रास्ता  raastaa
  ok    बताइए  bataaie
Score: 83% of words understood
  tip for जाने: (preview) Say it as 'jaa-ne', with a long 'aa'. It means 'to go'.
Report: out/dry-run/coach/hi-01/report.html
[dry run] 4 request(s), 75 characters, 4.3 s of audio, 1 LLM call(s)
This was a preview: nothing was sent to Gnani and the audio is silent or simulated.
Get your Gnani API key at https://app.gnani.ai/voice?utm_source=github&utm_medium=cookbook&utm_campaign=gnani-cookbooks&utm_content=55-pronunciation-coach , then run the same command without --dry-run.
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

It speaks phrase hi-01, compares it with the sample attempt (which skips "जाने"), and writes the report to `out/coach/hi-01/`. Open `report.html` to see the coloured words and play the clips.

Practise yourself: `python app.py --phrase ta-02 --mic` listens, then plays the slow clip for any word that didn't come through.

**5.2 Open the result.**

**Windows**

```bat
start out\coach\hi-01\report.html
```

**Mac**

```bash
open out/coach/hi-01/report.html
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

## Step 6: Practise your own phrases

On a Mac, type `python3` wherever this section says `python`.

See every phrase: `python app.py --list`.

Add your own to `data/phrases.json`:

```json
"ta-04": {"language": "ta-IN", "text": "...", "meaning": "...", "level": "beginner"}
```

Any of Timbre's 10 languages works. Keep phrases short (3 to 8 words) so the feedback is specific.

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
| `Error: unknown phrase '...'` | Run `python app.py --list` and use one of the IDs shown. |
| `Error: recording not found` | Check the file name and that you are in this cookbook's folder (Step 3). |
| `Error: GNANI_API_KEY is not set` | Do Step 1 to get a key, then run the command again and paste it when asked. |
| `Error: the Gnani API returned 401` | The key is wrong or was deleted. Copy it again from app.gnani.ai into `.env`. |
| `Error: the Gnani API returned 403` | The message says which: the key is no longer active (copy a fresh one from app.gnani.ai into `.env`), or it has no access to this service (ask Gnani to turn it on). If neither helps, check your credits there. |
| `Error: the Gnani API returned 429` | Too many requests at once. The script already retries; wait a minute and run it again. |
| `Error: could not reach the Gnani API` | Check your internet connection, VPN or office proxy, then run it again. |
| `Error: microphone input needs the sounddevice package` | Run `pip install sounddevice` with the virtual environment turned on (Step 4.2). |
| `The microphone hears nothing` | On a Mac, open System Settings > Privacy & Security > Microphone and turn on Terminal, then close and reopen Terminal. On Windows, open Settings > Privacy > Microphone and allow desktop apps. Use headphones so it doesn't hear its own voice. |

## For developers

### How it works

1. The phrase is spoken by Timbre (`timbre-v3.0`, speed 1.0 or 0.8) and saved as the reference.
2. Your attempt goes to Prisma (`POST /stt/v3`, `model: prisma-v3.0`, `format: verbatim`, the phrase's language) with no keyterms, so the recogniser isn't nudged towards the right answer.
3. `align` lines up the phrase and what was heard with Python's `difflib`, after normalising both. Close spellings count as said.
4. Evon (`evon-v3.5`) writes one tip per problem word, as JSON.
5. Timbre speaks each problem word with the `<slow>` tag at speed 0.8, then the whole phrase, to make the shadowing clip. `gnani.romanise` adds romanised lines to the report.

### Options

Run `python app.py --help` for the same list.

| Option | Default | What it does |
|---|---|---|
| `attempt` | `public/sample.wav` | your recorded attempt |
| `--phrase` | `hi-01` | phrase id from data/phrases.json |
| `--list` | off | list the practice phrases and stop |
| `--mic` | off | say the phrase into your microphone |
| `--voice` | `Lakshmi` | native-speaker voice |
| `--slow` | off | play the reference at the slower speed (0.8) |
| `--out` | `out` | output folder |
| `--dry-run` | off | simulate Timbre, Prisma and Evon |

### How Gnani Evon v3.5 is used here

- **Model and endpoint.** `evon-v3.5` through the OpenAI-compatible endpoint `https://api.vachana.ai/v1`, with the same `GNANI_API_KEY`. `gnani.LLM` in `gnani.py` wraps it.
- **No thinking pause.** Evon reasons before answering by default, and those tokens count towards `max_tokens`. These calls send `reasoning_effort: "none"` so answers start straight away, which matters for voice.
- **Structured output.** Evon only writes the coaching tips (JSON). The word-by-word comparison is plain code, so the score never depends on the model.
- **Low temperature.** Extraction and scoring calls use 0 to 0.2, so the same input gives the same result.
- **Language check.** When the reply has to be in a particular language, `gnani.ensure_language` checks the script and asks Evon once to rewrite if it answered in the wrong one.
- **Where to change the prompt.** Search the script for `llm.chat`; each call's instructions are in its `system` message.

### Change it

- **A lesson plan.** Loop through all phrases of a level and keep a running score.
- **Spaced repetition.** Save scores per phrase and pick the weakest next time.
- **Kids' reading.** Pair with cookbook 35's read-along pages.
- **Another voice.** Pass `--voice` (for example Avinash) for a male reference.

### Production notes

- **Fair scoring.** No keyterms are sent, so a mispronounced word is more likely to show up as a miss.
- **Noise.** Practise somewhere quiet; background noise can make a correct word look missed.
- **Learners' audio.** Attempts are saved locally in `out/`; delete them when no longer needed.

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

**Which languages are included?**
Three phrases each in Hindi, Tamil and Kannada. Add more for any Timbre language.

**Can I read it if I don't know the script?**
Yes. Every phrase and every transcript is also shown romanised.

**Is this a phonetic score?**
No. It shows which words a speech recogniser understood, which is a useful practice signal.

**What is the shadowing clip?**
Each problem word spoken slowly, then the whole phrase slowly, for you to repeat.

**Can I slow the reference down?**
Yes, with `--slow`.

---

Last tested: 2026-12-21. Dry run, and a live run against the Gnani API on the sample recordings (Windows, Python 3.14).
