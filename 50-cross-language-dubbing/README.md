# 50 · Cross-language dubbing for Indian languages

Dub a video or recording from one Indian language into another, with every translated line fitted to the time of the original. Built on Gnani Prisma v3.0 Batch, Gnani Evon v3.5 and Gnani Timbre v3.0, with optional voice cloning.

| | |
|---|---|
| Models | Gnani Prisma v3.0 Batch, Gnani Evon v3.5 (LLM), Gnani Timbre v3.0 (text-to-speech), optional voice cloning |
| You need | No coding. You copy and paste commands. |
| Time | 15 minutes |

> **You'll need a Gnani API key.** Get it at [app.gnani.ai/voice](https://app.gnani.ai/voice?utm_source=github&utm_medium=cookbook&utm_campaign=gnani-cookbooks&utm_content=50-cross-language-dubbing). New accounts get free credits, and Step 1 shows you how.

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
- [Step 6: Dub your own video](#step-6-dub-your-own-video)
- [Troubleshooting](#troubleshooting)
- [For developers](#for-developers)
- [Testing](#testing)
- [FAQ](#faq)

## What you get

Videos in one language miss audiences in others because dubbing is expensive. This cookbook dubs a video or recording end to end:

- **Timed segments.** Prisma Batch transcribes the original into segments with start and end times and speakers.
- **Translation that fits.** Each segment gets a character limit from its length. Evon translates all lines in one pass (so it sees the context) and lines that come out too long are sent back once to be shortened.
- **Speech that fits.** Timbre speaks each line, at a faster speed if needed, with a small time stretch as a last step. Each speaker gets their own voice. With `--clone-voice` and consent, lines are spoken in the original speaker's cloned voice.
- **The original underneath.** The original audio stays at low volume, so music and sound effects aren't lost.

You get the dubbed audio, subtitles in the new language and, for videos (with ffmpeg), a dubbed MP4.

> **Privacy.** Cloning someone's voice needs their written consent; voiceprints are biometric data under India's DPDP Act. The script refuses to clone without `--i-have-consent`.

## How it fits together

```mermaid
flowchart LR
    V[Video or audio<br/>Hindi] --> P[Gnani Prisma v3.0 Batch<br/>timed segments]
    P -- segments +<br/>character limits --> E[Gnani Evon v3.5<br/>translate to fit]
    E -- too long? --> E
    E -- lines --> T[Gnani Timbre v3.0<br/>or cloned voice]
    T -- placed at original time --> M[Mix over original<br/>at 12% volume]
    M --> O[Dubbed .wav, .srt<br/>and .mp4]
```

## Before you start

- A computer with Windows 10 or later, or macOS 12 or later.
- Your own Gnani API key (see Step 1).
- ffmpeg, a free audio and video tool. Needed for video files and for the small time stretch on long lines. Audio-only WAV files work without it.

## Step 1: Get your Gnani API key

Everything this cookbook makes comes from Gnani's models, so you need your own key. It takes about two minutes, and new accounts get free credits.

1. Open [app.gnani.ai/voice](https://app.gnani.ai/voice?utm_source=github&utm_medium=cookbook&utm_campaign=gnani-cookbooks&utm_content=50-cross-language-dubbing) and sign up.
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

**3.2 Find this cookbook's folder.** Inside the unzipped folder, find the folder named `50-cross-language-dubbing`.

**3.3 Open a terminal inside it.**

- **Windows:** open the `50-cross-language-dubbing` folder in File Explorer. Click the address bar at the top, type `cmd` and press **Enter**. A Command Prompt opens, already inside the folder.
- **Mac:** open **Terminal** (press Cmd+Space, type Terminal, press Enter). Type `cd` followed by a space, but don't press Enter yet. Drag the `50-cross-language-dubbing` folder from Finder into the Terminal window, then press **Enter**.

**3.4 Check you're in the right place.**

**Windows**

```bat
dir
```

**Mac**

```bash
ls
```

You should see `README.md` and `dub.py` in the list. If not, go back to 3.3.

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

**4.4 Run the preview.** It goes through every step with the sample files but sends nothing to Gnani, so it needs no key. It simulates Prisma, Evon and Timbre, so the dubbed audio is silent, but the segment timing and subtitles are made for real.

**Windows**

```bat
python dub.py samples/explainer.wav --to en-IN --dry-run
```

**Mac**

```bash
python3 dub.py samples/explainer.wav --to en-IN --dry-run
```

You should see something like this (numbers can differ slightly):

```text
  transcribing: COMPLETED
  5 segments from hi-IN to en-IN
  [  0.0s] (preview line 0) आज हम प्रकाश संश्लेषण
  [  7.5s] (preview line 1) इसके लिए उन्हें सूरज
  [ 15.4s] (preview line 2) पत्तियों में क्लोरोफिल नाम
  [ 23.7s] (preview line 3) जड़ें मिट्टी से पानी
  [ 30.5s] (preview line 4) पत्तियों की सतह पर
Done: 5 of 5 lines fit their original time. Files in out/dry-run/dubbing: explainer_en-IN.wav, explainer_en-IN.srt
[dry run] 7 request(s), 190 characters, 41.2 s of audio, 1 LLM call(s)
This was a preview: nothing was sent to Gnani and the audio is silent or simulated.
Get your Gnani API key at https://app.gnani.ai/voice?utm_source=github&utm_medium=cookbook&utm_campaign=gnani-cookbooks&utm_content=50-cross-language-dubbing , then run the same command without --dry-run.
```

## Step 5: Run it with your key

**5.1 Run it for real.**

**Windows**

```bat
python dub.py samples/explainer.wav --to en-IN
```

**Mac**

```bash
python3 dub.py samples/explainer.wav --to en-IN
```

The first time, it asks for your key. Paste the key from Step 1 and press **Enter**. Nothing shows while you paste, which is normal; on Windows, right-click to paste. It checks the key with Gnani and saves it in a file called `.env` in this folder, so you only do this once. Never share `.env` or upload it to GitHub.

It dubs the Hindi sample into English and writes `explainer_en-IN.wav` and `explainer_en-IN.srt` to `out/dubbing/`. It prints how many lines fit their original time. Try `--to ta-IN` for Tamil.

**5.2 Open the result.**

**Windows**

```bat
start out\dubbing\explainer_en-IN.wav
```

**Mac**

```bash
open out/dubbing/explainer_en-IN.wav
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

## Step 6: Dub your own video

On a Mac, type `python3` wherever this section says `python`.

Run `python dub.py my-video.mp4 --to te-IN`. Videos need ffmpeg (see Troubleshooting); you get `my-video_te-IN.mp4`. The limit is about 40 minutes with ffmpeg.

- **Keep terms as they are.** `--glossary "Gnani=Gnani, EMI=EMI, UPI=UPI"`.
- **Two speakers.** Voices are given out in order from `--voices`; for a male and a female speaker try `--voices Devansh,Lakshmi`.
- **The speaker's own voice.** Record or cut a clean 10 to 30 second clip of them speaking, get their written consent, then add `--clone-voice clip.wav --i-have-consent`.
- **Less of the original underneath.** `--original-volume 0` removes it; 0.12 is the default.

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
| `Error: file not found` | Check the file name and that you are in this cookbook's folder (Step 3). |
| `Error: cloning a voice needs the speaker's consent` | Get the speaker's written consent, then add `--i-have-consent`. |
| `Error: unknown voice in --voices` | Use voice names from the list shown, separated by commas. |
| `CHECK line 5: Evon left ... in another script` | Evon left a word in another language's letters, even after two more tries, so the voice may say it wrongly. Listen to that line, or run the command again. |
| `Error: transcription failed (...)` | Open app.gnani.ai to see the job's error; usually the file is silent or corrupt. |
| `Error: GNANI_API_KEY is not set` | Do Step 1 to get a key, then run the command again and paste it when asked. |
| `Error: the Gnani API returned 401` | The key is wrong or was deleted. Copy it again from app.gnani.ai into `.env`. |
| `Error: the Gnani API returned 403` | The message says which: the key is no longer active (copy a fresh one from app.gnani.ai into `.env`), or it has no access to this service (ask Gnani to turn it on). If neither helps, check your credits there. |
| `Error: the Gnani API returned 429` | Too many requests at once. The script already retries; wait a minute and run it again. |
| `Error: could not reach the Gnani API` | Check your internet connection, VPN or office proxy, then run it again. |
| `Error: this recording is over about 5 minutes, too big to send to Prisma as a WAV` | ffmpeg isn't installed, so the program can't make the file smaller. Install it as in the next row, or cut the recording into parts under 5 minutes. |
| `Error: this recording is over about 40 minutes` | Cut it into parts and dub each one. |
| `Error: ... ffmpeg is not installed` | Install ffmpeg. Windows: run `winget install ffmpeg` in Command Prompt. Mac: install Homebrew from brew.sh, then run `brew install ffmpeg`. Close the terminal, open a new one, and redo the activate step (Step 4.2). |

## For developers

### How it works

1. For a video, the audio track is pulled out with ffmpeg and saved as a 16 kHz WAV. Prisma takes files up to 10 MB, so audio over about 5 minutes is then made into a 32 kbps MP3 (about 40 minutes fit). An audio file under 9.5 MB is sent as it is. It goes to Prisma v3.0 Batch with `with_diarization`.
2. Each segment's character limit is its length times about 13 to 15 characters a second, plus 10%.
3. `translate` sends all segments to Evon (`evon-v3.5`) in one JSON request with their limits. Any line more than 15% over, or with a word left in another Indian script, is sent back once. If a word is still in another script, that line is sent back one last time with the word named; if that fails too, a `CHECK line` message tells you.
4. Each line is spoken by Timbre (`timbre-v3.0`) in its speaker's voice. If it's longer than the slot, it is spoken again at speed 1.2, then stretched up to 1.25 times with ffmpeg if still long. With `--clone-voice`, the embedding comes from `POST /api/v1/tts/voice-clone/embeddings` and lines are spoken with it.
5. Lines are placed at their original start time (or just after the previous line if it ran long) over the original audio at 12% volume. The LLM step runs on Gnani Evon v3.5 with the same key, so one key covers the whole pipeline.

### Options

Run `python dub.py --help` for the same list.

| Option | Default | What it does |
|---|---|---|
| `media` | required | video (MP4, needs ffmpeg) or audio file in the original language |
| `--to` | - | language to dub into, e.g. en-IN, ta-IN |
| `--from` | `indic-auto` | original language (default: detect) |
| `--voices` | `Devansh,Lakshmi,Prakash,Chetana` | Timbre voices for speaker 1, 2, ... (comma-separated) |
| `--clone-voice` | - | 5 to 30 s clean clip of the original speaker, to dub in their own voice |
| `--i-have-consent` | off | confirm the speaker agreed to having their voice cloned |
| `--glossary` | - | terms to keep or translate a set way, e.g. "Gnani=Gnani, EMI=EMI" |
| `--original-volume` | `0.12` | how loud the original stays underneath, 0 to 1 |
| `--out` | `out` | output folder |
| `--dry-run` | off | simulate Prisma, Evon and Timbre |

### How Gnani Evon v3.5 is used here

- **Model and endpoint.** `evon-v3.5` through the OpenAI-compatible endpoint `https://api.vachana.ai/v1`, with the same `GNANI_API_KEY`. `gnani.LLM` in `gnani.py` wraps it.
- **No thinking pause.** Evon reasons before answering by default, and those tokens count towards `max_tokens`. These calls send `reasoning_effort: "none"` so answers start straight away, which matters for voice.
- **Structured output.** All lines are translated in one JSON request with a character limit each, so the model sees the whole conversation; over-long lines go back once to be shortened.
- **Low temperature.** Extraction and scoring calls use 0 to 0.2, so the same input gives the same result.
- **Language check.** When the reply has to be in a particular language, `gnani.ensure_language` checks the script and asks Evon once to rewrite if it answered in the wrong one.
- **Where to change the prompt.** Search the script for `llm.chat`; each call's instructions are in its `system` message.

### Change it

- **Cleaner background.** Run a music and vocals separation tool first and use only the music stem as the bed, so the original voice isn't heard underneath.
- **Lip-sync friendliness.** Lower the 1.1 factor in `budget()` so lines come out shorter than the original.
- **Many languages at once.** Loop over `--to` values and reuse the transcription and timing.
- **Review step.** Write the translated lines to a CSV, let a reviewer edit it, then render from the CSV.

### Production notes

- **Consent.** Cloning needs `--i-have-consent`; keep the written consent with the project.
- **Review.** Have a native speaker check translations for brand terms and tone before publishing.
- **Long videos.** The upload limit stops recordings over about 40 minutes. Before that, all lines are translated in one request, which has not been tested on long videos, so for videos over about 20 minutes split them into parts.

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

**Will the dubbed lines match the original timing?**
Each line is translated to a length limit and sped up if needed; the run prints how many fit.

**Can it use the original speaker's voice?**
Yes, with `--clone-voice` and the speaker's written consent.

**Which languages can I dub between?**
From any language Prisma hears to any of Timbre's 10 languages.

**Do I get subtitles?**
Yes, an `.srt` in the new language, timed to the dubbed lines.

**Do I need ffmpeg?**
Only for video files and for stretching long lines. Audio-only WAV works without it.

---

Last tested: 2026-12-21. Dry run, and a live run against the Gnani API on the sample recordings (Windows, Python 3.14).
