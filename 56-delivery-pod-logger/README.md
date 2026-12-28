# 56 · Hands-free proof-of-delivery logger for drivers

Delivery drivers say a quick status update in Hindi or English and it becomes a structured dispatch event: order ID, status, payment and amount, with exceptions routed to the right team. Built on Gnani Prisma v3.0 and Gnani Evon v3.5, with a spoken confirmation from Gnani Timbre v3.0.

| | |
|---|---|
| Models | Gnani Prisma v3.0, Gnani Evon v3.5 (LLM) and Gnani Timbre v3.0 |
| You need | No coding. You copy and paste commands. |
| Time | 10 minutes |

> **You'll need a Gnani API key.** Get it at [app.gnani.ai/voice](https://app.gnani.ai/voice?utm_source=github&utm_medium=cookbook&utm_campaign=gnani-cookbooks&utm_content=56-delivery-pod-logger). New accounts get free credits, and Step 1 shows you how.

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
- [Step 6: Use your own orders and updates](#step-6-use-your-own-orders-and-updates)
- [Troubleshooting](#troubleshooting)
- [For developers](#for-developers)
- [Testing](#testing)
- [FAQ](#faq)

## What you get

Drivers shouldn't type while riding. With this, they say "Order 4821 Koramangala gate pe deliver ho gaya, customer ne cash ₹850 diya" and the system gets:

- **A dispatch event**: order ID, status (delivered, failed, rescheduled...), payment mode, amount, reason, timestamp and driver ID.
- **Exceptions, routed by rules you can read in `app.py`:**
  - unknown order goes to ops
  - an amount that doesn't match the manifest goes to finance, and so does a COD delivery with no payment heard. This includes partial deliveries: the program can't know what the delivered part cost, so finance checks it
  - cash taken on a prepaid order goes to finance, and so does a UPI or card amount collected on one, because the customer may have paid twice
  - money collected on an order that wasn't delivered (failed, rescheduled or returned) goes to finance
  - an order whose payment type in the manifest isn't COD or prepaid goes to finance, because its payment can't be checked
  - failed, rescheduled or returned delivery goes to customer support
  - an unclear update goes back to the driver for a call
- **A spoken confirmation** for the driver ("ऑर्डर 4821 डिलीवर, 850 रुपये cash। धन्यवाद।"), so they never look at the phone.

You get `dispatch_events.jsonl`, `exceptions.csv` for the ops desk, and with `--webhook` each event is posted to your dispatch system. The three sample updates include a normal delivery, a failed one and an amount mismatch. The manifest is made up.

## How it fits together

```mermaid
flowchart LR
    D[Driver says update<br/>Hinglish] --> P[Gnani Prisma v3.0<br/>areas as keyterms]
    P --> E[Gnani Evon v3.5<br/>order, status,<br/>payment, amount]
    M[(Today's manifest)] --> R{Rules in code}
    E --> R
    R -- all good --> EV[dispatch_events.jsonl]
    R -- exception --> X[exceptions.csv<br/>ops, finance, support]
    R --> T[Gnani Timbre v3.0<br/>confirmation for driver]
    EV -. --webhook .-> W[(Your dispatch system)]
```

## Before you start

- A computer with Windows 10 or later, or macOS 12 or later.
- Your own Gnani API key (see Step 1).
- A microphone, to speak an update with `--mic`.

## Step 1: Get your Gnani API key

Everything this cookbook makes comes from Gnani's models, so you need your own key. It takes about two minutes, and new accounts get free credits.

1. Open [app.gnani.ai/voice](https://app.gnani.ai/voice?utm_source=github&utm_medium=cookbook&utm_campaign=gnani-cookbooks&utm_content=56-delivery-pod-logger) and sign up.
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

**3.2 Find this cookbook's folder.** Inside the unzipped folder, find the folder named `56-delivery-pod-logger`.

**3.3 Open a terminal inside it.**

- **Windows:** open the `56-delivery-pod-logger` folder in File Explorer. Click the address bar at the top, type `cmd` and press **Enter**. A Command Prompt opens, already inside the folder.
- **Mac:** open **Terminal** (press Cmd+Space, type Terminal, press Enter). Type `cd` followed by a space, but don't press Enter yet. Drag the `56-delivery-pod-logger` folder from Finder into the Terminal window, then press **Enter**.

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

**4.4 Run the preview.** It goes through every step with the sample files but sends nothing to Gnani, so it needs no key. It runs the three sample updates with simulated Prisma, Evon and Timbre, and the real exception rules.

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
sample: Order 4821 Koramangala gate पे deliver हो गया, customer ने cash ₹850 दिया।
  -> order 4821: delivered, Rs 850 cash
  driver hears: ऑर्डर 4821 डिलीवर, 850 रुपये cash। धन्यवाद।

update_2: Order 4830, Indiranagar। Customer घर पे नहीं है, phone भी नहीं उठा रहे। कल try करूँगा।
  -> order 4830: failed
  !! not_delivered -> customer_support: customer not available, will retry tomorrow
  driver hears: ऑर्डर 4830 नोट कर लिया। ऑफिस से आपको कॉल आएगा।

update_3: Order 4844 delivered, Jayanagar। UPI से ₹800 आए।
  -> order 4844: delivered, Rs 800 upi
  !! amount_mismatch -> finance: collected Rs 800, expected Rs 820
  driver hears: ऑर्डर 4844 नोट कर लिया। ऑफिस से आपको कॉल आएगा।

Done: 3 update(s), 2 exception(s). Files in out/dry-run/dispatch
[dry run] 6 request(s), 135 characters, 27.7 s of audio, 3 LLM call(s)
This was a preview: nothing was sent to Gnani and the audio is silent or simulated.
Get your Gnani API key at https://app.gnani.ai/voice?utm_source=github&utm_medium=cookbook&utm_campaign=gnani-cookbooks&utm_content=56-delivery-pod-logger , then run the same command without --dry-run.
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

It processes the three sample updates in `public/`, prints each event and any exceptions, and saves the driver confirmations as `confirm_*.wav` in `out/dispatch/`. Open `exceptions.csv` in Excel to see what the ops desk would get.

**5.2 Open the result.**

**Windows**

```bat
start out\dispatch\exceptions.csv
```

**Mac**

```bash
open out/dispatch/exceptions.csv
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

## Step 6: Use your own orders and updates

On a Mac, type `python3` wherever this section says `python`.

1. Replace `data/manifest.csv` with today's orders: `order_id, area, customer, payment` (COD or prepaid), `cod_amount, slot`. Capitals and spaces don't matter. `Cash on Delivery (COD)` counts as COD, and `Prepaid (UPI)`, `Online`, `Paid online`, `UPI` or `Card` count as prepaid. `UPI` or `Card` with an amount in `cod_amount` could mean either, so a `Note:` asks you to write COD or prepaid. Amounts can be written `1250`, `1,250`, `₹1,250` or `Rs. 1250`. A row with no order number, such as a total at the bottom, is skipped with a `Note:`. Every other row is checked before any recording is sent, and a COD order without a clear amount stops the run with its line number.
2. Put drivers' voice updates in a folder and run `python app.py my-updates/ --driver DRV-07`. Or speak one now: `python app.py --mic`.
3. To send events to your system, add `DISPATCH_WEBHOOK_URL` to `.env` (or pass `--webhook`).

To change a rule, edit `route()` in `app.py`; each rule is a few plain lines.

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
| `Error: manifest not found` | Check the path passed with `--manifest`. |
| `Error: fix manifest.csv first. Nothing was sent.` | Correct the lines it lists. Usually a COD amount is missing or isn't one clear number. |
| `Error: manifest.csv has no column called ...` | Rename the column in the first line of the file to the name it asks for. |
| `Error: ... is not saved as UTF-8` | In Excel, use **Save As > CSV UTF-8**. |
| `Error: ...exceptions.csv is open in another program` | Close it in Excel and run again. |
| `Note: line 6 of manifest.csv was skipped, because it has no order number` | Nothing, if it is a total or a note. If it is an order, add its number and run again. |
| `Note: order ... has payment ...` | Write COD or prepaid for that order. Until then a delivery of it is sent to finance, not checked. |
| `Error: no update recordings found at` | Put the recordings in the folder, or pass a single file. |
| `Error: GNANI_API_KEY is not set` | Do Step 1 to get a key, then run the command again and paste it when asked. |
| `Error: the Gnani API returned 401` | The key is wrong or was deleted. Copy it again from app.gnani.ai into `.env`. |
| `Error: the Gnani API returned 403` | The message says which: the key is no longer active (copy a fresh one from app.gnani.ai into `.env`), or it has no access to this service (ask Gnani to turn it on). If neither helps, check your credits there. |
| `Error: the Gnani API returned 429` | Too many requests at once. The script already retries; wait a minute and run it again. |
| `Error: could not reach the Gnani API` | Check your internet connection, VPN or office proxy, then run it again. |
| `Error: microphone input needs the sounddevice package` | Run `pip install sounddevice` with the virtual environment turned on (Step 4.2). |
| `The microphone hears nothing` | On a Mac, open System Settings > Privacy & Security > Microphone and turn on Terminal, then close and reopen Terminal. On Windows, open Settings > Privacy > Microphone and allow desktop apps. Use headphones so it doesn't hear its own voice. |

## For developers

### How it works

1. `load_manifest()` checks every order first. Then each update goes to `POST /stt/v3` (`model: prisma-v3.0`, `format: codemix`) with the manifest's area names and words like COD and UPI as `keyterms`.
2. Evon (`evon-v3.5`) returns the order ID, status, payment mode, amount, reason and a confidence.
3. Values are cleaned in code (only known statuses and modes, digits-only order IDs), then `route()` checks the event against the manifest and adds exceptions with the team to send each to.
4. The event is appended to `dispatch_events.jsonl`, exceptions are added to `exceptions.csv` straight away, and with a webhook the event is POSTed.
5. A short confirmation is spoken by Timbre (`timbre-v3.0`, speed 1.2) for the driver.

### Options

Run `python app.py --help` for the same list.

| Option | Default | What it does |
|---|---|---|
| `updates` | `public` | an update recording, or a folder of them |
| `--mic` | off | speak one update into the microphone |
| `--manifest` | `data/manifest.csv` | today's orders CSV |
| `--driver` | `DRV-01` | driver ID to stamp on events |
| `--webhook` | - | POST each event here (or set DISPATCH_WEBHOOK_URL) |
| `--no-confirm` | off | don't make the spoken confirmation for the driver |
| `--out` | `out` | output folder |
| `--dry-run` | off | simulate Prisma, Evon and Timbre |

### How Gnani Evon v3.5 is used here

- **Model and endpoint.** `evon-v3.5` through the OpenAI-compatible endpoint `https://api.vachana.ai/v1`, with the same `GNANI_API_KEY`. `gnani.LLM` in `gnani.py` wraps it.
- **No thinking pause.** Evon reasons before answering by default, and those tokens count towards `max_tokens`. These calls send `reasoning_effort: "none"` so answers start straight away, which matters for voice.
- **Structured output.** Evon returns JSON with order ID, status, payment mode, amount and reason. Every exception rule after that is plain code you can read.
- **Low temperature.** Extraction and scoring calls use 0 to 0.2, so the same input gives the same result.
- **Language check.** When the reply has to be in a particular language, `gnani.ensure_language` checks the script and asks Evon once to rewrite if it answered in the wrong one.
- **Where to change the prompt.** Search the script for `llm.chat`; each call's instructions are in its `system` message.

### Change it

- **In a driver app.** Call this logic from your app's backend when a voice note is uploaded; return the confirmation audio to play.
- **Photos.** Add a photo path to the event for proof of delivery.
- **New rules.** Add to `route()`, for example "delivered outside the slot".
- **Other languages.** Set Prisma's language to `kn-IN,en-IN` for Kannada-speaking drivers; the confirmation can be in Kannada too.

### Production notes

- **Rules in code.** Exceptions never depend on the model's judgement, only on what it extracted.
- **Unclear updates.** A missing order ID or low confidence sends the update to `driver_callback` instead of guessing.
- **Data.** Events include customer areas; keep them with your other order data.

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

**Can drivers speak in Hinglish?**
Yes. Prisma handles Hindi-English code-mix, and area names are keyterms.

**What happens when the amount is wrong?**
The event is flagged as amount_mismatch and routed to finance.

**Does the driver need to look at the phone?**
No. A short spoken confirmation is played back.

**Can it send events to our system?**
Yes, with `--webhook` or `DISPATCH_WEBHOOK_URL` in `.env`.

**Where are the rules?**
In the `route()` function in `app.py`, in plain code.

---

Last tested: 2026-12-21. Dry run, and a live run against the Gnani API on the sample recordings (Windows, Python 3.14).
