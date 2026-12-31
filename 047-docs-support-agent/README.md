# Support agent grounded in your docs

> **Reading this in VS Code, Notepad or TextEdit?** You're looking at the raw text, full of symbols like `#`, `**`, `|` and `` ``` ``. In **VS Code**, press **Ctrl + Shift + V** (Mac: **Cmd + Shift + V**) to see the formatted page, with real headings, bold text, tables and clickable links. On GitHub the page is formatted automatically.

Answer customers' spoken questions from your own help articles, in their language, and say "I don't know" when the articles don't cover it.

> **See the result first:** the [test run in Step 4](#step-4-do-a-test-run) shows three questions, the article each one found, and one question the agent declines.

| | |
|---|---|
| **Time needed** | About 15 minutes the first time |
| **Difficulty** | Advanced. No coding needed to run it |
| **Language of the sample** | Hindi questions, English help articles, and one Tamil voice note. See [Which languages does this work with?](#which-languages-does-this-work-with) |
| **What else you need** | Nothing for the first run. A microphone to ask your own questions out loud |

## Contents

1. [What this does, in plain words](#what-this-does-in-plain-words)
2. [Which languages does this work with?](#which-languages-does-this-work-with)
3. [What's in this folder](#whats-in-this-folder)
4. [Before you start (one time only)](#before-you-start-one-time-only)
5. [How to copy the commands in this guide](#how-to-copy-the-commands-in-this-guide)
6. [Run it, step by step](#run-it-step-by-step)
7. [Make it your own](#make-it-your-own)
8. [Put it on WhatsApp](#put-it-on-whatsapp)
9. [If something goes wrong](#if-something-goes-wrong)
10. [How it works, in one picture](#how-it-works-in-one-picture)
11. [For developers: how the code works](#for-developers-how-the-code-works)
12. [Privacy](#privacy)
13. [Next steps](#next-steps)
14. [Common questions](#common-questions)

## What this does, in plain words

Support lines answer the same questions all day, and a bot that makes up answers loses customers' trust. This one only answers from what you have written.

**You give it two things:**

| What | What's in it | Example |
|---|---|---|
| [samples/docs/](samples/docs) | Your help articles, one text file each. | [refunds.md](samples/docs/refunds.md): "When will I get my refund?" |
| [samples/questions/](samples/questions) | Recorded questions. | `UPI से एक दिन में कितने पैसे भेज सकते हैं?` ("How much can I send by UPI in a day?") |

The articles are for **YatraPay**, a made-up wallet app. Two of the three questions are covered. The third, about loans, is not, so you can see both behaviours.

| Step | What happens | Which Gnani service does it |
|---|---|---|
| 1 | The question becomes text. | **Prisma**, Gnani's speech-to-text service |
| 2 | It becomes a few English search words, so a Hindi question can find an English article. | **Evon**, Gnani's AI writing model |
| 3 | Your articles are searched on your own computer. If nothing fits, the agent says it doesn't know and offers a person. | None |
| 4 | A one or two sentence answer is written from the matching sections only. | **Evon** |
| 5 | The answer is spoken, ending with the article's title. | **Timbre 3**, Gnani's text-to-speech service |

**You get:**

| You get | What it is |
|---|---|
| `answer_q1.wav`, `answer_q2.wav`, ... | A spoken answer for each question. |
| `answers.json` | Each question, its answer and the section it came from. |

A second program, [whatsapp.py](whatsapp.py), answers WhatsApp voice notes the same way ([Step 8](#step-8-optional-answer-a-whatsapp-voice-note)).

## Which languages does this work with?

Your articles can stay in English. The question and the answer can be in another language:

| Answer in | Add to the command | What to expect |
|---|---|---|
| **Hindi** | Nothing | **Recommended.** This is what the sample uses and what was tested. |
| Another Timbre language | `--language` with `hi-IN`, `en-IN`, `ta-IN`, `te-IN`, `kn-IN`, `ml-IN`, `mr-IN`, `pa-IN`, `bn-IN` or `gu-IN` | Not tested with this program. |
| The language of a WhatsApp voice note | Nothing. [whatsapp.py](whatsapp.py) works it out. | Tested with one Tamil note. |

Questions recorded for `support_agent.py` can be in Hindi, English or a mix of both.

**Why is the sample in Hindi with English articles?** That is how many Indian companies work: the help centre is in English, and customers call in their own language.

## What's in this folder

| File | What it is | Do you need to change it? |
|---|---|---|
| [support_agent.py](support_agent.py) | **The program itself.** You run this. | No |
| [whatsapp.py](whatsapp.py) | **The WhatsApp version** ([Step 8](#step-8-optional-answer-a-whatsapp-voice-note)). | No |
| [samples/docs/](samples/docs) | **The help articles:** four short ones for a made-up wallet app. | **Yes**, to use your own ([how](#use-your-own-help-articles)) |
| [samples/questions/](samples/questions) | **Three recorded questions**, and their words as text for the test run. The callers are Timbre 3 voices, not real people. | No |
| [samples/whatsapp/](samples/whatsapp) | A sample Tamil voice note and the message WhatsApp would send with it. | No |
| [gnani.py](gnani.py) | **Shared code** the program uses to talk to Prisma, Evon and Timbre. You never run it yourself. | No |
| [.env.example](.env.example) | **A template for your private API key.** You copy it to a file called `.env`. | **Yes, once** ([Step 3](#step-3-add-your-api-key)) |
| [requirements.txt](requirements.txt) | The list of Python add-ons this program needs. | No |
| [tests/](tests) and [TESTING.md](TESTING.md) | An automatic check and a checklist, for people who change the code ([how](#test-your-changes)). | No |
| `out/` | Appears after your first run. The spoken answers are saved here. Test runs are kept apart, in `out/dry-run`. | No |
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

- **Windows:** open this folder (`047-docs-support-agent`) in File Explorer. Click the address bar at the top, type `powershell` and press **Enter**. A blue or black window opens, already inside this folder.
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

To ask your own questions out loud ([Step 7](#step-7-optional-ask-your-own-question)). You can also type them. **You don't need one for the first run.**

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

This runs the whole program with the sample files and pretend versions of Gnani's services. **Nothing is sent to Gnani**, and you don't need a key for this step. The part that makes it a test is `--dry-run` at the end. The search over the articles is real, so you can see which one each question finds.

**Windows:**

```powershell
python support_agent.py samples/questions --dry-run
```

**Mac:**

```bash
python3 support_agent.py samples/questions --dry-run
```

**You should see** each question (`Q`), the search words, the answer (`A`) and where it came from:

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
Answered 2 of 3 from the docs. Audio in out\dry-run\support
[dry run] 6 request(s), 421 characters, 11.7 s of audio, 5 LLM call(s)
This was a preview: nothing was sent to Gnani and the audio is silent or simulated.
Get your Gnani API key at https://app.gnani.ai/voice , then run the same command without --dry-run.
```

(On a Mac the folder is shown with `/` instead of `\`.) The words Evon "writes" here are made up for the test, so they are marked `(preview)`. The spoken answers are silent. **That's expected.** What matters is that two questions found the right article and the loan question found none.

### Step 5: Run it for real

**Where to type this:** in the same terminal window as Steps 1 to 4. Check the line still starts with `(.venv)`. If you closed the window, open a new terminal in this folder ([how](#3-a-terminal-open-in-this-folder)) and run [Step 1b](#step-1-make-a-private-python-space) first.

**Windows:**

```powershell
python support_agent.py samples/questions
```

**Mac:**

```bash
python3 support_agent.py samples/questions
```

It answers the three sample questions. **You should see** the same layout, with real answers in Hindi. The refund and UPI questions are answered from the right article. The loan question is declined, because no article covers loans. Evon's wording changes a little from run to run.

### Step 6: Listen to the answers

Open the `out` folder inside this folder, then `support`. You'll find:

| File | What it is | What to do with it |
|---|---|---|
| **answer_q1.wav** to **answer_q3.wav** | The spoken answers. | Double-click to play. |
| **answers.json** | The question, answer and source of each. | Open in any text editor. |

Open it from the terminal:

**Windows:**

```powershell
explorer out\support
```

**Mac:**

```bash
open out/support
```

> If the Hindi text looks like strange symbols in Notepad, open the file in VS Code instead. The file itself is fine.

### Step 7 (optional): Ask your own question

**Type it:**

**Windows:**

```powershell
python support_agent.py --ask "मेरा कार्ड खो गया है, क्या करूँ?"
```

**Mac:**

```bash
python3 support_agent.py --ask "मेरा कार्ड खो गया है, क्या करूँ?"
```

That means "I've lost my card, what should I do?"

**Or say it** into your microphone:

**Windows:**

```powershell
python support_agent.py --mic
```

**Mac:**

```bash
python3 support_agent.py --mic
```

### Step 8 (optional): Answer a WhatsApp voice note

This answers the sample Tamil voice note. Nothing is sent to WhatsApp:

**Windows:**

```powershell
python whatsapp.py
```

**Mac:**

```bash
python3 whatsapp.py
```

The reply is saved in `out/whatsapp`, as a voice note and as text with a version in English letters for staff who don't read Tamil. To connect it to a real WhatsApp number, see [Put it on WhatsApp](#put-it-on-whatsapp).

## Make it your own

### Use your own help articles

1. **Make a folder** called `my_docs` inside this folder.
2. **Put your articles in it** as Markdown (`.md`) files. These are plain text files: `#` starts the title and `##` starts each question.
3. **Keep one answer under each `##`.** Each `##` section is searched on its own.

```markdown
# Refunds

## When will I get my refund?

Money paid by UPI comes back within 48 hours.
```

> **Save it as plain text, UTF-8.** Notepad and VS Code do this by default. **In TextEdit (Mac), first choose Format > Make Plain Text**, or the program can't read the file.

Zendesk, Freshdesk and Notion can usually export to Markdown or HTML. Convert HTML to Markdown first.

**Ask a question about your articles:**

**Windows:**

```powershell
python support_agent.py --docs my_docs --ask "your question"
```

**Mac:**

```bash
python3 support_agent.py --docs my_docs --ask "your question"
```

### If it says "I don't know" too often, or answers wrongly

Every section gets a score for how well it matches. Below `1.5`, the agent says it doesn't know.

| What you see | What to add |
|---|---|
| "I don't know" for questions your articles do cover | A lower score, such as `--min-score 1.0` |
| Answers from the wrong article | A higher score, such as `--min-score 2.5` |

### Change the voice

Add `--voice` and a name, for example `--voice Shivani`.

#### The 13 voices

Write the name exactly as shown, with a capital first letter. If you use a name that isn't on this list, the program stops and shows you the list.

| Voice | | Voice | |
|---|---|---|---|
| Avinash | male | Chetana | female |
| Shivani | female | Vasudha | female |
| Lakshmi | female | Harshad | male |
| Kalpana | female | Riyaa | female |
| Shubham | male | Tarika | female |
| Prakash | male | Devansh | male |
| Yashraj | male | | |

You can listen to the voices in the Gnani docs at [docs.gnani.ai](https://docs.gnani.ai). Pick one that is easy to follow on a phone.

## Put it on WhatsApp

This part is for whoever looks after your WhatsApp Business account.

1. **Add these lines to `.env`:** `WHATSAPP_TOKEN`, `WHATSAPP_PHONE_NUMBER_ID`, `WHATSAPP_VERIFY_TOKEN` (any long random text you choose) and `WHATSAPP_APP_SECRET` (in Meta's developer console, under **App settings > Basic**).
2. **Start the program:**

**Windows:**

```powershell
python whatsapp.py --serve --send
```

**Mac:**

```bash
python3 whatsapp.py --serve --send
```

3. **Give port 8795 a public address** with a tunnel such as ngrok, and set that address as the webhook in Meta's developer console.

The program checks Meta's signature on every message and ignores anything WhatsApp didn't send.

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
| `Error: docs folder not found ...` | The folder after `--docs` doesn't exist. | Check its name and that it is inside this folder. |
| `Error: no Markdown (.md) sections found in ...` | The folder has no `.md` files with `##` headings. | See [Use your own help articles](#use-your-own-help-articles). |
| `Error: no spoken questions found at ...` | There is no recording at that path. | Check the name of the file or folder. |
| `Error: give a spoken question or a folder of them, --ask ...` | The command has no question in it. | Add `samples/questions`, `--ask "your question"` or `--mic`. |
| `error: argument --voice: invalid choice: ...` | The voice name is misspelled. | Use a name from [the 13 voices](#the-13-voices), exactly as written. |
| `Error: --serve needs WHATSAPP_VERIFY_TOKEN ...` | The WhatsApp lines are missing from `.env`. | See [Put it on WhatsApp](#put-it-on-whatsapp). |
| `Error: voice note ... not found in ..., and WHATSAPP_TOKEN is not set.` | It is a real voice note, and the program has no token to fetch it with. | Add `WHATSAPP_TOKEN` to `.env`. |
| `Error: microphone input needs the sounddevice package. ...` | One add-on is missing. | Run [Step 1b](#step-1-make-a-private-python-space), then [Step 2](#step-2-install-the-add-ons) again. |
| The microphone hears nothing | The terminal isn't allowed to use the microphone. | **Windows:** open **Settings > Privacy & security > Microphone** and allow desktop apps. **Mac:** open **System Settings > Privacy & Security > Microphone**, turn on Terminal, then close and reopen it. |
| `.env.txt` instead of `.env` (Windows) | Notepad added `.txt` when saving. | Run `ren .env.txt .env` in the terminal. |

## How it works, in one picture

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

Reading it left to right:

1. **Spoken question** is a recording, your microphone or a WhatsApp voice note.
2. **Prisma** turns it into text.
3. **Evon** turns the text into an English search query.
4. **Search your docs** happens on your computer and scores every section.
5. **I don't know** is the answer when nothing scores high enough. Evon isn't asked to write anything.
6. **Evon** writes the answer from the best sections only. If they don't answer the question after all, the agent still says it doesn't know.
7. **Timbre** speaks the answer.

## For developers: how the code works

The program is [support_agent.py](support_agent.py). Everything that talks to Gnani is in [gnani.py](gnani.py).

| Part | What it does |
|---|---|
| `Docs` | Splits the articles at their headings and searches them. |
| `answer()` | The search query, the search, and the grounded answer. Used by both programs. |
| [whatsapp.py](whatsapp.py) | The webhook, the signature check, and voice-note replies. |
| [gnani.py](gnani.py) | The shared client. It paces requests to the plan limit, retries 429 and 5xx responses with backoff, and turns API errors into one-line messages. The same file is in cookbooks 46 to 57: if you fix it in one, copy the fix to the others. |
| `--dry-run` | Built into the client: Prisma, Evon and Timbre are simulated, so the rest of the program runs unchanged. |

### What happens on each run

1. `Docs` splits every Markdown file at its headings and builds a BM25 index (word-overlap scoring that favours rare words).
2. The question is transcribed with `POST /stt/v3` (`model: prisma-v3.0`, `language_code: hi-IN,en-IN`).
3. Evon (`evon-v3.5`) rewrites it as an English search query, which lets Hindi questions find English articles.
4. Sections scoring below `--min-score` are dropped. With none left, the agent says it doesn't know without calling the LLM again.
5. Evon gets the question and the top sections, with instructions to answer only from them, and returns JSON with `found`, `answer` and `source`. If `found` is false, the agent says it doesn't know.
6. Timbre (`timbre-v3.0`) speaks the answer plus the article title. The LLM step runs on Gnani Evon v3.5 with the same key, so one key covers the whole pipeline.
7. `whatsapp.py` reads each audio message in the webhook, downloads it from the Graph API (or uses the local sample), transcribes it with `language_code: indic-auto`, and calls the same `answer` function. The reply is spoken by Timbre as OGG Opus, the format WhatsApp uses for voice notes.

### How Evon is used

- **Model and endpoint.** `evon-v3.5` through the OpenAI-compatible endpoint `https://api.vachana.ai/v1`, with the same `GNANI_API_KEY`. `gnani.LLM` in `gnani.py` wraps it.
- **No thinking pause.** Evon reasons before answering by default, and those tokens count towards `max_tokens`. These calls send `reasoning_effort: "none"` so answers start straight away, which matters for voice.
- **Structured output.** Two calls: a short English search query (plain text), then the answer as JSON with `found`, `answer` and `source`, so the code can refuse to speak anything not grounded in the docs.
- **Low temperature.** Extraction and scoring calls use 0 to 0.2, so the same input gives the same result.
- **Language check.** When the reply has to be in a particular language, `gnani.ensure_language` checks the script and asks Evon once to rewrite if it answered in the wrong one.
- **Where to change the prompt.** Search the script for `llm.chat`; each call's instructions are in its `system` message.

### Ideas for changing it

- **Bigger doc sets.** Swap `Docs.search` for a vector database or Elasticsearch; the rest stays the same.
- **Phone line.** Put it behind cookbook 46's realtime loop so callers can interrupt.
- **Hand off to a person.** When `found` is false, create a ticket or transfer the call instead of only saying so.
- **Answers in the docs' language.** Remove the rewrite step if your docs are in the same language as your callers.

### Before you use it for real

- **Grounding.** Two checks stop made-up answers: a search score threshold, and Evon's `found` flag. Review `answers.json` weekly for wrong "found" answers.
- **Keep docs short.** One question per `##` section gives the cleanest matches and the shortest answers.
- **Personal data.** Questions can contain account details. Mask them before logging (see `pii.py` in cookbook 48).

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
| `questions` | required | a spoken question (WAV) or a folder of them |
| `--ask` | - | type a question instead of speaking it |
| `--mic` | off | ask one question through the microphone |
| `--docs` | `samples/docs` | folder of Markdown help articles |
| `--language` | `hi-IN` | language to answer in |
| `--voice` | `Kalpana` | Timbre voice |
| `--min-score` | `1.5` | search score below which it says it doesn't know |
| `--out` | `out` | output folder |
| `--dry-run` | off | simulate Prisma, Evon and Timbre |

`python support_agent.py --help` prints the same list.

## Privacy

Questions can hold account details, so keep `answers.json` on your own systems and delete it when you're done. Tell people their voice is turned into text by a computer. The sample voices are Timbre 3 voices, not real people. YatraPay is made up.

> **Last tested:** 21 Dec 2026 with `prisma-v3.0`, `evon-v3.5` and `timbre-v3.0` on the sample files, Windows, Python 3.14. The WhatsApp version was tested with the sample note, not with a live WhatsApp number.

## Next steps

Other Gnani cookbooks that build on this one:

- **Realtime voice agent with interruption handling**, to let callers interrupt the answer
- **Insurance policy explainer in Hindi**, to answer from a PDF and quote the clause and page
- **Support ticket router for Indian languages**, to send the questions it can't answer to the right team

## Common questions

- **Does it make up answers?** It answers only from your documentation and says it doesn't know when the docs don't cover the question.
- **Can callers ask in Hindi if my docs are in English?** Yes. Evon turns the question into an English search query, then answers in the caller's language.
- **Do I need a vector database?** No. It uses BM25 search over your Markdown files, which works well for help-centre sized docs.
- **Does it say where the answer came from?** Yes. The spoken answer ends with the article's title, and `answers.json` records the section.
- **Can I type questions instead?** Yes, with `--ask "your question"`.

<details>
<summary><strong>Full script</strong> (the whole of support_agent.py, for reading on the web)</summary>

```python support_agent.py
"""A voice support agent that answers only from your documentation.

A caller asks a question out loud, in Hindi, English or another Indian language.
  1. Gnani Prisma v3.0 transcribes it.
  2. Gnani Evon v3.5 turns it into a short English search query, and your docs are
     searched (BM25, no extra services).
  3. If nothing relevant is found, the agent says it doesn't know and offers a human.
     Otherwise Evon answers from the matching sections only, in the caller's language,
     and names the source briefly.
  4. Gnani Timbre v3.0 speaks the answer.

    python support_agent.py samples/questions --dry-run
    python support_agent.py samples/questions
    python support_agent.py --ask "मेरा कार्ड खो गया है, क्या करूँ?"
    python support_agent.py --mic
"""
from __future__ import annotations

import argparse
import json
import math
import re
from collections import Counter
from pathlib import Path

import gnani

HERE = Path(__file__).resolve().parent
LANG_NAMES = {"hi-IN": "Hindi", "en-IN": "English", "ta-IN": "Tamil", "te-IN": "Telugu", "kn-IN": "Kannada",
              "ml-IN": "Malayalam", "mr-IN": "Marathi", "pa-IN": "Punjabi", "bn-IN": "Bengali", "gu-IN": "Gujarati"}
DONT_KNOW = {"hi-IN": "माफ़ कीजिए, इसकी जानकारी मेरे पास नहीं है। क्या मैं आपको किसी सहायक से जोड़ दूँ?",
             "en-IN": "Sorry, I don't have information on that. Shall I connect you to a person?",
             "ta-IN": "மன்னிக்கவும், இதைப் பற்றிய தகவல் என்னிடம் இல்லை. உங்களை ஒருவருடன் இணைக்கட்டுமா?"}


class Docs:
    """Markdown files split at headings, searched with BM25."""

    def __init__(self, folder: Path):
        if not folder.is_dir():
            raise gnani.GnaniError(f"Error: docs folder not found: {folder}")
        self.chunks = []
        for f in sorted(folder.glob("**/*.md")):
            title, current, body = f.stem, f.stem, []
            for line in f.read_text(encoding="utf-8").splitlines() + ["## end"]:
                m = re.match(r"^(#{1,3})\s+(.+)", line)
                if m:
                    if m.group(1) == "#":
                        title = m.group(2).strip()
                    if "".join(body).strip():
                        self.chunks.append({"source": f"{f.name} > {current}", "title": title, "text": " ".join(body).strip()})
                    current, body = m.group(2).strip(), []
                else:
                    body.append(line.strip())
        if not self.chunks:
            raise gnani.GnaniError(f"Error: no Markdown (.md) sections found in {folder}.")
        self.tokens = [self._tok(c["source"] + " " + c["text"]) for c in self.chunks]
        self.avg = sum(len(t) for t in self.tokens) / len(self.tokens)
        df = Counter(w for t in self.tokens for w in set(t))
        n = len(self.tokens)
        self.idf = {w: math.log(1 + (n - d + 0.5) / (d + 0.5)) for w, d in df.items()}

    @staticmethod
    def _tok(text: str) -> list[str]:
        return [w for w in gnani.normalize(text).split() if len(w) > 1]

    def search(self, query: str, k: int = 3) -> list[tuple[float, dict]]:
        q = self._tok(query)
        scores = []
        for toks, chunk in zip(self.tokens, self.chunks):
            tf = Counter(toks)
            s = sum(self.idf.get(w, 0) * tf[w] * 2.2 / (tf[w] + 1.2 * (0.25 + 0.75 * len(toks) / self.avg)) for w in q)
            scores.append((round(s, 2), chunk))
        return sorted(scores, key=lambda x: -x[0])[:k]


def mock_llm(messages: list[dict]) -> str:
    """Dry run stand-in for Evon: rewrites queries with a word list and answers from the first source."""
    system, user = messages[0]["content"], messages[-1]["content"]
    if "search query" in system:
        words = {"रिफंड": "refund", "refund": "refund", "UPI": "UPI", "दिन": "day limit", "पैसे": "send money", "लोन": "loan",
                 "कार्ड": "card block lost", "KYC": "KYC"}
        return " ".join(v for k, v in words.items() if k in user) or user
    first = user.split("SOURCE 1:")[1].split("\n")[1] if "SOURCE 1:" in user else ""
    return json.dumps({"found": bool(first), "answer": "(preview) " + first[:160], "source": "SOURCE 1"}, ensure_ascii=False)


def answer(question: str, language: str, docs: Docs, llm: gnani.LLM, min_score: float) -> dict:
    query = llm.chat([
        {"role": "system", "content": "Rewrite the customer's question as a short English search query for a help centre. "
                                      "Reply with the search query only."},
        {"role": "user", "content": question}], max_tokens=40, temperature=0).strip()
    hits = [(s, c) for s, c in docs.search(query) if s >= min_score]
    if not hits:
        return {"found": False, "answer": DONT_KNOW.get(language, DONT_KNOW["en-IN"]), "query": query, "source": None}
    context = "\n\n".join(f"SOURCE {i}: {c['source']}\n{c['text']}" for i, (_, c) in enumerate(hits, 1))
    reply = llm.chat_json([
        {"role": "system", "content": (
            "You are a voice support agent and you are an AI. Answer ONLY from the sources given. "
            f"Reply in {LANG_NAMES.get(language, 'the caller')}'s language, in at most two short spoken sentences, "
            "with no lists or markdown. If the sources don't answer the question, set found to false. "
            'Return JSON: {"found": true or false, "answer": "...", "source": "SOURCE n"}')},
        {"role": "user", "content": f"Question: {question}\n\n{context}"}], max_tokens=300, temperature=0.2)
    found = bool(reply.get("found")) and bool(reply.get("answer"))
    if found:
        reply["answer"] = gnani.ensure_language(llm, reply["answer"], language)
    src = None
    m = re.search(r"\d+", str(reply.get("source", "")))
    if found and m and 1 <= int(m.group(0)) <= len(hits):
        src = hits[int(m.group(0)) - 1][1]
    return {"found": found, "answer": reply.get("answer") if found else DONT_KNOW.get(language, DONT_KNOW["en-IN"]),
            "query": query, "source": src["source"] if src else None, "source_title": src["title"] if src else None}


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(description="Voice support agent grounded in your docs: Prisma v3.0 -> Evon v3.5 -> Timbre v3.0.")
    p.add_argument("questions", nargs="?", help="a spoken question (WAV) or a folder of them")
    p.add_argument("--ask", help="type a question instead of speaking it")
    p.add_argument("--mic", action="store_true", help="ask one question through the microphone")
    p.add_argument("--docs", default=str(HERE / "samples" / "docs"), help="folder of Markdown help articles")
    p.add_argument("--language", default="hi-IN", choices=gnani.LANGUAGES, help="language to answer in (default hi-IN)")
    p.add_argument("--voice", default="Kalpana", choices=gnani.ALL_VOICES, help="Timbre voice (default Kalpana)")
    p.add_argument("--min-score", type=float, default=1.5, help="search score below which it says it doesn't know (default 1.5)")
    p.add_argument("--out", default="out", help="output folder (default out)")
    p.add_argument("--dry-run", action="store_true", help="simulate Prisma, Evon and Timbre")
    return p


def main() -> None:
    args = build_parser().parse_args()
    docs = Docs(Path(args.docs))
    client = gnani.Gnani(dry_run=args.dry_run)
    llm = gnani.LLM(dry_run=args.dry_run, usage=client.usage, mock=mock_llm)
    out_dir = Path(args.out) / ("dry-run" if args.dry_run else "") / "support"
    out_dir.mkdir(parents=True, exist_ok=True)
    play = gnani.player() if args.mic else None

    items: list[tuple[str, str]] = []                              # (name, question text)
    if args.ask:
        items.append(("typed", args.ask))
    elif args.mic:
        print("Ask your question, then pause.")
        audio = gnani.record_until_silence(16000)
        items.append(("mic", client.stt(gnani.wav_bytes(audio, 16000), language=f"{args.language},en-IN")["transcript"]))
    elif args.questions:
        src = Path(args.questions)
        files = sorted(src.glob("*.wav")) if src.is_dir() else [src]
        if not files or not files[0].is_file():
            raise gnani.GnaniError(f"Error: no spoken questions found at {src}.")
        for f in files:
            items.append((f.stem, client.stt(f, language=f"{args.language},en-IN").get("transcript", "")))
    else:
        raise gnani.GnaniError("Error: give a spoken question or a folder of them, --ask \"your question\", or --mic.")

    log = []
    for name, question in items:
        if not question.strip():
            print(f"  {name}: (no speech heard)")
            continue
        result = answer(question, args.language, docs, llm, args.min_score)
        spoken = result["answer"]
        if result.get("source_title"):
            spoken += f" ({result['source_title']})"
        audio = client.tts_pcm(spoken, args.voice, args.language, 1.0, 24000)
        gnani.write_wav(out_dir / f"answer_{name}.wav", audio, 24000)
        if play:
            play(audio, 24000)
        print(f"  Q: {question}")
        print(f"     search: {result['query']}")
        print(f"  A: {spoken}")
        print(f"     source: {result.get('source') or 'none (said it does not know)'}")
        log.append({"name": name, "question": question, **result})
    (out_dir / "answers.json").write_text(json.dumps(log, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"Answered {sum(1 for r in log if r['found'])} of {len(log)} from the docs. Audio in {out_dir}")
    gnani.print_usage(client.usage, args.dry_run)


if __name__ == "__main__":
    gnani.run_main(main)
```

</details>
