# 51 · Live agent assist

Give a human call-centre agent live captions and on-screen suggestions from your playbook while the customer is still talking, with an optional whispered tip in their headset. Built on Gnani Prisma v3.0 realtime, Gnani Evon v3.5 and Gnani Timbre v3.0.

| | |
|---|---|
| Models | Gnani Prisma v3.0 realtime (two channels), Gnani Evon v3.5 (LLM), Gnani Timbre v3.0 (optional whisper) |
| You need | No coding. You copy and paste commands. |
| Time | 10 minutes |

> **You'll need a Gnani API key.** Get it at [app.gnani.ai/voice](https://app.gnani.ai/voice?utm_source=github&utm_medium=cookbook&utm_campaign=gnani-cookbooks&utm_content=51-live-agent-assist). New accounts get free credits, and Step 1 shows you how.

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
- [Step 6: Use your own playbook](#step-6-use-your-own-playbook)
- [Troubleshooting](#troubleshooting)
- [For developers](#for-developers)
- [Testing](#testing)
- [FAQ](#faq)

## What you get

New agents struggle on live calls and usually only get coaching afterwards. This cookbook helps during the call:

- **Live captions for both sides.** Each channel of a stereo call goes to its own Prisma realtime session, so agent and customer are captioned separately.
- **Playbook search.** When the customer finishes a sentence, the matching section of your playbook is found. Each section has a keywords line in Hindi and Hinglish, so it matches what customers actually say.
- **One short suggestion.** Evon turns the section into what to do and a line the agent can say, in the agent's language. If the section doesn't fit, nothing is shown.
- **On screen and in the ear.** Suggestions show in the terminal and on a local web page (`--web`). With `--whisper`, Timbre's `<whispers>` tag speaks the tip quietly into the agent's headset.

Captions and suggestions are saved, and sent to Evon, with common formats of personal data masked (phone and landline, account, card, Aadhaar, PAN, email, UPI ID, customer ID, OTP, PIN and CVV). A bare answer such as "चार सात एक नौ" is masked too, when the agent had just asked for it. Names are not masked. The agent's own screen shows the captions as they were said.

> **Privacy.** Live call audio is personal data under India's DPDP Act, and RBI guidelines apply to banks. Logs are masked, but the live stream still needs consent and secure handling. The sample call is synthetic.

## How it fits together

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

What happens, step by step:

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

## Before you start

- A computer with Windows 10 or later, or macOS 12 or later.
- Your own Gnani API key (see Step 1).

## Step 1: Get your Gnani API key

Everything this cookbook makes comes from Gnani's models, so you need your own key. It takes about two minutes, and new accounts get free credits.

1. Open [app.gnani.ai/voice](https://app.gnani.ai/voice?utm_source=github&utm_medium=cookbook&utm_campaign=gnani-cookbooks&utm_content=51-live-agent-assist) and sign up.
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

**3.2 Find this cookbook's folder.** Inside the unzipped folder, find the folder named `51-live-agent-assist`.

**3.3 Open a terminal inside it.**

- **Windows:** open the `51-live-agent-assist` folder in File Explorer. Click the address bar at the top, type `cmd` and press **Enter**. A Command Prompt opens, already inside the folder.
- **Mac:** open **Terminal** (press Cmd+Space, type Terminal, press Enter). Type `cd` followed by a space, but don't press Enter yet. Drag the `51-live-agent-assist` folder from Finder into the Terminal window, then press **Enter**.

**3.4 Check you're in the right place.**

**Windows**

```bat
dir
```

**Mac**

```bash
ls
```

You should see `README.md` and `agent_assist.py` in the list. If not, go back to 3.3.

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

**4.4 Run the preview.** It goes through every step with the sample files but sends nothing to Gnani, so it needs no key. It simulates Prisma, Evon and Timbre. The playbook search is real, so you see which section each customer sentence finds.

**Windows**

```bat
python agent_assist.py samples/call_002.wav --dry-run
```

**Mac**

```bash
python3 agent_assist.py samples/call_002.wav --dry-run
```

You should see something like this (numbers can differ slightly):

```text
     3.9s    agent: नमस्ते, सुरक्षा फाइनेंस में आपका स्वागत है। यह कॉल रिकॉर्ड की जा रही है।
     6.2s    agent: मैं आपकी मदद करती हूँ। कृपया अपना रजिस्टर्ड ईमेल बताइए।
    13.9s customer: मेरे क्रेडिट कार्ड से 2999 रुपये कट गए हैं, पर मैंने कुछ नहीं खरीदा।
    16.6s    agent: धन्यवाद अनीता जी। मैंने शिकायत दर्ज कर दी है। आपका रेफरेंस नंबर 7 7 3 4 1 है।
    19.3s    agent: सात कामकाजी दिनों में पैसे आपके खाते में वापस आ जाएँगे।
    23.9s customer: मेरा ईमेल है anita dot sharma at example dot com
    35.3s customer: पैसे कब तक वापस आएँगे?
  >> SUGGESTION (card-dispute.md > Customer reports a debit they did not make (unauthorised transaction)): (preview) Block the card first from the agent console (Cards > Block). Then register a dispute and give the customer the reference number. Tell them a
     say: (preview) I understand, let me help you with that.
  >> SUGGESTION (refunds.md > How long does a refund take?): (preview) Wallet refunds take up to 24 hours. Refunds to a bank account or card take 5 to 7 working days from the date the merchant starts the refund.
     say: (preview) I understand, let me help you with that.
  >> SUGGESTION (emi.md > Customer asks to change the EMI date): (preview) EMI dates can be changed once a year from the app (Loans > Change EMI date). A one-time charge of Rs 250 applies.
     say: (preview) I understand, let me help you with that.
Call ended. Captions and suggestions (10 lines, personal data masked) saved in out/dry-run/agent-assist
[dry run] 2 request(s), 86.4 s of audio, 3 LLM call(s)
This was a preview: nothing was sent to Gnani and the audio is silent or simulated.
Get your Gnani API key at https://app.gnani.ai/voice?utm_source=github&utm_medium=cookbook&utm_campaign=gnani-cookbooks&utm_content=51-live-agent-assist , then run the same command without --dry-run.
```

## Step 5: Run it with your key

**5.1 Run it for real.**

**Windows**

```bat
python agent_assist.py samples/call_002.wav --web
```

**Mac**

```bash
python3 agent_assist.py samples/call_002.wav --web
```

The first time, it asks for your key. Paste the key from Step 1 and press **Enter**. Nothing shows while you paste, which is normal; on Windows, right-click to paste. It checks the key with Gnani and saves it in a file called `.env` in this folder, so you only do this once. Never share `.env` or upload it to GitHub.

It prints a link, http://localhost:8770. Open it in your browser within 2 seconds, then watch the captions and suggestion cards appear as the sample call plays at real speed. Add `--whisper` to also hear the tips (saved as WAV files in `out/agent-assist/` if you have no speakers).

**5.2 Open the result.**

**Windows**

```bat
start out\agent-assist
```

**Mac**

```bash
open out/agent-assist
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

## Step 6: Use your own playbook

On a Mac, type `python3` wherever this section says `python`.

1. Write your playbook as Markdown files in a folder. Each situation is a `##` section with what the agent should do.
2. Under each `##` heading, add a `Keywords:` line with the words customers actually use, in every language they speak, including Hinglish in English letters:

```markdown
## Customer wants to close their account

Keywords: अकाउंट बंद करना है, account band karna, close my account, नहीं चाहिए

Check for pending EMIs, offer the retention plan once, then raise the closure request.
```

3. Run `python agent_assist.py my-call.wav --playbook my-playbook --web`. If the agent is on the right channel, add `--agent-channel 1`.

In production, the audio comes from your phone system instead of a file; see "For developers".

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
| `!! No suggestion for this line: ...` | The captions work, but Evon could not write a suggestion. The rest of the line says why, for example a key without Evon access. |
| `Error: playbook folder not found` | Check the folder passed with `--playbook`. |
| `Error: no playbook sections (## headings in .md files) in` | Write each situation as a `##` section in `.md` files. |
| `Error: agent assist needs a stereo recording with the agent and customer on separate channels` | Use a stereo recording with the agent and customer on separate channels. |
| `Error: GNANI_API_KEY is not set` | Do Step 1 to get a key, then run the command again and paste it when asked. |
| `Error: the Gnani API returned 401` | The key is wrong or was deleted. Copy it again from app.gnani.ai into `.env`. |
| `Error: the Gnani API returned 403` | The message says which: the key is no longer active (copy a fresh one from app.gnani.ai into `.env`), or it has no access to this service (ask Gnani to turn it on). If neither helps, check your credits there. |
| `Error: the Gnani API returned 429` | Too many requests at once. The script already retries; wait a minute and run it again. |
| `Error: could not reach the Gnani API` | Check your internet connection, VPN or office proxy, then run it again. |

## For developers

### How it works

1. The stereo call is split into its two channels and each is streamed at real-time pace to its own `wss://api.vachana.ai/stt/v3/stream` session (`model: prisma-v3.0`, 8 kHz, telephony VAD).
2. Every transcript is pushed to the agent's screen as it was said, and written to the log masked with `pii.redact`. `pii.last_ask` finds the turn it answers, looking back past short ones like "एक मिनट", so "4719" after "OTP बताइए" becomes `[OTP]`.
3. For customer sentences of three or more words, `Playbook.search` scores the sections with BM25 against the sentence, then against the last three lines if nothing matches.
4. Evon (`evon-v3.5`) gets the sentence and the best section and returns `relevant`, `title`, `do` and `say`. Irrelevant suggestions are dropped.
5. The local web page receives captions and suggestions over Server-Sent Events. With `--whisper`, `do` is spoken by Timbre with the `<whispers>` tag at speed 1.2. The LLM step runs on Gnani Evon v3.5 with the same key, so one key covers the whole pipeline.

### Options

Run `python agent_assist.py --help` for the same list.

| Option | Default | What it does |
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

### How Gnani Evon v3.5 is used here

- **Model and endpoint.** `evon-v3.5` through the OpenAI-compatible endpoint `https://api.vachana.ai/v1`, with the same `GNANI_API_KEY`. `gnani.LLM` in `gnani.py` wraps it.
- **No thinking pause.** Evon reasons before answering by default, and those tokens count towards `max_tokens`. These calls send `reasoning_effort: "none"` so answers start straight away, which matters for voice.
- **Structured output.** Each suggestion is JSON with `relevant`, `title`, `do` and `say`; irrelevant ones are dropped before the agent sees them. If `say` tells the customer that something is already done, such as a blocked card, before anyone on the call has said so, the program asks once more, and shows no line if that one says it too.
- **Low temperature.** Extraction and scoring calls use 0 to 0.2, so the same input gives the same result.
- **Language check.** When the reply has to be in a particular language, `gnani.ensure_language` checks the script and asks Evon once to rewrite if it answered in the wrong one.
- **Where to change the prompt.** Search the script for `llm.chat`; each call's instructions are in its `system` message.

### Change it

- **Real calls.** Replace the file with your phone system's media stream (Twilio Media Streams, Exotel, Asterisk AudioSocket, FreeSWITCH): call `rt.send_frames(pcm)` for each channel as frames arrive.
- **Your agent desktop.** The web page is plain HTML with Server-Sent Events. Point your CRM's side panel at it, or copy the `Board.push` messages into your own UI.
- **Compliance alerts too.** Run cookbook 33's checker on the agent channel in the same loop.
- **After-call summary.** At the end, send the captions to Evon for a summary and disposition code.

### Production notes

- **Keywords matter.** Customers rarely use playbook words. Add the phrases from real calls to each section's `Keywords:` line every week.
- **One suggestion at a time.** Agents ignore a flood. Keep the three-word minimum, and raise `--min-score` if suggestions feel noisy.
- **Limits.** Two realtime sessions per call; plans allow a set number at once (20 on the standard plans).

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

**Does the customer hear the suggestions?**
No. They appear on the agent's screen, and the whispered tip goes only to the agent's headset.

**How does it know what the customer means?**
It matches each customer sentence to your playbook sections, using keywords in the languages customers speak.

**Does it work with Hinglish?**
Yes. Prisma transcribes code-mixed speech, and keyword lines can mix scripts.

**Is the call recorded?**
The call's audio is not saved. With `--whisper`, the generated tips are saved as `whisper_*.wav`: a Timbre voice reading the suggestion, never the caller. Captions and suggestions are logged with common formats of personal data masked. Names stay in the log. Masking is by patterns, so it can miss a number given one digit per turn, English tens written in Hindi script ("फोर्टी सेवन"), an email spelled letter by letter, a card number read in many small pieces, an email split over two turns with only the name in the first, an email said with a plain "at" that looks like a website ("anita at company.co.in"), or a code asked for in a language other than Hindi or English. IFSC codes, passport, voter ID, licence and vehicle numbers and passwords are masked when the caller names them, so one said without its name, or a password that is one plain word, can stay. After a question about an OTP or account, it can also mask a harmless number.

**Can I show it inside our CRM?**
Yes. The local page uses Server-Sent Events and can be embedded or replaced.

---

Last tested: 2026-12-21. Dry run, and a live run against the Gnani API on the sample recordings (Windows, Python 3.14).
