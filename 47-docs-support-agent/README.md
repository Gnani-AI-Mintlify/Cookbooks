# 47 · Audio support agent grounded in your documentation

A voice support agent that answers spoken questions from your own help articles, says briefly where the answer came from, and admits when the docs don't cover it. Built on Gnani Prisma v3.0, Gnani Evon v3.5 and Gnani Timbre v3.0.

| | |
|---|---|
| Models | Gnani Prisma v3.0 (speech-to-text), Gnani Evon v3.5 (LLM), Gnani Timbre v3.0 (text-to-speech) |
| You need | No coding. You copy and paste commands. |
| Time | 10 minutes |

> **You'll need a Gnani API key.** Get it at [app.gnani.ai/voice](https://app.gnani.ai/voice?utm_source=github&utm_medium=cookbook&utm_campaign=gnani-cookbooks&utm_content=47-docs-support-agent). New accounts get free credits, and Step 1 shows you how.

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
- [Step 6: Use your own documentation](#step-6-use-your-own-documentation)
- [Troubleshooting](#troubleshooting)
- [For developers](#for-developers)
- [Testing](#testing)
- [FAQ](#faq)

## What you get

Support lines answer the same questions all day, and bots that make up answers lose customers' trust. This agent only answers from your documentation:

- A caller asks a question out loud, in Hindi, English or another Indian language.
- Evon turns it into a short English search query, and your Markdown help articles are searched. No vector database or extra service is needed.
- If nothing relevant is found, it says it doesn't know and offers a person. It does not guess.
- Otherwise Evon answers from the matching sections only, in the caller's language, in one or two spoken sentences, and the answer ends with the article's title.
- Timbre speaks the answer.

The sample docs are for **YatraPay**, a made-up wallet app. Two sample questions are covered by the docs and one (about loans) is not, so you can see both behaviours.

**WhatsApp voice notes** (`whatsapp.py`). The same agent answers voice notes sent on WhatsApp: it reads the WhatsApp Cloud API webhook, fetches the voice note, works out its language, and replies with a text message and a voice note in that language. The question and reply are saved with romanised copies for staff who don't read the script. A Tamil sample voice note is included; with WhatsApp keys in `.env` it can send replies (`--send`) or run as your live webhook (`--serve`).

## How it fits together

```mermaid
flowchart LR
    Q[Spoken question<br/>Hindi or English] --> P[Gnani Prisma v3.0]
    P -- text --> R[Gnani Evon v3.5<br/>English search query]
    R --> S[Search your docs<br/>BM25]
    D[(Markdown help<br/>articles)] --> S
    S -- no good match --> N[I don't know,<br/>offer a person]
    S -- top sections --> A[Gnani Evon v3.5<br/>answer only from these]
    A --> T[Gnani Timbre v3.0]
    N --> T
    T --> O[Spoken answer<br/>+ source]
```

## Before you start

- A computer with Windows 10 or later, or macOS 12 or later.
- Your own Gnani API key (see Step 1).
- A microphone, to ask questions with `--mic`.

## Step 1: Get your Gnani API key

Everything this cookbook makes comes from Gnani's models, so you need your own key. It takes about two minutes, and new accounts get free credits.

1. Open [app.gnani.ai/voice](https://app.gnani.ai/voice?utm_source=github&utm_medium=cookbook&utm_campaign=gnani-cookbooks&utm_content=47-docs-support-agent) and sign up.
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

**3.2 Find this cookbook's folder.** Inside the unzipped folder, find the folder named `47-docs-support-agent`.

**3.3 Open a terminal inside it.**

- **Windows:** open the `47-docs-support-agent` folder in File Explorer. Click the address bar at the top, type `cmd` and press **Enter**. A Command Prompt opens, already inside the folder.
- **Mac:** open **Terminal** (press Cmd+Space, type Terminal, press Enter). Type `cd` followed by a space, but don't press Enter yet. Drag the `47-docs-support-agent` folder from Finder into the Terminal window, then press **Enter**.

**3.4 Check you're in the right place.**

**Windows**

```bat
dir
```

**Mac**

```bash
ls
```

You should see `README.md` and `support_agent.py` in the list. If not, go back to 3.3.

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

**4.4 Run the preview.** It goes through every step with the sample files but sends nothing to Gnani, so it needs no key. It simulates Prisma, Evon and Timbre. The search over the sample docs is real, so you see which article each question finds.

**Windows**

```bat
python support_agent.py samples/questions --dry-run
```

**Mac**

```bash
python3 support_agent.py samples/questions --dry-run
```

You should see something like this (numbers can differ slightly):

```text
  Q: मेरा रिफंड कब तक आएगा? मैंने UPI से पेमेंट किया था।
     search: refund UPI
  A: (preview) Refunds for failed payments go back to the source automatically. Money paid from the YatraPay wallet returns to the wallet within 24 hours. Money paid by UPI or (Refunds)
     source: refunds.md > When will I get my refund?
  Q: UPI से एक दिन में कितने पैसे भेज सकते हैं?
     search: UPI day limit send money
  A: (preview) You can send up to Rs 1,00,000 a day by UPI, across up to 20 transactions. For a new UPI ID, the limit is Rs 5,000 for the first 24 hours. (UPI limits)
     source: upi-limits.md > How much can I send by UPI in a day?
  Q: क्या आप लोन भी देते हैं?
     search: loan
  A: माफ़ कीजिए, इसकी जानकारी मेरे पास नहीं है। क्या मैं आपको किसी सहायक से जोड़ दूँ?
     source: none (said it does not know)
Answered 2 of 3 from the docs. Audio in out/dry-run/support
[dry run] 6 request(s), 421 characters, 16.6 s of audio, 5 LLM call(s)
This was a preview: nothing was sent to Gnani and the audio is silent or simulated.
Get your Gnani API key at https://app.gnani.ai/voice?utm_source=github&utm_medium=cookbook&utm_campaign=gnani-cookbooks&utm_content=47-docs-support-agent , then run the same command without --dry-run.
```

## Step 5: Run it with your key

**5.1 Run it for real.**

**Windows**

```bat
python support_agent.py samples/questions
```

**Mac**

```bash
python3 support_agent.py samples/questions
```

The first time, it asks for your key. Paste the key from Step 1 and press **Enter**. Nothing shows while you paste, which is normal; on Windows, right-click to paste. It checks the key with Gnani and saves it in a file called `.env` in this folder, so you only do this once. Never share `.env` or upload it to GitHub.

It answers the 3 sample questions and saves each spoken answer in `out/support/`. The loan question gets "I don't have information on that" because the docs don't cover loans.

Ask your own question by typing it: `python support_agent.py --ask "मेरा कार्ड खो गया है, क्या करूँ?"`, or say it with `--mic`.

**5.2 Open the result.**

**Windows**

```bat
start out\support
```

**Mac**

```bash
open out/support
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

## Step 6: Use your own documentation

On a Mac, type `python3` wherever this section says `python`.

1. Put your help articles in a folder as Markdown (`.md`) files. Use `#` for the article title and `##` for each question or topic; each `##` section is searched on its own, so keep one answer per section.
2. Run `python support_agent.py --docs my-docs --mic` and ask a question.
3. If it says "I don't know" for questions the docs do cover, lower `--min-score` (for example to 1.0). If it answers from the wrong article, raise it.

Exported help centres (Zendesk, Freshdesk, Notion) usually export to Markdown or HTML; convert HTML to Markdown first.

**Answer WhatsApp voice notes.** Run `python whatsapp.py` to answer the sample Tamil voice note. To go live, add `WHATSAPP_TOKEN`, `WHATSAPP_PHONE_NUMBER_ID`, `WHATSAPP_VERIFY_TOKEN` (any long random text you choose) and `WHATSAPP_APP_SECRET` (Meta's developer console, **App settings > Basic**) to `.env`, run `python whatsapp.py --serve --send`, expose port 8795 with a tunnel such as ngrok, and set that address as the webhook in Meta's developer console. The program checks Meta's signature on every message with the app secret and ignores anything WhatsApp didn't send.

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
| `Error: docs folder not found` | Check the folder passed with `--docs`. |
| `Error: no Markdown (.md) sections found in` | Save the articles as `.md` files with `##` headings. |
| `Error: no spoken questions found at` | Check the path of the WAV file or folder. |
| `Error: give a spoken question or a folder of them, --ask` | Add a WAV file or folder, `--ask "your question"`, or `--mic`. |
| `Error: GNANI_API_KEY is not set` | Do Step 1 to get a key, then run the command again and paste it when asked. |
| `Error: the Gnani API returned 401` | The key is wrong or was deleted. Copy it again from app.gnani.ai into `.env`. |
| `Error: the Gnani API returned 403` | The message says which: the key is no longer active (copy a fresh one from app.gnani.ai into `.env`), or it has no access to this service (ask Gnani to turn it on). If neither helps, check your credits there. |
| `Error: the Gnani API returned 429` | Too many requests at once. The script already retries; wait a minute and run it again. |
| `Error: could not reach the Gnani API` | Check your internet connection, VPN or office proxy, then run it again. |
| `Error: microphone input needs the sounddevice package` | Run `pip install sounddevice` with the virtual environment turned on (Step 4.2). |
| `The microphone hears nothing` | On a Mac, open System Settings > Privacy & Security > Microphone and turn on Terminal, then close and reopen Terminal. On Windows, open Settings > Privacy > Microphone and allow desktop apps. Use headphones so it doesn't hear its own voice. |

## For developers

### How it works

1. `Docs` splits every Markdown file at its headings and builds a BM25 index (word-overlap scoring that favours rare words).
2. The question is transcribed with `POST /stt/v3` (`model: prisma-v3.0`, `language_code: hi-IN,en-IN`).
3. Evon (`evon-v3.5`) rewrites it as an English search query, which lets Hindi questions find English articles.
4. Sections scoring below `--min-score` are dropped. With none left, the agent says it doesn't know without calling the LLM again.
5. Evon gets the question and the top sections, with instructions to answer only from them, and returns JSON with `found`, `answer` and `source`. If `found` is false, the agent says it doesn't know.
6. Timbre (`timbre-v3.0`) speaks the answer plus the article title. The LLM step runs on Gnani Evon v3.5 with the same key, so one key covers the whole pipeline.
7. `whatsapp.py` reads each audio message in the webhook, downloads it from the Graph API (or uses the local sample), transcribes it with `language_code: indic-auto`, and calls the same `answer` function. The reply is spoken by Timbre as OGG Opus, the format WhatsApp uses for voice notes.

### Options

Run `python support_agent.py --help` for the same list.

| Option | Default | What it does |
|---|---|---|
| `questions` | required | a spoken question (WAV) or a folder of them |
| `--ask` | - | type a question instead of speaking it |
| `--mic` | off | ask one question through the microphone |
| `--docs` | `samples/docs` | folder of Markdown help articles |
| `--language` | `hi-IN` | language to answer in |
| `--voice` | `Kalpana` | Timbre voice |
| `--min-score` | `1.5` | search score below which it says it doesn't know |
| `--out` | `out` | output folder |
| `--dry-run` | off | simulate Prisma, Evon and Timbre |

### How Gnani Evon v3.5 is used here

- **Model and endpoint.** `evon-v3.5` through the OpenAI-compatible endpoint `https://api.vachana.ai/v1`, with the same `GNANI_API_KEY`. `gnani.LLM` in `gnani.py` wraps it.
- **No thinking pause.** Evon reasons before answering by default, and those tokens count towards `max_tokens`. These calls send `reasoning_effort: "none"` so answers start straight away, which matters for voice.
- **Structured output.** Two calls: a short English search query (plain text), then the answer as JSON with `found`, `answer` and `source`, so the code can refuse to speak anything not grounded in the docs.
- **Low temperature.** Extraction and scoring calls use 0 to 0.2, so the same input gives the same result.
- **Language check.** When the reply has to be in a particular language, `gnani.ensure_language` checks the script and asks Evon once to rewrite if it answered in the wrong one.
- **Where to change the prompt.** Search the script for `llm.chat`; each call's instructions are in its `system` message.

### Change it

- **Bigger doc sets.** Swap `Docs.search` for a vector database or Elasticsearch; the rest stays the same.
- **Phone line.** Put it behind cookbook 46's realtime loop so callers can interrupt.
- **Hand off to a person.** When `found` is false, create a ticket or transfer the call instead of only saying so.
- **Answers in the docs' language.** Remove the rewrite step if your docs are in the same language as your callers.

### Production notes

- **Grounding.** Two checks stop made-up answers: a search score threshold, and Evon's `found` flag. Review `answers.json` weekly for wrong "found" answers.
- **Keep docs short.** One question per `##` section gives the cleanest matches and the shortest answers.
- **Personal data.** Questions can contain account details. Mask them before logging (see `pii.py` in cookbook 48).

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

**Does it make up answers?**
It answers only from your documentation and says it doesn't know when the docs don't cover the question.

**Can callers ask in Hindi if my docs are in English?**
Yes. Evon turns the question into an English search query, then answers in the caller's language.

**Do I need a vector database?**
No. It uses BM25 search over your Markdown files, which works well for help-centre sized docs.

**Does it say where the answer came from?**
Yes. The spoken answer ends with the article's title, and `answers.json` records the section.

**Can I type questions instead?**
Yes, with `--ask "your question"`.

---

Last tested: 2026-12-21. Dry run, and a live run against the Gnani API on the sample recordings (Windows, Python 3.14).
