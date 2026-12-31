# Voice accessibility widget for any website

> **Reading this in VS Code, Notepad or TextEdit?** You're looking at the raw text, full of symbols like `#`, `**`, `|` and `` ``` ``. In **VS Code**, press **Ctrl + Shift + V** (Mac: **Cmd + Shift + V**) to see the formatted page, with real headings, bold text, tables and clickable links. On GitHub the page is formatted automatically.

Add one line to any website and visitors get a Listen button that reads the page aloud in Hindi, Tamil, English and more, and follows spoken commands.

> **See the result first:** the [test run in Step 4](#step-4-do-a-test-run) checks every part without a browser. In [Step 5](#step-5-try-the-demo-page-for-real) you hear a demo page read aloud.

| | |
|---|---|
| **Time needed** | About 15 minutes the first time |
| **Difficulty** | Advanced. No coding needed for the demo. To add it to your site you need basic HTML and a small server |
| **Language of the sample** | An English page, read in Hindi, Tamil or English. See [Which languages does this work with?](#which-languages-does-this-work-with) |
| **What else you need** | A web browser, which you already have. A microphone for spoken commands (optional) |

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

Many people would rather listen than read, or read better in another language. A **widget** is a small tool you add to a web page. This one puts a **Listen** button at the bottom right.

**What visitors can do:**

- **Choose a language:** हिन्दी, தமிழ் or English to begin with.
- **Follow along:** each heading, paragraph and list item lights up as it is read. The Back, Play and Next buttons also work from the keyboard.
- **Speak to it:** press the microphone and say "next", "अगला", "நிறுத்து" (stop) or "go to contact".

**It has two parts:**

| Part | What it does |
|---|---|
| [public/widget.js](public/widget.js) | The button and the reading. Your web page loads this one file. |
| [app.py](app.py) | A small server (a **proxy**) between the page and Gnani. It keeps your API key secret, saves audio so it isn't made twice, limits how often each visitor can ask, and refuses other websites. |

| Step | What happens | Which Gnani service does it |
|---|---|---|
| 1 | If the visitor picked another language, the text is translated. | **Evon**, Gnani's AI writing model |
| 2 | The text is spoken. | **Timbre 3**, Gnani's text-to-speech service |
| 3 | A spoken command becomes text, and the widget follows it. | **Prisma**, Gnani's speech-to-text service |

**Your key never reaches the browser.** Browsers always say which website is asking, so the proxy can refuse the others. A program that isn't a browser can make that up, so the limit on requests is what protects your Gnani account from those.

## Which languages does this work with?

You choose the languages in the line you add to your page (`data-langs`):

| Read in | Code | What to expect |
|---|---|---|
| **Hindi** | `hi-IN` | **Recommended.** Tested with the demo page. |
| Tamil, English | `ta-IN`, `en-IN` | On the demo page's menu. Not separately checked by ear. |
| Others | `te-IN`, `kn-IN`, `ml-IN`, `mr-IN`, `pa-IN`, `bn-IN` or `gu-IN` | Not tested. |

Spoken commands are understood in Hindi, Tamil and English.

**Have a native speaker check the translation** of important pages. Evon does it automatically, and nobody reviews it first.

## What's in this folder

| File | What it is | Do you need to change it? |
|---|---|---|
| [app.py](app.py) | **The program itself**, the proxy server. You run this. | No |
| [public/widget.js](public/widget.js) | **The widget** your web page loads. | No |
| [public/demo.html](public/demo.html) | **The demo page** you see in Step 5. | No |
| [public/sample.wav](public/sample.wav) | A sample spoken command, 2 seconds. A Timbre 3 voice, not a real person. | No |
| [public/sample.ref.txt](public/sample.ref.txt) | The command's words, used by the test run. | No |
| [gnani.py](gnani.py) | **Shared code** the program uses to talk to Prisma, Evon and Timbre. You never run it yourself. | No |
| [.env.example](.env.example) | **A template for your private API key.** You copy it to a file called `.env`. | **Yes, once** ([Step 3](#step-3-add-your-api-key)) |
| [requirements.txt](requirements.txt) | The list of Python add-ons this program needs. | No |
| [tests/](tests) and [TESTING.md](TESTING.md) | An automatic check and a checklist, for people who change the code ([how](#test-your-changes)). | No |
| `out/` | Appears after your first run. Audio that has already been made is kept here, so it isn't made twice. Test runs are kept apart, in `out/dry-run`. | No |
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

- **Windows:** open this folder (`057-accessibility-widget`) in File Explorer. Click the address bar at the top, type `powershell` and press **Enter**. A blue or black window opens, already inside this folder.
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

This runs the whole program with the sample files and pretend versions of Gnani's services. **Nothing is sent to Gnani**, and you don't need a key for this step. The part that makes it a test is `--dry-run` at the end. It starts the proxy, calls it the way the widget does, checks that an unknown website is refused, and stops.

**Windows:**

```powershell
python app.py --simulate --dry-run --no-browser
```

**Mac:**

```bash
python3 app.py --simulate --dry-run --no-browser
```

**You should see** each check and its result:

```text
widget.js: 200, 13033 bytes
  POST /api/tts 200
Listen in Hindi: 200, 78396 bytes of MP3
Spoken command: "अगला section पढ़ो" (agalaa section padho) -> action: next
  POST /api/tts 403
Request from a website not on the list: 403 (blocked, as expected)
  command check: 'अगला'                 -> {'action': 'next', 'target': None}
  command check: 'நிறுத்து'             -> {'action': 'stop', 'target': None}
  command check: 'go to contact'        -> {'action': 'goto', 'target': 'contact'}
  command check: 'tamil mein padho'     -> {'action': 'language', 'target': 'ta-IN'}
[dry run] 2 request(s), 69 characters, 2.3 s of audio, 1 LLM call(s)
This was a preview: nothing was sent to Gnani and the audio is silent or simulated.
Get your Gnani API key at https://app.gnani.ai/voice , then run the same command without --dry-run.
```

(On a Mac the folder is shown with `/` instead of `\`.) `200` means the request worked. The one `403` is right: it is the unknown website being refused.

### Step 5: Try the demo page for real

**Where to type this:** in the same terminal window as Steps 1 to 4. Check the line still starts with `(.venv)`. If you closed the window, open a new terminal in this folder ([how](#3-a-terminal-open-in-this-folder)) and run [Step 1b](#step-1-make-a-private-python-space) first.

**Windows:**

```powershell
python app.py
```

**Mac:**

```bash
python3 app.py
```

A demo page opens in your browser, at `http://localhost:8790`. Keep the terminal open while you use it.

1. **Click Listen** at the bottom right.
2. **Pick हिन्दी.** The page is read aloud in Hindi, one section at a time.
3. **Press the microphone** and say "next" or "अगला". Your browser asks to use the microphone the first time.
4. **Press Ctrl + C** in the terminal to stop.

The first section takes a moment, because it is translated and spoken for the first time. After that it is saved.

**To check it without a browser**, this runs the same checks as Step 4 with the real services:

**Windows:**

```powershell
python app.py --simulate --no-browser
```

**Mac:**

```bash
python3 app.py --simulate --no-browser
```

### Step 6: Add it to your website

**This step is optional**, and it is for whoever looks after your website. The demo works without it.

Your visitors' browsers need to reach the proxy at an `https://` address. `app.py` only answers programs on its own computer, so you put a **web server** in front of it: the web server takes the visitors' requests, handles the `https://` part, and passes them on. These steps use [Caddy](https://caddyserver.com), which is free and gets the HTTPS certificate by itself.

**You need** a small rented Linux server (any provider's cheapest one will do), and a web address you can point at it, such as `widget.your-site.com`. If someone else looks after your website, give them this section. We have tested the proxy settings on one computer, but **not** this full setup on a public server.

1. **Point the address at the server.** Where you manage your domain, add an **A record** named `widget` with your server's IP address. In the server's firewall, open ports **80** and **443**. Leave 8790 closed.

2. **On the server**, copy this folder over and do Steps 1 to 5 there (use the **Mac** boxes). Then start the proxy, allowing your site's address:

```bash
python3 app.py --allowed-origins https://www.your-site.com --behind-proxy --no-browser
```

`--behind-proxy` counts each visitor separately. Without it, everyone comes through the web server and shares one limit, so some are refused on a busy page. **Use it only behind a web server**, as here.

3. **In a second terminal on the server**, [install Caddy](https://caddyserver.com/docs/install) and start it with your own address:

```bash
sudo caddy reverse-proxy --from widget.your-site.com --to 127.0.0.1:8790
```

4. **Check it:** open `https://widget.your-site.com/widget.js` on your phone. You should see code, not an error. Both programs stop when you close their terminals; to keep them running, set them up as services (Caddy's [guide](https://caddyserver.com/docs/running) shows how).

5. Add this line to your pages, just before `</body>`, with your proxy's address:

```html
<script src="https://widget.your-site.com/widget.js" data-langs="hi-IN,ta-IN,en-IN" defer></script>
```

6. Options on the script tag: `data-langs` (which languages, in order), `data-root` (which part of the page to read, for example `#content`). Add `data-gnani-skip` to anything that shouldn't be read.

Keep `--rate-limit` on, and list only your own domains in `--allowed-origins`, exactly as they appear in the browser: `https://your-site.com` and `https://www.your-site.com` are different, so list both (with a comma between) if you use both.

## Make it your own

### Choose what is read, and in which languages

These go on the line you add to your page ([Step 6](#step-6-add-it-to-your-website)):

| Setting | What it does | Example |
|---|---|---|
| `data-langs` | The languages on the button, in order. | `data-langs="hi-IN,en-IN"` |
| `data-root` | Reads only one part of the page. | `data-root="#content"` |
| `data-gnani-skip` | Add it to anything that shouldn't be read. | `<div data-gnani-skip>` |

### Read the page without translating

If your site already has a page in each language, turn translation off. Evon isn't used:

**Windows:**

```powershell
python app.py --no-translate
```

**Mac:**

```bash
python3 app.py --no-translate
```

### Change the commands or the look

- **More commands:** add words to `COMMANDS` in [app.py](app.py), for example Marathi for "next".
- **Your colours and button text:** change the `<style>` block in [public/widget.js](public/widget.js).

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
| The widget says it can't read the page, and the terminal shows `403` | Your site's address isn't in `--allowed-origins` exactly as the browser shows it. | Correct it and start the program again. `https://your-site.com` and `https://www.your-site.com` are different. |
| Visitors are refused, and the terminal shows `429` | There were more requests in a minute than `--rate-limit` allows. | If the program is behind a web server, check that you started it with `--behind-proxy`. |
| `Error: port 8790 is busy. ...` | Another program, or an earlier run, is using that address. | Close it, or add `--port 8791`. |
| The microphone button does nothing | The browser blocked the microphone, or the page isn't on `https://`. | Allow the microphone for the page. Browsers only allow it on `https://` pages and on `localhost`. |
| `.env.txt` instead of `.env` (Windows) | Notepad added `.txt` when saving. | Run `ren .env.txt .env` in the terminal. |

## How it works, in one picture

```mermaid
flowchart LR
    V[Visitor's browser<br/>your page + widget.js] -- section text --> PX[app.py proxy<br/>key, cache, limits,<br/>allowed websites]
    PX -- page in another language? --> EV[Gnani Evon v3.5<br/>translate]
    EV --> TB[Gnani Timbre v3.0]
    PX --> TB
    TB -- MP3 --> V
    V -- spoken command WAV --> PX
    PX --> P[Gnani Prisma v3.0]
    P -- next / stop / go to --> V
```

Following one section of the page:

1. **Visitor's browser** sends the text of a section to the proxy.
2. **app.py proxy** checks the website and the limit, and looks for saved audio.
3. **Evon** translates, if the page is in another language.
4. **Timbre** speaks it, and the browser plays the MP3.
5. **Prisma** turns a spoken command into text, and the proxy tells the widget what to do: next, stop or go to a heading.

The same thing in time order:

```mermaid
sequenceDiagram
    participant Visitor
    participant Widget as widget.js
    participant Proxy as app.py
    participant Gnani as Gnani models
    Visitor->>Widget: Listen, हिन्दी
    Widget->>Proxy: POST /api/tts (section 1, hi-IN, page en)
    Proxy->>Gnani: Evon translate, then Timbre speak
    Gnani-->>Proxy: MP3
    Proxy-->>Widget: MP3 (cached for next visitor)
    Widget->>Visitor: plays, highlights section 1
    Visitor->>Widget: mic: "अगला"
    Widget->>Proxy: POST /api/command (WAV)
    Proxy->>Gnani: Prisma transcribe
    Proxy-->>Widget: action: next
```

## For developers: how the code works

The program is [app.py](app.py). Everything that talks to Gnani is in [gnani.py](gnani.py).

| Part | What it does |
|---|---|
| `Proxy` | Makes and saves the audio, translates, and counts each visitor's requests. |
| `make_handler()` | The web addresses: `/widget.js`, `/api/tts` and `/api/command`. |
| `match_command()` | Turns words into an action. |
| `simulate()` | The self-test. |
| [public/widget.js](public/widget.js) | Finds the readable parts of the page, plays them and highlights them. |
| [gnani.py](gnani.py) | The shared client. It paces requests to the plan limit, retries 429 and 5xx responses with backoff, and turns API errors into one-line messages. The same file is in cookbooks 46 to 57: if you fix it in one, copy the fix to the others. |
| `--dry-run` | Built into the client: Prisma, Evon and Timbre are simulated, so the rest of the program runs unchanged. |

### What happens on each run

1. `widget.js` finds the readable elements (headings, paragraphs, list items) inside `main`, `article` or `data-root`, skipping navigation, footers and `data-gnani-skip`. Its buttons live in a shadow root so the site's CSS can't break them.
2. For each section it POSTs `{text, lang, page_lang}` to `/api/tts` and plays the MP3, prefetching the next section so there is no gap.
3. `app.py` checks the request doesn't come from another website (the `Origin` header browsers send) and is within the per-visitor rate limit. If the chosen language differs from the page's, Evon (`evon-v3.5`) translates the text and `gnani.ensure_language` checks the script. Timbre (`timbre-v3.0`, MP3) speaks it, and the result is cached by text and language.
4. The mic button records 3 seconds as 16 kHz WAV in the browser and POSTs it to `/api/command`. Prisma (`prisma-v3.0`, `language_code: hi-IN,ta-IN,en-IN`) transcribes it, and `match_command` maps it to next, previous, stop, read, top, a language, or "go to" a heading.

### How Evon is used

- **Model and endpoint.** `evon-v3.5` through the OpenAI-compatible endpoint `https://api.vachana.ai/v1`, with the same `GNANI_API_KEY`. `gnani.LLM` in `gnani.py` wraps it.
- **No thinking pause.** Evon reasons before answering by default, and those tokens count towards `max_tokens`. These calls send `reasoning_effort: "none"` so answers start straight away, which matters for voice.
- **Structured output.** Evon only translates page text when the visitor picks a language different from the page's; results are cached so each section is translated once.
- **Low temperature.** Extraction and scoring calls use 0 to 0.2, so the same input gives the same result.
- **Language check.** When the reply has to be in a particular language, `gnani.ensure_language` checks the script and asks Evon once to rewrite if it answered in the wrong one.
- **Where to change the prompt.** Search the script for `llm.chat`; each call's instructions are in its `system` message.

### Ideas for changing it

- **More commands.** Add phrases to `COMMANDS` in `app.py` (for example Marathi or Bengali words for next and stop).
- **Your brand.** Change colours in the widget's `<style>` block, or the button label.
- **Pre-render popular pages.** Call `/api/tts` for each section of your top pages after publishing, so the first visitor gets cached audio.
- **No translation.** Add `--no-translate` to read pages as they are, for sites that already publish each language.

### Before you use it for real

- **Key safety.** The key stays in `.env` on the proxy. The widget only knows the proxy's address.
- **Visitor addresses.** With `--behind-proxy`, the rate limit uses the last address in `X-Forwarded-For`, the one your web server added. Without it the header is ignored, because a visitor could write anything there. If you have two servers in front (a CDN and Caddy, say), the last address is the CDN's: set Caddy's `trusted_proxies` so it passes on the visitor's.
- **Not only browsers.** Requests without an `Origin` are refused, but a script can send any `Origin` it likes. The rate limit still applies to it.
- **Abuse limits.** `--allowed-origins`, `--rate-limit`, a 1,500-character limit per section and a 2 MB limit per command protect your Gnani account.
- **Accessibility.** Buttons are real buttons with labels, focus is visible, status changes are announced (`aria-live`), and the highlight scrolls the section into view.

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
| `--port` | `8790` | port to listen on |
| `--allowed-origins` | the demo page, on the port you chose | comma-separated websites allowed to use this proxy |
| `--rate-limit` | `60` | requests per minute per visitor |
| `--behind-proxy` | off | a web server such as Caddy passes requests on to this one: count each visitor by the address it adds |
| `--no-translate` | `True` | read the page as it is, without translating |
| `--simulate` | off | run a self-test without a browser or microphone, then stop |
| `--no-browser` | off | don't open the demo page automatically |
| `--out` | `out` | folder for the audio cache |
| `--dry-run` | off | silent audio and simulated answers |

`python app.py --help` prints the same list.

## Privacy

The text of your page goes to Gnani, and so does a visitor's voice while they use the microphone. Say so in your privacy notice, and don't add the widget to pages that show personal details, such as an account page. The sample voices are Timbre 3 voices, not real people.

> **Last tested:** 21 Dec 2026 with `timbre-v3.0`, `prisma-v3.0` and `evon-v3.5` on the sample files, Windows, Python 3.14. The widget was checked in a browser on one computer. The full public-server setup in Step 6 was not tested.

## Next steps

Other Gnani cookbooks that build on this one:

- **Listen-to-article for publishers**, to make the audio in advance and add a player
- **Low-latency narration server**, for reading aloud with almost no wait
- **Bilingual read-along storybook**, for a page that lights up each word

## Common questions

- **Does the API key go to the browser?** No. The widget talks to the proxy, and only the proxy has the key.
- **Can an English page be read in Hindi or Tamil?** Yes. Evon translates each section once and the audio is cached.
- **Which spoken commands work?** Next, back, stop, read, top, a language name, and "go to" a heading, in Hindi, Tamil, English and more.
- **Do I need to change my website's code?** Only add one script tag. Mark parts to skip with `data-gnani-skip`.
- **Does the mic work on any site?** Browsers allow the microphone only on HTTPS pages (and localhost).

<details>
<summary><strong>Full script</strong> (the whole of app.py, for reading on the web)</summary>

```python app.py
"""Proxy server for the drop-in voice accessibility widget (public/widget.js).

Any website can add one <script> tag and get a "Listen in हिन्दी / தமிழ் / English" button
and spoken navigation. The browser never sees your API key: the widget talks to this small
server, and this server talks to Gnani.

  POST /api/tts       {text, lang, page_lang} -> MP3, spoken by Gnani Timbre v3.0.
                      If the page is in another language, Gnani Evon v3.5 translates it first.
  POST /api/command   WAV of a spoken command -> {transcript, romanised, action, target},
                      heard by Gnani Prisma v3.0 ("next", "अगला", "நிறுத்து", "go to contact")
  GET  /widget.js     the widget;  GET /  a demo page to try it on

Your key is asked for once, on the first real run, and saved in .env.

    python app.py --simulate --dry-run    # free self-test, no browser or microphone needed
    python app.py                         # start the server, open http://localhost:8790
    python app.py --allowed-origins https://www.example.com --behind-proxy    # on a public server, see Step 6
"""
from __future__ import annotations

import argparse
import json
import re
import threading
import time
import webbrowser
from collections import defaultdict
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

import gnani

HERE = Path(__file__).resolve().parent
PUBLIC = HERE / "public"
MAX_TEXT = 1500
MAX_AUDIO_BYTES = 2_000_000
LANG_NAMES = {"hi-IN": "Hindi", "en-IN": "English", "ta-IN": "Tamil", "te-IN": "Telugu", "kn-IN": "Kannada",
              "ml-IN": "Malayalam", "mr-IN": "Marathi", "pa-IN": "Punjabi", "bn-IN": "Bengali", "gu-IN": "Gujarati"}
VOICE_FOR = {"en-IN": "Tarika"}                         # every other language uses Shivani

# Spoken commands. Matching is on normalised words, so punctuation and case don't matter.
COMMANDS = [
    ("next", ["next", "next section", "aage", "agla", "अगला", "आगे", "अगला सेक्शन", "அடுத்து", "அடுத்தது", "ಮುಂದೆ", "ముందుకు"]),
    ("previous", ["previous", "back", "go back", "pichla", "पिछला", "पीछे", "முந்தைய", "பின்னால்", "ಹಿಂದೆ", "వెనుకకు"]),
    ("stop", ["stop", "pause", "ruko", "रुको", "बंद करो", "रुकिए", "நிறுத்து", "நிறுத்துங்கள்", "ನಿಲ್ಲಿಸು", "ఆపు"]),
    ("read", ["read", "start", "play", "padho", "पढ़ो", "सुनाओ", "शुरू", "படி", "படிங்க", "ಓದು", "చదువు"]),
    ("top", ["top", "start again", "beginning", "ऊपर", "शुरू से", "மேலே", "ಮೇಲೆ", "పైకి"]),
]
GOTO = [r"^go to (.+)$", r"^(.+) (?:पर|पे) जाओ$", r"^(.+?) (?:par|pe) jao$", r"^(.+)க்கு போ$"]
LANG_WORDS = {"hindi": "hi-IN", "हिंदी": "hi-IN", "हिन्दी": "hi-IN", "tamil": "ta-IN", "தமிழ்": "ta-IN",
              "english": "en-IN", "अंग्रेज़ी": "en-IN", "kannada": "kn-IN", "ಕನ್ನಡ": "kn-IN"}


def match_command(text: str) -> dict:
    t = gnani.normalize(text)
    for lang_word, code in LANG_WORDS.items():
        if gnani.normalize(lang_word) in t.split():
            return {"action": "language", "target": code}
    for pattern in GOTO:
        m = re.match(pattern, t)
        if m:
            return {"action": "goto", "target": m.group(1).strip()}
    best, best_score = None, 0.0
    for action, phrases in COMMANDS:
        for p in phrases:
            score = gnani.fuzzy_find(t, p) if len(t.split()) <= 4 else 0.0
            if score > best_score:
                best, best_score = action, score
    return {"action": best if best_score >= 0.8 else "unknown", "target": None}


class Proxy:
    def __init__(self, args):
        self.args = args
        self.client = gnani.Gnani(dry_run=args.dry_run, min_interval=0.3)   # asks for the key once if needed
        self.llm = gnani.LLM(dry_run=args.dry_run, usage=self.client.usage,
                             mock=lambda m: "(preview translation) " + m[-1]["content"][:200])
        self.cache_dir = Path(args.out) / ("dry-run" if args.dry_run else "") / "tts-cache"
        self.cache_dir.mkdir(parents=True, exist_ok=True)
        self.hits: dict[str, list[float]] = defaultdict(list)
        self.lock = threading.Lock()

    def allowed(self, origin: str | None) -> bool:
        return origin in self.args.allowed_origins  # a browser always names the website on these requests

    def visitor(self, address: str, forwarded: str | None) -> str:
        """Who is asking, for the rate limit. Behind a web server every request comes from that server's address, so with
        --behind-proxy use the last address in X-Forwarded-For: the one the web server added. Earlier ones can be made up."""
        last = (forwarded or "").split(",")[-1].strip()
        return last if self.args.behind_proxy and last else address

    def rate_ok(self, ip: str) -> bool:
        now = time.time()
        with self.lock:
            for old in [k for k, times in self.hits.items() if now - times[-1] >= 60]:  # visitors who have left
                del self.hits[old]
            recent = [t for t in self.hits[ip] if now - t < 60]
            recent.append(now)
            self.hits[ip] = recent
            return len(recent) <= self.args.rate_limit

    def tts(self, body: dict) -> bytes:
        text = str(body.get("text", "")).strip()[:MAX_TEXT]
        lang = body.get("lang") if body.get("lang") in gnani.LANGUAGES else "hi-IN"
        page_lang = str(body.get("page_lang", "en")).lower()
        if not text:
            raise ValueError("no text")
        key = gnani.file_hash(text, lang, page_lang, gnani.TIMBRE_MODEL)
        cached = self.cache_dir / f"{key}.mp3"
        if cached.is_file():
            return cached.read_bytes()
        if not lang.lower().startswith(page_lang[:2]) and self.args.translate:
            text = self.llm.chat([
                {"role": "system", "content": f"Translate this web page text into simple, natural spoken {LANG_NAMES[lang]}. "
                                              "Keep names, numbers and phone numbers. Reply with the translation only."},
                {"role": "user", "content": text}], max_tokens=900, temperature=0.2)
            text = gnani.ensure_language(self.llm, text, lang)
        audio = self.client.tts(text, VOICE_FOR.get(lang, "Shivani"), lang, 1.0, "mp3", 24000)
        cached.write_bytes(audio)
        return audio

    def command(self, wav: bytes, mock: str | None = None) -> dict:
        result = self.client.stt(wav, filename="command.wav", language="hi-IN,ta-IN,en-IN", fmt="transcribe", mock_text=mock)
        text = (result.get("transcript") or "").strip()
        return {"transcript": text, "romanised": gnani.romanise(text), "language": result.get("detected_language_code"),
                **match_command(text)}


def make_handler(proxy: Proxy):
    class Handler(BaseHTTPRequestHandler):
        def log_message(self, fmt, *a):
            if self.path.startswith("/api/"):
                print(f"  {self.command} {self.path} {a[1] if len(a) > 1 else ''}")

        def cors(self):
            origin = self.headers.get("Origin")
            if origin and proxy.allowed(origin):
                self.send_header("Access-Control-Allow-Origin", origin)
                self.send_header("Vary", "Origin")
                self.send_header("Access-Control-Allow-Headers", "Content-Type")
                self.send_header("Access-Control-Allow-Methods", "POST, GET, OPTIONS")

        def reply(self, code, body: bytes, ctype: str):
            self.send_response(code)
            self.send_header("Content-Type", ctype)
            self.send_header("Content-Length", str(len(body)))
            self.cors()
            self.end_headers()
            self.wfile.write(body)

        def error(self, code, message):
            self.reply(code, json.dumps({"error": message}).encode(), "application/json")

        def do_OPTIONS(self):
            self.send_response(204 if proxy.allowed(self.headers.get("Origin")) else 403)
            self.cors()
            self.end_headers()

        def do_GET(self):
            files = {"/": ("demo.html", "text/html; charset=utf-8"), "/widget.js": ("widget.js", "application/javascript; charset=utf-8")}
            if self.path.split("?")[0] not in files:
                return self.error(404, "not found")
            name, ctype = files[self.path.split("?")[0]]
            self.reply(200, (PUBLIC / name).read_bytes(), ctype)

        def do_POST(self):
            if not proxy.allowed(self.headers.get("Origin")):
                return self.error(403, "this website is not on the allowed list (--allowed-origins)")
            forwarded = ",".join(self.headers.get_all("X-Forwarded-For") or [])
            if not proxy.rate_ok(proxy.visitor(self.client_address[0], forwarded)):
                return self.error(429, "too many requests; wait a minute")
            size = int(self.headers.get("Content-Length") or 0)
            if size > MAX_AUDIO_BYTES:
                return self.error(413, "request too large")
            body = self.rfile.read(size)
            try:
                if self.path == "/api/tts":
                    return self.reply(200, proxy.tts(json.loads(body or b"{}")), "audio/mpeg")
                if self.path == "/api/command":
                    return self.reply(200, json.dumps(proxy.command(body), ensure_ascii=False).encode(), "application/json")
                return self.error(404, "not found")
            except gnani.GnaniError as exc:
                return self.error(502, str(exc))
            except (ValueError, json.JSONDecodeError) as exc:
                return self.error(400, str(exc))
    return Handler


class Server(ThreadingHTTPServer):
    request_queue_size = 128  # the usual 5 is too few when many visitors press Listen at the same moment


def simulate(proxy: Proxy, port: int) -> None:
    """Self-test without a browser or microphone: call the server like the widget would."""
    import requests
    base = f"http://127.0.0.1:{port}"
    origin = proxy.args.allowed_origins[0]
    js = requests.get(base + "/widget.js", timeout=10)
    print(f"widget.js: {js.status_code}, {len(js.content)} bytes")
    text = "Heavy rain can slow buses and close some roads."
    r = requests.post(base + "/api/tts", json={"text": text, "lang": "hi-IN", "page_lang": "en"}, headers={"Origin": origin}, timeout=120)
    print(f"Listen in Hindi: {r.status_code}, {len(r.content)} bytes of MP3")
    sample = PUBLIC / "sample.wav"
    cmd = proxy.command(sample.read_bytes(), mock=gnani.ref_text_for(sample))
    print(f"Spoken command: \"{cmd['transcript']}\" ({cmd['romanised']}) -> action: {cmd['action']}")
    blocked = requests.post(base + "/api/tts", json={"text": "x", "lang": "hi-IN"}, headers={"Origin": "https://not-allowed.example"}, timeout=10)
    print(f"Request from a website not on the list: {blocked.status_code} (blocked, as expected)")
    for phrase in ["अगला", "நிறுத்து", "go to contact", "tamil mein padho"]:
        print(f"  command check: {phrase!r:22} -> {match_command(phrase)}")


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(description="Proxy for the Gnani voice accessibility widget (Timbre v3.0, Prisma v3.0, Evon v3.5).")
    p.add_argument("--port", type=int, default=8790, help="port to listen on (default 8790)")
    p.add_argument("--allowed-origins",
                   help="comma-separated websites allowed to use this proxy (default: the local demo page, on the port you chose)")
    p.add_argument("--rate-limit", type=int, default=60, help="requests per minute per visitor (default 60)")
    p.add_argument("--behind-proxy", action="store_true",
                   help="a web server such as Caddy passes requests on to this one: count each visitor by the address it adds")
    p.add_argument("--no-translate", dest="translate", action="store_false", help="read the page as it is, without translating")
    p.add_argument("--simulate", action="store_true", help="run a self-test without a browser or microphone, then stop")
    p.add_argument("--no-browser", action="store_true", help="don't open the demo page automatically")
    p.add_argument("--out", default="out", help="folder for the audio cache (default out)")
    p.add_argument("--dry-run", action="store_true", help="silent audio and simulated answers")
    return p


def main() -> None:
    args = build_parser().parse_args()
    if args.allowed_origins is None:  # the demo page itself, on whichever port it was started
        args.allowed_origins = f"http://localhost:{args.port},http://127.0.0.1:{args.port}"
    args.allowed_origins = [o.strip().rstrip("/") for o in args.allowed_origins.split(",") if o.strip()]
    proxy = Proxy(args)
    try:
        server = Server(("127.0.0.1", args.port), make_handler(proxy))
    except OSError:
        raise gnani.GnaniError(f"Error: port {args.port} is busy. Close the other program or use --port {args.port + 1}.") from None
    threading.Thread(target=server.serve_forever, daemon=True).start()
    if args.simulate:
        simulate(proxy, args.port)
        server.shutdown()
        gnani.print_usage(proxy.client.usage, args.dry_run)
        return
    url = f"http://localhost:{args.port}/"
    print(f"Widget proxy running. Open {url} and click Listen. Press Ctrl+C to stop.")
    print(f"To add it to your own site:  <script src=\"{url}widget.js\" data-langs=\"hi-IN,ta-IN,en-IN\" defer></script>")
    if not args.no_browser:
        webbrowser.open(url)
    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        server.shutdown()
        print("Stopped.")
        gnani.print_usage(proxy.client.usage, args.dry_run)


if __name__ == "__main__":
    gnani.run_main(main)
```

</details>
