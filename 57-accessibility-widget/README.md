# 57 · Drop-in voice accessibility widget for any website

Add one script tag to any website and visitors get a Listen button that reads the page aloud in Hindi, Tamil, English and more, plus spoken navigation commands. Built on Gnani Timbre v3.0 and Gnani Prisma v3.0, with Gnani Evon v3.5 translating when needed.

| | |
|---|---|
| Models | Gnani Timbre v3.0, Gnani Prisma v3.0 and Gnani Evon v3.5 (translation) |
| You need | No coding to run the demo. Basic HTML to add it to your site. |
| Time | 10 minutes |

> **You'll need a Gnani API key.** Get it at [app.gnani.ai/voice](https://app.gnani.ai/voice?utm_source=github&utm_medium=cookbook&utm_campaign=gnani-cookbooks&utm_content=57-accessibility-widget). New accounts get free credits, and Step 1 shows you how.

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
- [Step 6: Add it to your website](#step-6-add-it-to-your-website)
- [Troubleshooting](#troubleshooting)
- [For developers](#for-developers)
- [Testing](#testing)
- [FAQ](#faq)

## What you get

Many people would rather listen than read, or read better in another language. This widget gives any website:

- **A Listen button** (bottom right) with language choices: हिन्दी, தமிழ், English by default.
- **Section-by-section reading**: headings, paragraphs and list items, each highlighted while it is read, with Back, Play and Next buttons that work from the keyboard.
- **Translation when needed**: an English page can be read in Hindi or Tamil; Evon translates each section once and it is cached.
- **Spoken commands**: press the mic and say "next", "अगला", "நிறுத்து", "go to contact" or "Tamil mein padho".

It is one file (`public/widget.js`, no dependencies) plus this small proxy server (`app.py`) that holds your API key, caches audio, limits requests per visitor, and refuses other websites that try to use your widget. Your key is never in the browser. (Browsers always say which website is asking, and requests that don't say are refused. A program that isn't a browser can make it up, so the request limit is what protects your Gnani account from those.)

## How it fits together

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

What happens, step by step:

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

## Before you start

- A computer with Windows 10 or later, or macOS 12 or later.
- Your own Gnani API key (see Step 1).

## Step 1: Get your Gnani API key

Everything this cookbook makes comes from Gnani's models, so you need your own key. It takes about two minutes, and new accounts get free credits.

1. Open [app.gnani.ai/voice](https://app.gnani.ai/voice?utm_source=github&utm_medium=cookbook&utm_campaign=gnani-cookbooks&utm_content=57-accessibility-widget) and sign up.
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

**3.2 Find this cookbook's folder.** Inside the unzipped folder, find the folder named `57-accessibility-widget`.

**3.3 Open a terminal inside it.**

- **Windows:** open the `57-accessibility-widget` folder in File Explorer. Click the address bar at the top, type `cmd` and press **Enter**. A Command Prompt opens, already inside the folder.
- **Mac:** open **Terminal** (press Cmd+Space, type Terminal, press Enter). Type `cd` followed by a space, but don't press Enter yet. Drag the `57-accessibility-widget` folder from Finder into the Terminal window, then press **Enter**.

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

**4.4 Run the preview.** It goes through every step with the sample files but sends nothing to Gnani, so it needs no key. It starts the proxy, calls it the way the widget does (with the sample spoken command), checks an unknown website is blocked, and stops.

**Windows**

```bat
python app.py --simulate --dry-run --no-browser
```

**Mac**

```bash
python3 app.py --simulate --dry-run --no-browser
```

You should see something like this (numbers can differ slightly):

```text
widget.js: 200, 11363 bytes
  POST /api/tts 200
Listen in Hindi: 200, 78396 bytes of MP3
Spoken command: "अगला section पढ़ो" (agalaa section padho) -> action: next
  POST /api/tts 403
Request from a website not on the list: 403 (blocked, as expected)
  command check: 'अगला'                 -> {'action': 'next', 'target': None}
  command check: 'நிறுத்து'             -> {'action': 'stop', 'target': None}
  command check: 'go to contact'        -> {'action': 'goto', 'target': 'contact'}
  command check: 'tamil mein padho'     -> {'action': 'language', 'target': 'ta-IN'}
[dry run] 2 request(s), 69 characters, 3.5 s of audio, 1 LLM call(s)
This was a preview: nothing was sent to Gnani and the audio is silent or simulated.
Get your Gnani API key at https://app.gnani.ai/voice?utm_source=github&utm_medium=cookbook&utm_campaign=gnani-cookbooks&utm_content=57-accessibility-widget , then run the same command without --dry-run.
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

It starts the proxy and opens the demo page at http://localhost:8790. Click **Listen** at the bottom right, pick हिन्दी, and the page is read aloud in Hindi, section by section. Press the mic button and say "next" or "अगला". Press Ctrl+C in the terminal to stop.

To check it without a browser: `python app.py --simulate --no-browser`.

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

## Step 6: Add it to your website

On a Mac, type `python3` wherever this section says `python`.

Your visitors' browsers need to reach the proxy at an `https://` address. `app.py` only answers programs on its own computer, so you put a **web server** in front of it: the web server takes the visitors' requests, handles the `https://` part, and passes them on. These steps use [Caddy](https://caddyserver.com), which is free and gets the HTTPS certificate by itself.

**You need** a small rented Linux server (any provider's cheapest one will do), and a web address you can point at it, such as `widget.your-site.com`. If someone else looks after your website, give them this section. We have tested the proxy settings on one computer, but **not** this full setup on a public server.

1. **Point the address at the server.** Where you manage your domain, add an **A record** named `widget` with your server's IP address. In the server's firewall, open ports **80** and **443**. Leave 8790 closed.

2. **On the server**, copy this folder over and do Steps 4 and 5 there, so the key is saved. Then start the proxy, allowing your site's address:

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
| The widget says it can't read the page, and the terminal shows `403` | Your site's address isn't in `--allowed-origins` exactly as the browser shows it. Fix it and restart the proxy. |
| Visitors are refused and the terminal shows `429` | More than `--rate-limit` requests in a minute. If the proxy is behind a web server, check you started it with `--behind-proxy`. |
| `Error: port ... is busy` | Another program uses that port. Close it, or add `--port 8791`. |
| `Error: GNANI_API_KEY is not set` | Do Step 1 to get a key, then run the command again and paste it when asked. |
| `Error: the Gnani API returned 401` | The key is wrong or was deleted. Copy it again from app.gnani.ai into `.env`. |
| `Error: the Gnani API returned 403` | The message says which: the key is no longer active (copy a fresh one from app.gnani.ai into `.env`), or it has no access to this service (ask Gnani to turn it on). If neither helps, check your credits there. |
| `Error: the Gnani API returned 429` | Too many requests at once. The script already retries; wait a minute and run it again. |
| `Error: could not reach the Gnani API` | Check your internet connection, VPN or office proxy, then run it again. |

## For developers

### How it works

1. `widget.js` finds the readable elements (headings, paragraphs, list items) inside `main`, `article` or `data-root`, skipping navigation, footers and `data-gnani-skip`. Its buttons live in a shadow root so the site's CSS can't break them.
2. For each section it POSTs `{text, lang, page_lang}` to `/api/tts` and plays the MP3, prefetching the next section so there is no gap.
3. `app.py` checks the request doesn't come from another website (the `Origin` header browsers send) and is within the per-visitor rate limit. If the chosen language differs from the page's, Evon (`evon-v3.5`) translates the text and `gnani.ensure_language` checks the script. Timbre (`timbre-v3.0`, MP3) speaks it, and the result is cached by text and language.
4. The mic button records 3 seconds as 16 kHz WAV in the browser and POSTs it to `/api/command`. Prisma (`prisma-v3.0`, `language_code: hi-IN,ta-IN,en-IN`) transcribes it, and `match_command` maps it to next, previous, stop, read, top, a language, or "go to" a heading.

### Options

Run `python app.py --help` for the same list.

| Option | Default | What it does |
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

### How Gnani Evon v3.5 is used here

- **Model and endpoint.** `evon-v3.5` through the OpenAI-compatible endpoint `https://api.vachana.ai/v1`, with the same `GNANI_API_KEY`. `gnani.LLM` in `gnani.py` wraps it.
- **No thinking pause.** Evon reasons before answering by default, and those tokens count towards `max_tokens`. These calls send `reasoning_effort: "none"` so answers start straight away, which matters for voice.
- **Structured output.** Evon only translates page text when the visitor picks a language different from the page's; results are cached so each section is translated once.
- **Low temperature.** Extraction and scoring calls use 0 to 0.2, so the same input gives the same result.
- **Language check.** When the reply has to be in a particular language, `gnani.ensure_language` checks the script and asks Evon once to rewrite if it answered in the wrong one.
- **Where to change the prompt.** Search the script for `llm.chat`; each call's instructions are in its `system` message.

### Change it

- **More commands.** Add phrases to `COMMANDS` in `app.py` (for example Marathi or Bengali words for next and stop).
- **Your brand.** Change colours in the widget's `<style>` block, or the button label.
- **Pre-render popular pages.** Call `/api/tts` for each section of your top pages after publishing, so the first visitor gets cached audio.
- **No translation.** Add `--no-translate` to read pages as they are, for sites that already publish each language.

### Production notes

- **Key safety.** The key stays in `.env` on the proxy. The widget only knows the proxy's address.
- **Visitor addresses.** With `--behind-proxy`, the rate limit uses the last address in `X-Forwarded-For`, the one your web server added. Without it the header is ignored, because a visitor could write anything there. If you have two servers in front (a CDN and Caddy, say), the last address is the CDN's: set Caddy's `trusted_proxies` so it passes on the visitor's.
- **Not only browsers.** Requests without an `Origin` are refused, but a script can send any `Origin` it likes. The rate limit still applies to it.
- **Abuse limits.** `--allowed-origins`, `--rate-limit`, a 1,500-character limit per section and a 2 MB limit per command protect your Gnani account.
- **Accessibility.** Buttons are real buttons with labels, focus is visible, status changes are announced (`aria-live`), and the highlight scrolls the section into view.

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

**Does the API key go to the browser?**
No. The widget talks to the proxy, and only the proxy has the key.

**Can an English page be read in Hindi or Tamil?**
Yes. Evon translates each section once and the audio is cached.

**Which spoken commands work?**
Next, back, stop, read, top, a language name, and "go to" a heading, in Hindi, Tamil, English and more.

**Do I need to change my website's code?**
Only add one script tag. Mark parts to skip with `data-gnani-skip`.

**Does the mic work on any site?**
Browsers allow the microphone only on HTTPS pages (and localhost).

---

Last tested: 2026-12-21. Dry run, and a live run against the Gnani API on the sample recordings (Windows, Python 3.14).
