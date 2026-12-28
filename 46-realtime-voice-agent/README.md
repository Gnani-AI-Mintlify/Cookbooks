# 46 · Realtime voice agent with interruption handling

Build a voice agent that starts answering in Hindi or English while it is still writing the reply, and stops talking the moment the caller does. Gnani Prisma v3.0 listens, Gnani Evon v3.5 writes the reply as a stream, and Gnani Timbre v3.0 speaks it over WebSockets.

| | |
|---|---|
| Models | Gnani Prisma v3.0 realtime, Gnani Evon v3.5 (LLM), Gnani Timbre v3.0 realtime |
| You need | No coding to run it. Headphones and a microphone to talk to it. |
| Time | 15 minutes |

> **You'll need a Gnani API key.** Get it at [app.gnani.ai/voice](https://app.gnani.ai/voice?utm_source=github&utm_medium=cookbook&utm_campaign=gnani-cookbooks&utm_content=46-realtime-voice-agent). New accounts get free credits, and Step 1 shows you how.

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
- [Step 6: Make it your own agent](#step-6-make-it-your-own-agent)
- [Troubleshooting](#troubleshooting)
- [For developers](#for-developers)
- [Testing](#testing)
- [FAQ](#faq)

## What you get

Voice bots feel robotic when they talk over callers or pause too long before answering. This agent handles both:

- **Fast replies.** Evon streams its answer and Timbre starts speaking the first sentence while the rest is still being written.
- **Barge-in.** When Prisma hears the caller start speaking, the agent's audio stops at once and the unfinished reply is dropped. The interrupted reply is marked `[interrupted]` in the conversation history, so the agent knows it was cut off, and `True` in the `interrupted` column of `latency.csv`. That includes a reply that was fully written but still being spoken.
- **A latency budget for every turn.** For each turn it records the time from the end of the caller's speech to the first LLM token, the first complete sentence and the first audio, and saves them in `latency.csv`.
- **AI disclosure.** The agent introduces itself as an AI in its first sentence.

Try it with a simulated caller (a recording that interrupts the agent on purpose), or talk to it yourself. The simulated call is saved as `conversation.wav` with the caller on the left and the agent on the right, so you can hear the barge-ins.

**Barge-in playground** (`playground.py`). A single page and a small server that show interruption handling on its own, so you can see and measure it: the page plays a long answer, you talk over it (or press **Simulate an interruption**), and it shows how long voice detection took, how quickly audio stopped, and how many seconds of queued answer were dropped.

> **Privacy.** Live calls are personal data under India's DPDP Act. Voice agents should tell callers they are AI: keep that line in the greeting and the prompt, and check TRAI and sector rules with your compliance team.

## How it fits together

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

What happens, step by step:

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

## Before you start

- A computer with Windows 10 or later, or macOS 12 or later.
- Your own Gnani API key (see Step 1).
- Headphones and a microphone, to talk to it with `--mic`.

## Step 1: Get your Gnani API key

Everything this cookbook makes comes from Gnani's models, so you need your own key. It takes about two minutes, and new accounts get free credits.

1. Open [app.gnani.ai/voice](https://app.gnani.ai/voice?utm_source=github&utm_medium=cookbook&utm_campaign=gnani-cookbooks&utm_content=46-realtime-voice-agent) and sign up.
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

**3.2 Find this cookbook's folder.** Inside the unzipped folder, find the folder named `46-realtime-voice-agent`.

**3.3 Open a terminal inside it.**

- **Windows:** open the `46-realtime-voice-agent` folder in File Explorer. Click the address bar at the top, type `cmd` and press **Enter**. A Command Prompt opens, already inside the folder.
- **Mac:** open **Terminal** (press Cmd+Space, type Terminal, press Enter). Type `cd` followed by a space, but don't press Enter yet. Drag the `46-realtime-voice-agent` folder from Finder into the Terminal window, then press **Enter**.

**3.4 Check you're in the right place.**

**Windows**

```bat
dir
```

**Mac**

```bash
ls
```

You should see `README.md` and `voice_agent.py` in the list. If not, go back to 3.3.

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

**4.4 Run the preview.** It goes through every step with the sample files but sends nothing to Gnani, so it needs no key. It plays the sample caller in real time (about 35 seconds) and simulates Prisma, Evon and Timbre, so you can watch the turn-taking and barge-ins.

**Windows**

```bat
python voice_agent.py --caller samples/caller.wav --dry-run
```

**Mac**

```bash
python3 voice_agent.py --caller samples/caller.wav --dry-run
```

You should see something like this (numbers can differ slightly):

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
Call ended: 5 agent turn(s), 3 barge-in(s). Files in out/dry-run/voice-agent
[dry run] 9 request(s), 320 characters, 36.0 s of audio, 4 LLM call(s)
This was a preview: nothing was sent to Gnani and the audio is silent or simulated.
Get your Gnani API key at https://app.gnani.ai/voice?utm_source=github&utm_medium=cookbook&utm_campaign=gnani-cookbooks&utm_content=46-realtime-voice-agent , then run the same command without --dry-run.
```

`out/dry-run/voice-agent/latency.csv` has one row per agent turn. The `interrupted` column says `True` for each reply the caller spoke over (the times differ a little on every run):

| turn | caller | heard_at_s | llm_first_token_s | first_sentence_s | first_audio_s | interrupted |
|---|---|---|---|---|---|---|
| 1 | (greeting) | 0.0 | | | | True |
| 2 | नमस्ते, मुझे अपने ऑर्डर के बारे में जानना है। | 1.52 | 0.004 | 0.005 | 0.006 | |
| 3 | मेरा ऑर्डर नंबर 4421 है। | 3.74 | 0.019 | 0.02 | 0.02 | True |
| 4 | रुकिए, मुझे बस यह जानना है कि वह कब तक पहुँचेगा? | 12.46 | 0.001 | 0.002 | 0.002 | |
| 5 | ठीक है, धन्यवाद। | 16.49 | 0.002 | 0.003 | 0.003 | True |

## Step 5: Run it with your key

**5.1 Run it for real.**

**Windows**

```bat
python voice_agent.py --caller samples/caller.wav
```

**Mac**

```bash
python3 voice_agent.py --caller samples/caller.wav
```

The first time, it asks for your key. Paste the key from Step 1 and press **Enter**. Nothing shows while you paste, which is normal; on Windows, right-click to paste. It checks the key with Gnani and saves it in a file called `.env` in this folder, so you only do this once. Never share `.env` or upload it to GitHub.

The simulated caller talks to the real agent. Each turn prints what was heard, what the agent said and the time to first audio. Listen to `out/voice-agent/conversation.wav` to hear the call, with the caller on the left and the agent on the right.

Then talk to it yourself. **Use headphones**, or the agent will hear itself and stop:

**Windows**

```bat
python voice_agent.py --mic
```

**Mac**

```bash
python3 voice_agent.py --mic
```

**5.2 Open the result.**

**Windows**

```bat
start out\voice-agent\conversation.wav
```

**Mac**

```bash
open out/voice-agent/conversation.wav
```

The next call replaces `conversation.wav` and `latency.csv`. To keep them, copy them somewhere else or use another `--out` folder.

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

## Step 6: Make it your own agent

On a Mac, type `python3` wherever this section says `python`.

1. **What it knows and how it talks.** Edit `samples/agent_prompt.txt`. Keep it short, keep the line saying it is an AI, and put the facts it may use at the bottom. Or pass your own file with `--prompt my_prompt.txt`.
2. **Its first line.** Use `--greeting "..."`. Keep the AI disclosure.
3. **Language and voice.** `--language ta-IN --voice Lakshmi` for a Tamil agent. The prompt already tells it to answer in the caller's language.

Tips for a natural agent: ask the prompt for one or two short sentences per reply, and no lists or symbols, since everything is spoken.

**Try the barge-in playground.** Run `python playground.py`. It opens a page at http://localhost:8780. Press **Play a long answer**, then talk over it with headphones on, or press **Simulate an interruption** to use the sample caller. To check it without a browser, run `python playground.py --self-test`.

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
| `Error: agent prompt file not found or empty` | Check the file passed with `--prompt`. |
| `Error: use --caller samples/caller.wav to simulate a call, or --mic to talk to it` | Add `--caller samples/caller.wav` to simulate a call, or `--mic` to talk to it. |
| `Error: GNANI_API_KEY is not set` | Do Step 1 to get a key, then run the command again and paste it when asked. |
| `Error: the Gnani API returned 401` | The key is wrong or was deleted. Copy it again from app.gnani.ai into `.env`. |
| `Error: the Gnani API returned 403` | The message says which: the key is no longer active (copy a fresh one from app.gnani.ai into `.env`), or it has no access to this service (ask Gnani to turn it on). If neither helps, check your credits there. |
| `Error: the Gnani API returned 429` | Too many requests at once. The script already retries; wait a minute and run it again. |
| `Error: could not reach the Gnani API` | Check your internet connection, VPN or office proxy, then run it again. |
| `Error: microphone input needs the sounddevice package` | Run `pip install sounddevice` with the virtual environment turned on (Step 4.2). |
| `The microphone hears nothing` | On a Mac, open System Settings > Privacy & Security > Microphone and turn on Terminal, then close and reopen Terminal. On Windows, open Settings > Privacy > Microphone and allow desktop apps. Use headphones so it doesn't hear its own voice. |

## For developers

### How it works

1. Two WebSockets stay open for the whole call: Prisma realtime (`wss://api.vachana.ai/stt/v3/stream`, `model: prisma-v3.0`, web-mic VAD settings) and Timbre realtime (`wss://api.vachana.ai/api/v1/tts`, `model: timbre-v3.0`, raw 24 kHz PCM).
2. On a `transcript` event, `Agent.speak_turn` starts. It streams Evon (`POST /v1/chat/completions`, `model: evon-v3.5`, `stream: true`, `reasoning_effort: none` so the model answers without thinking first) in a background thread.
3. Text is cut into speakable pieces of at least 12 characters ending in `.`, `!`, `?` or `।`. Each piece is sent to Timbre as soon as it is complete, and its audio is played as it arrives.
4. On a `speech_start` event while the agent is speaking, `Player.stop` clears the audio buffer and the turn's task is cancelled. That stops the Evon stream and the Timbre request. `Agent.interrupt` also marks the reply as interrupted. The history holds each sentence from its first sound, so the last one may be there in full when only part of it was heard.
5. Each turn's timings are written to `latency.csv`. The LLM step runs on Gnani Evon v3.5 with the same key, so one key covers the whole pipeline.
6. `playground.py` serves `web/playground.html` and opens a WebSocket on the next port. The page sends microphone audio up in 1,024-byte frames and receives Timbre audio as raw PCM, which it schedules back to back. On barge-in the server cancels the reply and the page stops every scheduled chunk at once.

### Options

Run `python voice_agent.py --help` for the same list.

| Option | Default | What it does |
|---|---|---|
| `--caller` | - | WAV of a caller to simulate a call (16 kHz mono works best) |
| `--mic` | off | talk to the agent through your microphone and speakers |
| `--prompt` | `samples/agent_prompt.txt` | system prompt file for the agent |
| `--language` | `hi-IN` | agent's speaking language |
| `--voice` | `Shivani` | agent's Timbre voice |
| `--greeting` | `नमस्ते, मैं मीरा हूँ, सुरक्षा स्टोर की AI असिस्टेंट। मैं आपकी क्या मदद कर सकती हूँ?` | first thing the agent says (keep the AI disclosure) |
| `--out` | `out` | output folder |
| `--dry-run` | off | simulate Prisma, the LLM and Timbre |

### How Gnani Evon v3.5 is used here

- **Model and endpoint.** `evon-v3.5` through the OpenAI-compatible endpoint `https://api.vachana.ai/v1`, with the same `GNANI_API_KEY`. `gnani.LLM` in `gnani.py` wraps it.
- **No thinking pause.** Evon reasons before answering by default, and those tokens count towards `max_tokens`. These calls send `reasoning_effort: "none"` so answers start straight away, which matters for voice.
- **Structured output.** This one streams plain text instead of JSON, so the first sentence can be spoken while the rest is being written.
- **Low temperature.** Extraction and scoring calls use 0 to 0.2, so the same input gives the same result.
- **Language check.** When the reply has to be in a particular language, `gnani.ensure_language` checks the script and asks Evon once to rewrite if it answered in the wrong one.
- **Where to change the prompt.** Search the script for `llm.chat`; each call's instructions are in its `system` message.

### Change it

- **Phone calls.** Swap the microphone and speaker for your telephony stream: 8 kHz in (`sample_rate=8000`, `vad="telephony"`) and Timbre audio requested as `mulaw` at 8000 Hz. For a framework, see the Gnani plugins for Pipecat and LiveKit at docs.gnani.ai.
- **Tools.** Give Evon tool definitions (order lookup, booking) and run them between the transcript and the reply; see Tool calling at docs.gnani.ai.
- **Fewer accidental barge-ins.** Ignore `speech_start` for the first 300 ms of agent speech, or require a transcript of two or more words before stopping.
- **Shorter first response.** Lower the 12-character minimum in `SENTENCE_END` so very short openers ("ज़रूर।") are spoken straight away.

### Production notes

- **Echo.** Without echo cancellation the agent hears itself through speakers. Use headphones locally, and the telephony platform's echo cancellation on calls.
- **Limits.** A realtime STT session lasts up to 15 minutes, and plans allow a set number of WebSocket sessions at once (20 on the standard plans).
- **Latency budget.** Watch `latency.csv`: most of the time to first audio is usually the LLM's first sentence. Keep prompts short and replies to one or two sentences.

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

**How does barge-in work?**
When Prisma detects the caller speaking while the agent talks, playback stops and the agent's unfinished reply is cancelled.

**How fast does it answer?**
It logs the time to first audio for every turn in `latency.csv`; the run prints the median. Both also happen when you end a `--mic` call with **Ctrl+C**.

**Which languages can it speak?**
All 10 Timbre languages. Prisma hears Indian languages and code-mixed speech.

**Does it say it is an AI?**
Yes. The greeting and the system prompt both say so; keep them that way.

**Can I use it on phone calls?**
Yes, by feeding 8 kHz call audio in and asking Timbre for mulaw audio out.

---

Last tested: 2026-12-21. Dry run, and a live run against the Gnani API of `voice_agent.py` and `playground.py --self-test` (Windows, Python 3.14). The playground page was checked in a browser with the simulated interruption; talking over it with a real microphone is still to be tried.
