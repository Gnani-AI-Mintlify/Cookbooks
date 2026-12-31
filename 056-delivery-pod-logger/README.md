# Proof-of-delivery voice logger

> **Reading this in VS Code, Notepad or TextEdit?** You're looking at the raw text, full of symbols like `#`, `**`, `|` and `` ``` ``. In **VS Code**, press **Ctrl + Shift + V** (Mac: **Cmd + Shift + V**) to see the formatted page, with real headings, bold text, tables and clickable links. On GitHub the page is formatted automatically.

Drivers say a quick update in Hindi or English, and it becomes a delivery record, with any problem sent to the right team.

> **See the result first:** the [test run in Step 4](#step-4-do-a-test-run) shows three updates: one normal delivery, one failed, and one where the money doesn't match.

| | |
|---|---|
| **Time needed** | About 15 minutes the first time |
| **Difficulty** | Intermediate. No coding needed |
| **Language of the sample** | Hindi mixed with English (Hinglish). See [Which languages does this work with?](#which-languages-does-this-work-with) |
| **What else you need** | Nothing for the first run. A microphone or phone recordings for your own updates |

## Contents

1. [What this does, in plain words](#what-this-does-in-plain-words)
2. [Which languages does this work with?](#which-languages-does-this-work-with)
3. [What's in this folder](#whats-in-this-folder)
4. [Before you start (one time only)](#before-you-start-one-time-only)
5. [How to copy the commands in this guide](#how-to-copy-the-commands-in-this-guide)
6. [Run it, step by step](#run-it-step-by-step)
7. [Make it your own](#make-it-your-own)
8. [If something goes wrong](#if-something-goes-wrong)
9. [How it works, in one picture](#how-it-works-in-one-picture)
10. [For developers: how the code works](#for-developers-how-the-code-works)
11. [Privacy](#privacy)
12. [Next steps](#next-steps)
13. [Common questions](#common-questions)

## What this does, in plain words

Drivers shouldn't type while riding. With this, a driver just says:

> "Order 4821 Koramangala gate पे deliver हो गया, customer ने cash ₹850 दिया।"

("Order 4821 was delivered at the Koramangala gate, and the customer paid 850 rupees in cash.")

**You give it two things:**

| What | What's in it | Example |
|---|---|---|
| [public/](public) | Drivers' voice updates. | Three recordings |
| [data/manifest.csv](data/manifest.csv) | Today's orders (a **manifest**): the area, the customer and what to collect. | `4821,Koramangala,Customer A,COD,850,10:00-12:00` |

**COD** means cash on delivery.

| Step | What happens | Which Gnani service does it |
|---|---|---|
| 1 | The update becomes text, with your area names as hints. | **Prisma**, Gnani's speech-to-text service |
| 2 | The order number, status, payment and amount are picked out. | **Evon**, Gnani's AI writing model |
| 3 | They are checked against the manifest by fixed rules. | None. It happens on your computer |
| 4 | The driver hears a short confirmation, so there is no need to look at the phone. | **Timbre 3**, Gnani's text-to-speech service |

**Where problems go:**

| What happened | Sent to |
|---|---|
| The order isn't in the manifest | Operations |
| The amount doesn't match, or a COD delivery has no payment. This includes part deliveries, because the program can't know what the delivered part cost | Finance |
| Money was collected on a prepaid order, or on one that wasn't delivered | Finance |
| The manifest's payment type isn't COD or prepaid | Finance |
| The delivery failed, was rescheduled or was returned | Customer support |
| The update wasn't clear | Back to the driver, for a call |

**You get:**

| You get | What it is |
|---|---|
| `dispatch_events.jsonl` | One record per update, for your delivery system. |
| `exceptions.csv` | The problems, and the team for each. |
| `confirm_....wav` | What each driver hears. |

## Which languages does this work with?

| Drivers speak | What to expect |
|---|---|
| **Hindi mixed with English** | **Recommended.** This is what the sample uses and what was tested. |
| Only Hindi, or only English | Should work, but not tested. |
| Kannada, Tamil or another language | Not supported as it is. A developer can change it ([how](#ideas-for-changing-it)). |

**Why is the sample in Hinglish?** Drivers in Bengaluru and many other cities mix Hindi with words like "order", "deliver" and "cash".

## What's in this folder

| File | What it is | Do you need to change it? |
|---|---|---|
| [app.py](app.py) | **The program itself.** You run this. The rules are in `route()`. | No, unless you change a rule ([how](#change-the-rules)) |
| [data/manifest.csv](data/manifest.csv) | **Today's orders.** Made up. | **Yes**, to use your own ([how](#use-your-own-orders)) |
| [public/](public) | **Three sample updates**, 7 to 8 seconds each, and their words as text for the test run. Timbre 3 voices, not real drivers. | No |
| [gnani.py](gnani.py) | **Shared code** the program uses to talk to Prisma, Evon and Timbre. You never run it yourself. | No |
| [.env.example](.env.example) | **A template for your private API key.** You copy it to a file called `.env`. | **Yes, once** ([Step 3](#step-3-add-your-api-key)) |
| [requirements.txt](requirements.txt) | The list of Python add-ons this program needs. | No |
| [tests/](tests) and [TESTING.md](TESTING.md) | An automatic check and a checklist, for people who change the code ([how](#test-your-changes)). | No |
| `out/` | Appears after your first run. The records, the problems and the confirmations are saved here. Test runs are kept apart, in `out/dry-run`. | No |
| `.venv/` | Appears after [Step 1](#step-1-make-a-private-python-space). Python's private copy of the add-ons. | No |

**Everything you need is in this folder.** You don't need any other folder or download besides Python, the add-ons from [Step 2](#step-2-install-the-add-ons) and your API key.

## Before you start (one time only)

You need three things. If you have already done this for another cookbook, skip to [How to copy the commands](#how-to-copy-the-commands-in-this-guide).

### 1. Python 3.10 or newer

Python is the language this program is written in.

- **Windows:** download it from [python.org/downloads](https://www.python.org/downloads/). When the installer opens, **tick "Add python.exe to PATH"** at the bottom before you click **Install**.
- **Mac:** download it from [python.org/downloads](https://www.python.org/downloads/) and run the installer.

### 2. A Gnani API key, with LLM access

This is a password that lets the program use Gnani's services through your account. Sign up at [app.gnani.ai](https://app.gnani.ai) and copy your key. It starts with `vach_`.

Your key needs **LLM access**, so it can use Evon. If you're not sure, the program tells you on the first real run (see [If something goes wrong](#if-something-goes-wrong)). The test run in [Step 4](#step-4-do-a-test-run) doesn't need a key at all.

### 3. A terminal open in this folder

A **terminal** is a window where you type commands.

- **Windows:** open this folder (`056-delivery-pod-logger`) in File Explorer. Click the address bar at the top, type `powershell` and press **Enter**. A blue or black window opens, already inside this folder.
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

### 4. Later: a microphone

To speak an update yourself ([Step 7](#step-7-optional-speak-an-update)). **You don't need one for the first run.**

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

This reads [requirements.txt](requirements.txt) and downloads what's listed. It takes about a minute.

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

**3c. Paste your key** right after the `=` sign, so the line looks like this (with your real key):

```text
GNANI_API_KEY=vach_abc123yourkeyhere
```

No quotes and no spaces. The lines that start with `#` are notes and advanced settings. **Leave them as they are.** Evon uses the same Gnani key, so there is nothing else to fill in. **Save the file and close the editor.**

> **Mac:** files that start with a dot are hidden. Press **Cmd + Shift + .** in Finder to see them.
>
> **Skipped this step?** The first real run asks for your key, checks it and saves it in `.env` for you. Nothing shows while you paste, which is normal.

### Step 4: Do a test run

This runs the whole program with the sample files and pretend versions of Gnani's services. **Nothing is sent to Gnani**, and you don't need a key for this step. The part that makes it a test is `--dry-run` at the end. The checks against the manifest are real.

**Windows:**

```powershell
python app.py --dry-run
```

**Mac:**

```bash
python3 app.py --dry-run
```

**You should see** three updates. A line starting with `!!` is a problem and the team it goes to:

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

Done: 3 update(s), 2 exception(s). Files in out\dry-run\dispatch
[dry run] 6 request(s), 135 characters, 22.4 s of audio, 3 LLM call(s)
This was a preview: nothing was sent to Gnani and the audio is silent or simulated.
Get your Gnani API key at https://app.gnani.ai/voice , then run the same command without --dry-run.
```

(On a Mac the folder is shown with `/` instead of `\`.) The two problems are right: order 4830 wasn't delivered, and order 4844 is 20 rupees short. The confirmations are silent in a test run.

### Step 5: Run it for real

**Where to type this:** in the same terminal window as Steps 1 to 4. Check the line still starts with `(.venv)`. If you closed the window, open a new terminal in this folder ([how](#3-a-terminal-open-in-this-folder)) and run [Step 1b](#step-1-make-a-private-python-space) first.

**Windows:**

```powershell
python app.py
```

**Mac:**

```bash
python3 app.py
```

It takes a few seconds for each update. **You should see** the same three updates and the same two problems, from real Prisma and Evon answers. The wording of a reason can change from run to run.

**Running it again adds to the same files**, as it would through a working day. To start clean, add `--out out/day2` or delete `out/dispatch`.

### Step 6: Open the results

Open the `out` folder inside this folder, then `dispatch`. You'll find:

| File | What it is | What to do with it |
|---|---|---|
| **exceptions.csv** | The problems, and the team for each. | Double-click to open in Excel or any spreadsheet. |
| **confirm_sample.wav** and two more | What each driver hears. | Double-click to play. |
| **dispatch_events.jsonl** | One record per update. | Open in any text editor, or give it to your developer. |

Open it from the terminal:

**Windows:**

```powershell
explorer out\dispatch
```

**Mac:**

```bash
open out/dispatch
```

**Close `exceptions.csv` before you run the program again**, or it can't add to it.

### Step 7 (optional): Speak an update

**Windows:**

```powershell
python app.py --mic
```

**Mac:**

```bash
python3 app.py --mic
```

Say something like "Order 4821 delivered, cash 850", then pause.

## Make it your own

### Use your own orders

Copy [data/manifest.csv](data/manifest.csv) to `my_manifest.csv` in this folder and open it in Excel or any spreadsheet.

| Column | What it means | Rules |
|---|---|---|
| `order_id` | The order number. | Needed. A row without one is skipped with a `Note:`. |
| `area` | The part of town. | Helps the program hear area names correctly. |
| `customer` | The customer. | Any text. |
| `payment` | How it is paid. | `COD` or `prepaid`. "Cash on Delivery (COD)", "Online" and "Paid online" work too. |
| `cod_amount` | What to collect. | Needed for COD. `1250`, `1,250`, `₹1,250` and `Rs. 1250` all work. |
| `slot` | The delivery time. | Any text. |

**In Excel, save it as CSV UTF-8.** Every row is checked before anything is sent. A COD order without a clear amount stops the run and shows its line number.

### Use your own updates

Put your drivers' recordings in a folder called `my_updates`, then run:

**Windows:**

```powershell
python app.py my_updates --manifest my_manifest.csv --driver DRV-07
```

**Mac:**

```bash
python3 app.py my_updates --manifest my_manifest.csv --driver DRV-07
```

### Send the records to your own system

Add `DISPATCH_WEBHOOK_URL=` and your system's address to `.env`, or add `--webhook` and the address to the command. Each record is sent as soon as it is made, and is always saved on your computer too.

### Change the rules

The rules are in `route()` in [app.py](app.py). Each one is a few plain lines.

## If something goes wrong

The program checks your files before it sends anything, so most mistakes are caught early. Find the message you see:

| You see | What it means | How to fix it |
|---|---|---|
| `running scripts is disabled on this system` (Windows) | Windows blocks the activate command by default. | Run Option A or Option B from [Step 1b](#step-1-make-a-private-python-space), then run `.venv\Scripts\activate` again. If it is still blocked, your company may control this setting: type `cmd`, press **Enter**, and run `.venv\Scripts\activate` there. |
| `python is not recognized` or the Microsoft Store opens (Windows) | Python isn't installed, or "Add python.exe to PATH" wasn't ticked. | Run the Python installer again, choose **Modify**, and tick **Add Python to environment variables**. Then close and reopen the terminal. |
| `command not found: python` (Mac) | A Mac calls it `python3`. | Use the **Mac** boxes in this guide, which all say `python3`. |
| `No module named 'numpy'`, `No module named 'requests'` or another `No module named ...` | The add-ons aren't installed, or `(.venv)` isn't active. | Run [Step 1b](#step-1-make-a-private-python-space), then [Step 2](#step-2-install-the-add-ons) again. |
| `error: externally-managed-environment` (Mac) | `(.venv)` isn't active. | Run [Step 1b](#step-1-make-a-private-python-space), then [Step 2](#step-2-install-the-add-ons) again. |
| `can't open file ... No such file or directory` | The terminal is in a different folder. | Open the terminal in this folder ([how](#3-a-terminal-open-in-this-folder)) and run [Step 1b](#step-1-make-a-private-python-space) again. |
| `[notice] A new release of pip is available` | Nothing is wrong. | Ignore it. |
| `SSL: CERTIFICATE_VERIFY_FAILED` (Mac) | Python can't make secure connections yet. | Open **Finder > Applications**, then the Python folder, and double-click **Install Certificates.command**. Then run the command again. |
| `Error: GNANI_API_KEY is not set. ...` | The program can't find your key. | Check there is a file named exactly `.env` (not `.env.txt`) in this folder, with your key in it. See [Step 3](#step-3-add-your-api-key). |
| `Paste your key here and press Enter` | There is no key in `.env` yet, so the program is asking for it. | Paste your key and press **Enter**. Nothing shows as you paste. Or press **Ctrl + C** and do [Step 3](#step-3-add-your-api-key). |
| `Sorry, Gnani says this key is not valid ...` | The key was mistyped, or only part of it was copied. | Copy the whole key again from [app.gnani.ai](https://app.gnani.ai). |
| `Error: the Gnani API returned 401 ...` or `403` | The key is wrong or no longer active, or it has no access to this service. The rest of the line says which. | Copy a fresh key from [app.gnani.ai](https://app.gnani.ai) into `.env`, or ask Gnani to turn the service on. |
| `Error: the Gnani API returned 429 ...` | Too many requests at once. The program already tried again by itself. | Wait a minute and run the same command. |
| `Error: Evon returned 403. ...` (or `401`) | Your key has no access to Evon, or is no longer active. The rest of the line says which. | Ask Gnani to turn on LLM access for your key, or copy a fresh key from [app.gnani.ai](https://app.gnani.ai). |
| `Error: the LLM call failed (...)` | Evon could not answer, or an advanced `LLM_` line in `.env` is wrong. | Wait a minute and run it again. If you changed an `LLM_` line, put it back as in [.env.example](.env.example). |
| `Error: the LLM did not return valid JSON. ...` | Evon's answer was cut short or badly formed. | Run the same command again. |
| A message that you could not reach the Gnani API | Your internet is off, or a company network is blocking the connection. | Check your connection, VPN or office proxy, then run it again. |
| `Error: manifest not found ...` | The file after `--manifest` doesn't exist. | Check the name. |
| `Error: fix my_manifest.csv first. Nothing was sent.` | Some rows have a mistake. Usually a COD amount is missing or isn't one clear number. | Correct the lines it lists. |
| `Error: my_manifest.csv has no column called ...` | A column name in the first line is missing or misspelled. | Use the names in [Use your own orders](#use-your-own-orders). |
| `Error: ... is not saved as UTF-8. In Excel, use Save As > CSV UTF-8.` | Excel saved a plain "CSV". | Save it again as **CSV UTF-8**. |
| `Error: ...exceptions.csv is open in another program. ...` | Excel has the file open. | Close it and run again. |
| `Note: line 6 of my_manifest.csv was skipped, because it has no order number` | That row has no `order_id`. | Nothing, if it is a total or a note. If it is an order, add its number. |
| `Note: order ... has payment ...` | It isn't clear whether that order is COD or prepaid. | Write `COD` or `prepaid`. Until then, its delivery goes to finance unchecked. |
| `Error: no update recordings found at ...` | The folder has no recordings. | Put them in it, or name a single file. |
| `Error: microphone input needs the sounddevice package. ...` | One add-on is missing. | Run [Step 1b](#step-1-make-a-private-python-space), then [Step 2](#step-2-install-the-add-ons) again. |
| The microphone hears nothing | The terminal isn't allowed to use the microphone. | **Windows:** open **Settings > Privacy & security > Microphone** and allow desktop apps. **Mac:** open **System Settings > Privacy & Security > Microphone**, turn on Terminal, then close and reopen it. |
| `.env.txt` instead of `.env` (Windows) | Notepad added `.txt` when saving. | Run `ren .env.txt .env` in the terminal. |

## How it works, in one picture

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

Reading it left to right:

1. **Driver says update** is a recording or a microphone.
2. **Prisma** turns it into text. Area names from the manifest help it.
3. **Evon** picks out the order, status, payment and amount.
4. **Rules in code** check them against **today's manifest**. Evon doesn't decide what counts as a problem.
5. **dispatch_events.jsonl** gets every update, and **exceptions.csv** gets the problems.
6. **Timbre** speaks the confirmation.
7. **The dotted line** sends each record to your own system, if you set that up.

## For developers: how the code works

The program is [app.py](app.py). Everything that talks to Gnani is in [gnani.py](gnani.py).

| Part | What it does |
|---|---|
| `load_manifest()`, `payment_type()`, `rupees()` | Read the orders and stop on anything unclear. |
| `route()` | The rules: which problems an update has, and which team gets each. |
| `add_exception()` | Adds a problem to the file straight away. |
| `main()` | Listens, extracts, checks, saves and confirms. |
| [gnani.py](gnani.py) | The shared client. It paces requests to the plan limit, retries 429 and 5xx responses with backoff, and turns API errors into one-line messages. The same file is in cookbooks 46 to 57: if you fix it in one, copy the fix to the others. |
| `--dry-run` | Built into the client: Prisma, Evon and Timbre are simulated, so the rest of the program runs unchanged. |

### What happens on each run

1. `load_manifest()` checks every order first. Then each update goes to `POST /stt/v3` (`model: prisma-v3.0`, `format: codemix`) with the manifest's area names and words like COD and UPI as `keyterms`.
2. Evon (`evon-v3.5`) returns the order ID, status, payment mode, amount, reason and a confidence.
3. Values are cleaned in code (only known statuses and modes, digits-only order IDs), then `route()` checks the event against the manifest and adds exceptions with the team to send each to.
4. The event is appended to `dispatch_events.jsonl`, exceptions are added to `exceptions.csv` straight away, and with a webhook the event is POSTed.
5. A short confirmation is spoken by Timbre (`timbre-v3.0`, speed 1.2) for the driver.

### How Evon is used

- **Model and endpoint.** `evon-v3.5` through the OpenAI-compatible endpoint `https://api.vachana.ai/v1`, with the same `GNANI_API_KEY`. `gnani.LLM` in `gnani.py` wraps it.
- **No thinking pause.** Evon reasons before answering by default, and those tokens count towards `max_tokens`. These calls send `reasoning_effort: "none"` so answers start straight away, which matters for voice.
- **Structured output.** Evon returns JSON with order ID, status, payment mode, amount and reason. Every exception rule after that is plain code you can read.
- **Low temperature.** Extraction and scoring calls use 0 to 0.2, so the same input gives the same result.
- **Language check.** When the reply has to be in a particular language, `gnani.ensure_language` checks the script and asks Evon once to rewrite if it answered in the wrong one.
- **Where to change the prompt.** Search the script for `llm.chat`; each call's instructions are in its `system` message.

### Ideas for changing it

- **In a driver app.** Call this logic from your app's backend when a voice note is uploaded; return the confirmation audio to play.
- **Photos.** Add a photo path to the event for proof of delivery.
- **New rules.** Add to `route()`, for example "delivered outside the slot".
- **Other languages.** Set Prisma's language to `kn-IN,en-IN` for Kannada-speaking drivers; the confirmation can be in Kannada too.

### Before you use it for real

- **Rules in code.** Exceptions never depend on the model's judgement, only on what it extracted.
- **Unclear updates.** A missing order ID or low confidence sends the update to `driver_callback` instead of guessing.
- **Data.** Events include customer areas; keep them with your other order data.

### Test your changes

This copies the folder to a temporary place, runs the sample there as a test run, and prints `PASS` or `FAIL`. Nothing is sent to Gnani:

**Windows:**

```powershell
python tests/test_smoke.py
```

**Mac:**

```bash
python3 tests/test_smoke.py
```

Add `--live` to run it for real with your key. [TESTING.md](TESTING.md) lists what to check by hand.

### Command-line options

| Option | Default | Meaning |
|---|---|---|
| `updates` | `public` | an update recording, or a folder of them |
| `--mic` | off | speak one update into the microphone |
| `--manifest` | `data/manifest.csv` | today's orders CSV |
| `--driver` | `DRV-01` | driver ID to stamp on events |
| `--webhook` | - | POST each event here (or set DISPATCH_WEBHOOK_URL) |
| `--no-confirm` | off | don't make the spoken confirmation for the driver |
| `--out` | `out` | output folder |
| `--dry-run` | off | simulate Prisma, Evon and Timbre |

`python app.py --help` prints the same list.

## Privacy

Updates hold order numbers, areas and drivers' voices. The recordings go to Gnani's Prisma service and the text to Evon. Tell drivers how their recordings are used, and keep `out/dispatch` with your other order data. **Drivers should stop, or use a hands-free headset, before they speak an update.** The sample voices are Timbre 3 voices, not real people. The orders are made up.

> **Last tested:** 21 Dec 2026 with `prisma-v3.0`, `evon-v3.5` and `timbre-v3.0` on the sample files, Windows, Python 3.14. 

## Next steps

Other Gnani cookbooks that build on this one:

- **Fleet incident report by voice**, for breakdowns and accidents
- **Address verification call with landmark capture**, to fix the address after a failed delivery
- **Hands-free data entry for field agents**, to fill in any form by voice

## Common questions

- **Can drivers speak in Hinglish?** Yes. Prisma handles Hindi-English code-mix, and area names are keyterms.
- **What happens when the amount is wrong?** The event is flagged as amount_mismatch and routed to finance.
- **Does the driver need to look at the phone?** No. A short spoken confirmation is played back.
- **Can it send events to our system?** Yes, with `--webhook` or `DISPATCH_WEBHOOK_URL` in `.env`.
- **Where are the rules?** In the `route()` function in `app.py`, in plain code.

<details>
<summary><strong>Full script</strong> (the whole of app.py, for reading on the web)</summary>

```python app.py
"""Hands-free proof-of-delivery logger: a driver's spoken update becomes a structured dispatch event.

"Order 4821 Koramangala gate pe deliver ho gaya, customer ne cash ₹850 diya."
  1. Gnani Prisma v3.0 transcribes the update, with area names and payment words as keyterms.
  2. Gnani Evon v3.5 extracts order ID, delivery status, payment mode, amount and any reason.
  3. Rules you can read in this file check it against the day's manifest and route exceptions:
     unknown order, cash amount that doesn't match, cash taken on a prepaid order, failed or
     rescheduled delivery, or an update too unclear to trust.
  4. Gnani Timbre v3.0 reads a short confirmation back to the driver, so they never look at the phone.

Output: one event per update in dispatch_events.jsonl, exceptions.csv for the ops desk, and
an optional POST of each event to your dispatch webhook.

    python app.py --dry-run                   # preview with the three updates in public/
    python app.py                             # real run
    python app.py my-update.m4a --driver DRV-07
    python app.py --mic --driver DRV-07       # speak an update now
"""
from __future__ import annotations

import argparse
import csv
import json
import os
import re
from datetime import datetime, timezone
from pathlib import Path

import gnani

HERE = Path(__file__).resolve().parent
SAMPLE_RATE = 16000
AUDIO_EXT = {".wav", ".mp3", ".m4a", ".ogg", ".aac", ".flac"}
STATUSES = {"delivered", "failed", "partially_delivered", "returned", "rescheduled"}
MODES = {"cash", "upi", "card", "prepaid", "none"}
ROUTES = {  # exception -> team that handles it
    "unknown_order": "ops", "amount_mismatch": "finance", "cash_on_prepaid": "finance", "paid_on_prepaid": "finance",
    "not_delivered": "customer_support", "unclear_update": "driver_callback", "missing_payment": "finance",
    "unknown_payment_type": "finance",
}
# How your order system may write the payment. Any other word, such as "not" or "partly", means: ask a person.
ON_DELIVERY = {"cod", "cash", "सीओडी", "कैश", "नकद"}
PAID = {"prepaid", "paid", "online", "प्रीपेड", "ऑनलाइन"}
PAID_BY = {"upi", "card", "netbanking", "banking", "wallet"}  # how it was paid, or how it will be paid at the door
SMALL_WORDS = {"by", "via", "or", "pay", "payment", "pre", "already", "credit", "debit", "net"}


def payment_type(text: str | None, due=None) -> str | None:
    """'COD ', 'Cash on Delivery (COD)' and 'c.o.d.' are cod. 'Prepaid (UPI)' and 'Paid online' are prepaid.
    None if it isn't clear. due is the amount to collect: 'UPI' with an amount still due could be either."""
    plain = re.sub(r"[\s._()\[\]/,:;+&-]+", " ", str(text or "").lower())
    words = set(re.sub(r"\bc o d\b|\b(?:on|at) (?:the )?(?:delivery|door)\b|ऑन डिलीवरी", "cod", plain).split())
    if words - ON_DELIVERY - PAID - PAID_BY - SMALL_WORDS or (words & ON_DELIVERY and words & PAID):
        return None
    if words & ON_DELIVERY:
        return "cod"
    return "prepaid" if words & PAID or (words & PAID_BY and not rupees(due)) else None


def rupees(text) -> float | None:
    """'1,250', '₹1,250', 'Rs. 1250' and '1250/-' are all 1250. None if it isn't clearly one amount."""
    t = re.sub(r"^(?:₹|rs\.?|inr|रु\.?)\s*|\s*(?:/-|rs\.?|inr|rupees)$", "", str(text if text is not None else "").strip().lower()).strip()
    if not re.fullmatch(r"(?:\d+|\d{1,3}(?:,\d{2,3})*,\d{3})(?:\.\d+)?", t):
        return None
    return float(t.replace(",", ""))


def load_manifest(path: Path) -> dict:
    """Today's orders by order ID. Every row is checked here, before any recording is sent."""
    try:
        with open(path, newline="", encoding="utf-8-sig") as f:
            rows = [{re.sub(r"[\s_-]+", "_", (k or "").strip().lower()): v for k, v in r.items()} for r in csv.DictReader(f)]
    except UnicodeDecodeError:
        raise gnani.GnaniError(f"Error: {path.name} is not saved as UTF-8. In Excel, use Save As > CSV UTF-8.") from None
    missing = [c for c in ("order_id", "area", "payment", "cod_amount") if rows and c not in rows[0]]
    if missing:
        raise gnani.GnaniError(f"Error: {path.name} has no column called {', '.join(missing)}. It has: {', '.join(rows[0])}.")
    orders, problems, skipped = {}, [], 0
    for line, row in enumerate(rows, start=2):
        written = (row["order_id"] or "").strip()
        order_id = re.sub(r"\D", "", re.sub(r"\.0$", "", written))  # digits only, like the driver's update
        if not order_id or re.match(r"(?:grand |sub ?)?total|कुल", written.lower()):  # a total or a note, not an order
            if any(str(v or "").strip() for v in row.values()):
                skipped += 1
                print(f"Note: line {line} of {path.name} was skipped, because it has no order number"
                      f"{f' ({written})' if written else ''}. If it is an order, add its number and run again.")
            continue
        payment, amount = payment_type(row["payment"], row["cod_amount"]), rupees(row["cod_amount"])
        if payment == "cod" and amount is None:
            problems.append(f"line {line}, order {order_id}: cod_amount is '{row['cod_amount'] or ''}'. Write a number, like 1250")
        elif payment is None:
            print(f"Note: order {order_id} has payment '{row['payment'] or ''}'. Use COD or prepaid. Until then, its payment can't be checked.")
        order = {**row, "payment": payment or row["payment"], "cod_amount": amount or 0}
        if order_id in orders and any(orders[order_id][k] != order[k] for k in ("payment", "cod_amount")):
            problems.append(f"line {line}: order {order_id} is in the file twice, with different payments")
        orders[order_id] = order
    if skipped and not orders:
        problems.append("no line has an order number in the order_id column")
    if problems:
        raise gnani.GnaniError(f"Error: fix {path.name} first. Nothing was sent.\n  " + "\n  ".join(problems))
    return orders


def route(event: dict, manifest: dict) -> list[dict]:
    """Deterministic checks. Each exception says what's wrong and who should act."""
    issues = []
    order = manifest.get(str(event.get("order_id") or ""))
    if not event.get("order_id") or event.get("confidence", 1) < 0.6:
        issues.append({"type": "unclear_update", "detail": "order ID missing or update unclear; call the driver"})
    elif order is None:
        issues.append({"type": "unknown_order", "detail": f"order {event['order_id']} is not on today's manifest"})
    status, mode, amount = event.get("status"), event.get("payment_mode"), event.get("amount")
    if order and status in ("delivered", "partially_delivered"):
        payment, expected = payment_type(order.get("payment"), order.get("cod_amount")), rupees(order.get("cod_amount"))
        part = " (only part was delivered, so check what was due)" if status == "partially_delivered" else ""
        if payment is None or (payment == "cod" and expected is None):
            issues.append({"type": "unknown_payment_type",
                           "detail": f"manifest has payment '{order.get('payment') or ''}' and amount '{order.get('cod_amount')}', so the payment was not checked"})
        elif payment == "cod":
            if amount is None or mode in ("none", "prepaid", None):
                issues.append({"type": "missing_payment", "detail": f"COD order delivered but no payment heard (expected Rs {expected:.0f}){part}"})
            elif abs(float(amount) - expected) > 0.5:
                issues.append({"type": "amount_mismatch", "detail": f"collected Rs {float(amount):.0f}, expected Rs {expected:.0f}{part}"})
        elif mode == "cash":
            issues.append({"type": "cash_on_prepaid", "detail": "cash collected on a prepaid order"})
        elif mode in ("upi", "card") and amount and float(amount) > 0:  # "paid by UPI" with no amount is how it was prepaid
            issues.append({"type": "paid_on_prepaid", "detail": f"Rs {float(amount):.0f} collected by {mode} on a prepaid order, so the customer may have paid twice"})
    elif order and status in ("failed", "rescheduled", "returned") and amount and mode in ("cash", "upi", "card"):
        issues.append({"type": "amount_mismatch", "detail": f"collected Rs {float(amount):.0f}, but the order was not delivered"})
    if event.get("status") in ("failed", "rescheduled", "returned"):
        issues.append({"type": "not_delivered", "detail": event.get("reason") or event["status"]})
    for i in issues:
        i["route_to"] = ROUTES[i["type"]]
    return issues


def add_exception(path: Path, row: dict) -> None:
    new = not path.exists()
    with open(path, "a", newline="", encoding="utf-8-sig" if new else "utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["order_id", "driver", "type", "route_to", "detail", "transcript"])
        if new:
            w.writeheader()
        w.writerow(row)


def mock_extract(messages: list[dict]) -> str:
    text = messages[-1]["content"]
    m = re.search(r"\b(\d{4})\b", text)
    amount = re.search(r"₹\s*(\d+)", text)
    status = "failed" if "नहीं है" in text else "delivered"
    mode = "upi" if "UPI" in text else ("cash" if "cash" in text else "none")
    return json.dumps({"order_id": m.group(1) if m else None, "status": status, "payment_mode": mode if status == "delivered" else "none",
                       "amount": int(amount.group(1)) if amount and status == "delivered" else None,
                       "location_note": "(preview)", "reason": "customer not available, will retry tomorrow" if status == "failed" else None,
                       "confidence": 0.9})


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(description="Driver voice update to dispatch event with Gnani Prisma v3.0 and Evon v3.5.")
    p.add_argument("updates", nargs="?", default=str(HERE / "public"), help="an update recording, or a folder of them (default public/)")
    p.add_argument("--mic", action="store_true", help="speak one update into the microphone")
    p.add_argument("--manifest", default=str(HERE / "data" / "manifest.csv"), help="today's orders CSV")
    p.add_argument("--driver", default="DRV-01", help="driver ID to stamp on events (default DRV-01)")
    p.add_argument("--webhook", default=os.environ.get("DISPATCH_WEBHOOK_URL"), help="POST each event here (or set DISPATCH_WEBHOOK_URL)")
    p.add_argument("--no-confirm", action="store_true", help="don't make the spoken confirmation for the driver")
    p.add_argument("--out", default="out", help="output folder (default out)")
    p.add_argument("--dry-run", action="store_true", help="simulate Prisma, Evon and Timbre")
    return p


def main() -> None:
    gnani.load_env()  # first, because --webhook takes its default from DISPATCH_WEBHOOK_URL in .env
    args = build_parser().parse_args()
    mpath = Path(args.manifest)
    if not mpath.is_file():
        raise gnani.GnaniError(f"Error: manifest not found: {mpath}")
    manifest = load_manifest(mpath)
    client = gnani.Gnani(dry_run=args.dry_run)
    llm = gnani.LLM(dry_run=args.dry_run, usage=client.usage, mock=mock_extract)
    keyterms = sorted({r["area"] for r in manifest.values() if r["area"]}) + ["COD", "UPI", "cash", "deliver", "order"]

    if args.mic:
        print("Speak the update, then pause.")
        items = [("mic", gnani.wav_bytes(gnani.record_until_silence(SAMPLE_RATE), SAMPLE_RATE), None)]
    else:
        src = Path(args.updates)
        files = sorted(f for f in src.iterdir() if f.suffix.lower() in AUDIO_EXT) if src.is_dir() else [src]
        if not files or not files[0].is_file():
            raise gnani.GnaniError(f"Error: no update recordings found at {src}.")
        items = [(f.stem, f, None) for f in files]

    out_dir = Path(args.out) / ("dry-run" if args.dry_run else "") / "dispatch"
    out_dir.mkdir(parents=True, exist_ok=True)
    events_f = open(out_dir / "dispatch_events.jsonl", "a", encoding="utf-8")
    exceptions, exceptions_path = [], out_dir / "exceptions.csv"  # added to on every run, like dispatch_events.jsonl
    if exceptions_path.exists():
        try:
            open(exceptions_path, "a").close()
        except PermissionError:
            raise gnani.GnaniError(f"Error: {exceptions_path} is open in another program. Close it and run again.") from None
    for name, audio, _ in items:
        heard = client.stt(audio, language="hi-IN,en-IN", fmt="codemix", keyterms=keyterms).get("transcript", "").strip()
        print(f"\n{name}: {heard or '(nothing heard)'}")
        data = llm.chat_json([
            {"role": "system", "content": (
                "Extract a delivery status update spoken by a driver in Hindi, English or a mix. Return JSON: order_id "
                "(digits only, null if not said), status (delivered|failed|partially_delivered|returned|rescheduled), "
                "payment_mode (cash|upi|card|prepaid|none), amount (number in rupees or null), location_note, reason "
                "(why not delivered, in English, or null), confidence (0 to 1, how sure you are the update is complete).")},
            {"role": "user", "content": heard or "(silence)"}], max_tokens=300, temperature=0)
        status, mode = (str(data.get(k) or "").strip().lower() for k in ("status", "payment_mode"))
        status = status if status in STATUSES else "failed"
        mode = mode if mode in MODES else "none"
        amount = rupees(data.get("amount"))
        try:
            confidence = float(data.get("confidence") or 0)
        except (TypeError, ValueError):
            confidence = 0.0  # not a number: treat it as unclear, so someone calls the driver
        event = {"event_id": f"{args.driver}-{datetime.now(timezone.utc).strftime('%Y%m%d%H%M%S%f')}",
                 "at": datetime.now(timezone.utc).isoformat(timespec="seconds"), "driver": args.driver,
                 "order_id": re.sub(r"\D", "", str(data.get("order_id") or "")) or None, "status": status,
                 "payment_mode": mode, "amount": amount, "location_note": data.get("location_note"),
                 "reason": data.get("reason"), "confidence": confidence, "transcript": heard}
        event["exceptions"] = route(event, manifest)
        events_f.write(json.dumps(event, ensure_ascii=False) + "\n")
        events_f.flush()
        amount_text = f", Rs {amount:.0f} {mode}" if amount is not None else ""
        print(f"  -> order {event['order_id']}: {status}{amount_text}")
        for e in event["exceptions"]:
            print(f"  !! {e['type']} -> {e['route_to']}: {e['detail']}")
            exceptions.append({"order_id": event["order_id"], "driver": args.driver, **e, "transcript": heard})
            add_exception(exceptions_path, exceptions[-1])  # straight away, so a later error can't lose it
        if args.webhook and not args.dry_run:
            import requests
            try:
                r = requests.post(args.webhook, json=event, timeout=10)
                print(f"  posted to webhook: {r.status_code}")
            except requests.RequestException as exc:
                print(f"  could not post to webhook ({exc.__class__.__name__}); the event is still saved")
        if not args.no_confirm:
            if event["exceptions"]:
                say = f"ऑर्डर {event['order_id'] or ''} नोट कर लिया। ऑफिस से आपको कॉल आएगा।"
            else:
                say = f"ऑर्डर {event['order_id']} {'डिलीवर' if status == 'delivered' else status}" + \
                      (f", {amount:.0f} रुपये {mode}" if amount is not None else "") + "। धन्यवाद।"
            gnani.write_wav(out_dir / f"confirm_{name}.wav", client.tts_pcm(say, "Avinash", "hi-IN", 1.2, 24000), 24000)
            print(f"  driver hears: {say}")
    events_f.close()
    print(f"\nDone: {len(items)} update(s), {len(exceptions)} exception(s). Files in {out_dir}")
    gnani.print_usage(client.usage, args.dry_run)


if __name__ == "__main__":
    gnani.run_main(main)
```

</details>
