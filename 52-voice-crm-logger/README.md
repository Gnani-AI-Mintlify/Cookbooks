# 52 · Voice-driven personal CRM and follow-up logger

Say a 30-second voice memo after a client meeting and get a CRM record, action items with real due dates, a follow-up email draft and a calendar invite. Indian names and company names stay spelled right. Built on Gnani Prisma v3.0 and Gnani Evon v3.5.

| | |
|---|---|
| Models | Gnani Prisma v3.0 (speech-to-text) and Gnani Evon v3.5 (LLM) |
| You need | No coding. You copy and paste commands. |
| Time | 10 minutes |

> **You'll need a Gnani API key.** Get it at [app.gnani.ai/voice](https://app.gnani.ai/voice?utm_source=github&utm_medium=cookbook&utm_campaign=gnani-cookbooks&utm_content=52-voice-crm-logger). New accounts get free credits, and Step 1 shows you how.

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
- [Step 6: Log your own meetings](#step-6-log-your-own-meetings)
- [Troubleshooting](#troubleshooting)
- [For developers](#for-developers)
- [Testing](#testing)
- [FAQ](#faq)

## What you get

After a meeting, nobody wants to type up notes. Record a voice memo in Hindi, English or both, like:

> "आज HSR Layout में Nimbus Pay के Karthik Raman से मिला। उन्हें Thursday तक Prisma latency deck भेजना है, और Meera Iyer से intro करवाना है। अगले हफ्ते Tuesday को follow-up call रखनी है।"

and you get, in `out/crm/`:

- **A CRM record** (`memo_....json`) with who you met, where, a one-line summary, action items and intros.
- **Real due dates.** "Thursday" becomes the coming Thursday's date, worked out from today.
- **A contacts sheet** (`contacts.csv`): your contacts, plus everyone new from this memo and earlier ones.
- **A follow-up email draft** (`.eml`) that opens in Outlook or Apple Mail, ready to edit and send.
- **A calendar invite** (`.ics`) for the follow-up call.

Your contacts' names go to Prisma as keyterms, so "Karthik Raman" and "Nimbus Pay" come out spelled the way they are in your CRM. The sample contacts and companies are made up.

## How it fits together

```mermaid
flowchart LR
    M[Voice memo<br/>Hindi + English] --> P[Gnani Prisma v3.0<br/>contacts as keyterms]
    C[(contacts.csv)] -. names .-> P
    P -- transcript --> E[Gnani Evon v3.5<br/>people, actions,<br/>intros, meeting]
    E --> D[Dates resolved<br/>from today]
    D --> J[CRM record .json]
    D --> CSV[contacts.csv]
    D --> EML[Email draft .eml]
    D --> ICS[Invite .ics]
```

## Before you start

- A computer with Windows 10 or later, or macOS 12 or later.
- Your own Gnani API key (see Step 1).
- A microphone, to record a memo with `--mic`.

## Step 1: Get your Gnani API key

Everything this cookbook makes comes from Gnani's models, so you need your own key. It takes about two minutes, and new accounts get free credits.

1. Open [app.gnani.ai/voice](https://app.gnani.ai/voice?utm_source=github&utm_medium=cookbook&utm_campaign=gnani-cookbooks&utm_content=52-voice-crm-logger) and sign up.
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

**3.2 Find this cookbook's folder.** Inside the unzipped folder, find the folder named `52-voice-crm-logger`.

**3.3 Open a terminal inside it.**

- **Windows:** open the `52-voice-crm-logger` folder in File Explorer. Click the address bar at the top, type `cmd` and press **Enter**. A Command Prompt opens, already inside the folder.
- **Mac:** open **Terminal** (press Cmd+Space, type Terminal, press Enter). Type `cd` followed by a space, but don't press Enter yet. Drag the `52-voice-crm-logger` folder from Finder into the Terminal window, then press **Enter**.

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

**4.4 Run the preview.** It goes through every step with the sample files but sends nothing to Gnani, so it needs no key. It uses the reference transcript of the sample memo and a simulated Evon answer, so you see every file it makes.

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
Heard: आज HSR Layout में Nimbus Pay के Karthik Raman से मिला। उन्हें Thursday तक Prisma latency deck भेजना है, और Meera Iyer से intro करवाना है। अगले हफ्ते Tuesday को follow-up call रखनी है।
Summary: (preview) Met Karthik Raman of Nimbus Pay at HSR Layout.
  [ ] Send the Prisma latency deck to Karthik Raman  (due 2026-12-10)
  [ ] Introduce Karthik Raman to Meera Iyer  (due no date)
  intro: Karthik Raman -> Meera Iyer
  meeting: Follow-up call with Karthik Raman on 2026-12-15 at 11:00
Files in out/dry-run/crm: memo_20261208-153259.json, memo_20261208-153259_followup.eml, memo_20261208-153259_invite.ics, contacts.csv
[dry run] 1 request(s), 16.9 s of audio, 1 LLM call(s)
This was a preview: nothing was sent to Gnani and the audio is silent or simulated.
Get your Gnani API key at https://app.gnani.ai/voice?utm_source=github&utm_medium=cookbook&utm_campaign=gnani-cookbooks&utm_content=52-voice-crm-logger , then run the same command without --dry-run.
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

It transcribes the sample memo, extracts the details with Evon and writes the files to `out/crm/`. Double-click the `.eml` file to open the follow-up email as a draft, and the `.ics` file to add the meeting to your calendar.

**5.2 Open the result.**

**Windows**

```bat
start out\crm
```

**Mac**

```bash
open out/crm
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

## Step 6: Log your own meetings

On a Mac, type `python3` wherever this section says `python`.

**Record a memo now:** run `python app.py --mic`, speak for up to a minute, then pause for two seconds.

**Use a recording from your phone:** copy it into this folder and run `python app.py my-memo.m4a` (M4A and MP3 need ffmpeg; WAV works without).

**Your contacts:** replace `data/contacts.csv` with an export from your CRM or phone (columns `name, company, email`). Common names for these columns work too, such as `Full Name`, `First Name` and `Last Name`, `Organisation` or `E-mail`, and other columns are kept. Emails from this file go into the draft's To line, unless two people have that name.

**The contacts sheet** is `out/crm/contacts.csv`. Each run brings your contacts file and the sheet together:

- People added by earlier memos stay, and nobody is added twice. People are matched by name, so if a memo mentions a second "Rahul Jain", add that person yourself.
- What you correct in either file is kept. If you changed the same detail in both, the sheet's value is used and a `Note:` tells you.
- Someone you delete from the sheet stays deleted. Someone you delete from your contacts file leaves the sheet too, and a `Note:` names them.
- If you use another contacts file (`--contacts`), people who are only in the first file are set aside, with your edits, and a `Note:` names them. They come back when you use the first file again. People added by memos stay in the sheet all the time.

`contacts_last_run.json` in the same folder is a copy of your contacts file from the last run, plus the people set aside. The program needs it to tell which file you changed, so leave it there.

**Your name on the email:** add `--me "Your Name"`.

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
| `Error: ... has no 'name' column` | Rename the column with people's names to `name` in the first line of your contacts file. Nothing was sent. If all the columns show as one name with `;` in it, save the file again with commas (**CSV UTF-8** in Excel). |
| `Error: ... is not saved as UTF-8` | In Excel, use **Save As > CSV UTF-8**. |
| `Error: ...contacts.csv is open in another program` | Close it in Excel and run again. |
| `Error: memo not found` | Check the file name and that you are in this cookbook's folder (Step 3). |
| `Error: no speech was heard in the memo` | Check the recording has speech, and the microphone is on (see Troubleshooting below). |
| `Error: GNANI_API_KEY is not set` | Do Step 1 to get a key, then run the command again and paste it when asked. |
| `Error: the Gnani API returned 401` | The key is wrong or was deleted. Copy it again from app.gnani.ai into `.env`. |
| `Error: the Gnani API returned 403` | The message says which: the key is no longer active (copy a fresh one from app.gnani.ai into `.env`), or it has no access to this service (ask Gnani to turn it on). If neither helps, check your credits there. |
| `Error: the Gnani API returned 429` | Too many requests at once. The script already retries; wait a minute and run it again. |
| `Error: could not reach the Gnani API` | Check your internet connection, VPN or office proxy, then run it again. |
| `Error: microphone input needs the sounddevice package` | Run `pip install sounddevice` with the virtual environment turned on (Step 4.2). |
| `The microphone hears nothing` | On a Mac, open System Settings > Privacy & Security > Microphone and turn on Terminal, then close and reopen Terminal. On Windows, open Settings > Privacy > Microphone and allow desktop apps. Use headphones so it doesn't hear its own voice. |

## For developers

### How it works

1. The memo is cut at pauses into pieces under 25 seconds and sent to `POST /stt/v3` (`model: prisma-v3.0`, `format: codemix`, `language_code: hi-IN,en-IN`) with the names and companies from your contacts and the contacts sheet as `keyterms` (the first 200). Each piece carries the previous text as `previous_text`.
2. Evon (`evon-v3.5`) gets the transcript, today's date and your known contacts, and returns one JSON object.
3. Evon only copies the day as it was said. `resolve_date` turns weekdays and "next week" into real dates in code. A date that has just gone ("20 December" said on the 24th) or two days at once ("Monday and Wednesday") is left as it was said, with "(check this date)". If no time was said, the invite is set for 11:00 and the program tells you to check it.
4. The record, contacts sheet, `.eml` draft (marked unsent) and `.ics` invite (in UTC, so every calendar app agrees) are written.

### Options

Run `python app.py --help` for the same list.

| Option | Default | What it does |
|---|---|---|
| `memo` | `public/sample.wav` | voice memo |
| `--mic` | off | record a memo with your microphone instead |
| `--contacts` | `data/contacts.csv` | your contacts CSV (name, company, email, ...) |
| `--me` | `Me` | your name, to sign the email draft |
| `--today` | - | pretend today is this date, YYYY-MM-DD (for testing) |
| `--out` | `out` | output folder |
| `--dry-run` | off | simulate Prisma and Evon |

### How Gnani Evon v3.5 is used here

- **Model and endpoint.** `evon-v3.5` through the OpenAI-compatible endpoint `https://api.vachana.ai/v1`, with the same `GNANI_API_KEY`. `gnani.LLM` in `gnani.py` wraps it.
- **No thinking pause.** Evon reasons before answering by default, and those tokens count towards `max_tokens`. These calls send `reasoning_effort: "none"` so answers start straight away, which matters for voice.
- **Structured output.** Evon returns one JSON object with people, action items, intros, a follow-up meeting and an email draft. Dates are then resolved in code from today's date.
- **Low temperature.** Extraction and scoring calls use 0 to 0.2, so the same input gives the same result.
- **Language check.** When the reply has to be in a particular language, `gnani.ensure_language` checks the script and asks Evon once to rewrite if it answered in the wrong one.
- **Where to change the prompt.** Search the script for `llm.chat`; each call's instructions are in its `system` message.

### Change it

- **Send to your CRM.** POST the record to HubSpot, Zoho or Salesforce at the end of `main()`. The JSON already has people, tasks and a summary.
- **WhatsApp memos.** Forward voice notes to cookbook 47's `whatsapp.py` and call this script's functions on them.
- **Your own fields.** Add keys to the Evon prompt (deal size, product interest) and to the record.
- **Reminders.** Turn each action item with a due date into its own `.ics` reminder.

### Production notes

- **Proper nouns.** Keep `contacts.csv` current; keyterms are the biggest help for names.
- **Privacy.** Memos can include personal details about clients. Keep `out/crm/` private, and don't commit it.
- **Review before sending.** The email is a draft on purpose; read it before you send.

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

**Does it understand Hinglish memos?**
Yes. Prisma's code-mix output keeps English words in English letters inside Hindi speech.

**How does it get dates right?**
Evon reads the day mentioned, and the code works out the actual date from today.

**Will names be spelled correctly?**
Names and companies in your contacts file are sent as keyterms, which keeps them spelled as you have them.

**Can I open the email in Outlook?**
Yes. The `.eml` file opens as a draft in Outlook or Apple Mail.

**Does it send anything automatically?**
No. It writes files; you decide what to send.

---

Last tested: 2026-12-21. Dry run, and a live run against the Gnani API on the sample recordings (Windows, Python 3.14).
