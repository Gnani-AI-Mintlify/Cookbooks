# Smart-home announcements in Indian languages

> **Reading this in VS Code, Notepad or TextEdit?** You're looking at the raw text, full of symbols like `#`, `**`, `|` and `` ``` ``. In **VS Code**, press **Ctrl + Shift + V** (Mac: **Cmd + Shift + V**) to see the formatted page, with real headings, bold text, tables and clickable links. On GitHub the page is formatted automatically.

Give Home Assistant a voice in Hindi, Tamil or any other Timbre 3 language, so your house can say "someone is at the door" or "time for your medicine" out loud.

> **Hear the result first:** open [sample.mp3](sample.mp3). It is 45 seconds long: all seven announcements in Hindi, then three in Tamil, then one new phrase made on demand.

| | |
|---|---|
| **Time needed** | About 30 minutes the first time, plus the time to connect Home Assistant |
| **Cost** | About ₹1.33 to make the sample announcements (739 characters). Playing them again is free. |
| **Difficulty** | Intermediate. You run a small server on your home network and paste some settings into Home Assistant. |
| **Language of the sample** | Hindi and Tamil, each written in its own script. See [Which languages does this work with?](#which-languages-does-this-work-with) |
| **What else you need** | An always-on computer on your home network, Home Assistant, and a speaker it can play web addresses on. **Only for the last step**: you can try everything else without them ([details](#4-an-always-on-computer-on-your-home-network)). |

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
11. [Security and privacy](#security-and-privacy)
12. [Cost](#cost)
13. [Next steps](#next-steps)

## What this does, in plain words

**Home Assistant** is free software that runs your smart home: lights, sensors, plugs and speakers. It can play a sound on a smart speaker when something happens, like the doorbell ringing. This cookbook gives it spoken announcements in Indian languages.

**You give it one small file:**

| File | What's in it | Example |
|---|---|---|
| **The announcements** ([announcements.json](announcements.json)) | A short list like "doorbell", "water tank full", "power cut" and "medicine time", each written in Hindi and Tamil, plus which voice speaks each language. | `"doorbell": "कोई दरवाज़े पर है। <pauses> कृपया देख लीजिए।"` |

The program sends each sentence **once** to Gnani's text-to-speech service (called **Timbre 3**), which turns written text into spoken audio. It saves every audio clip on your computer. This saved collection is called a **cache**: a store of things already made, so they never have to be made (or paid for) again.

Then the program runs as a small **server**. A server is a program that waits for other devices to ask it for something and then answers. Here, your smart speaker asks "play the doorbell clip", and the server hands it over from the cache. **It works even when the internet is down.**

This kind of go-between is called a **proxy**. It sits between Home Assistant and Gnani. The good part: **only the proxy holds your Gnani key.** Home Assistant and the speakers only ever see a local web address like `http://192.168.1.20:8765/a/hi-IN/doorbell.wav`.

**You get:**

| You get | What it is |
|---|---|
| **A clip for every announcement in every language** | Saved in `cache/clips/`, played from your own computer, free every time. |
| **Ready-made Home Assistant scripts** (`home_assistant_scripts.yaml`) | One "play this announcement" script per announcement and language. You paste them into Home Assistant. |
| **A small server** | Answers your speakers on your home Wi-Fi. It can also speak **new text on demand**, like a guest's name: made once, then kept. |
| **A fallback line** | If the server can't make new text (no internet, or too many new phrases this hour), it plays a pre-made backup line, so the house still says something. |

You can put small **audio tags** in the text, like `<slow>` or `<whispers>`, for a gentle reminder or a whispered goodnight.

## Which languages does this work with?

**Why Hindi and Tamil?** They are two widely spoken Indian languages from different parts of the country, and Timbre 3 is built for Indian languages. The sample shows that one house can speak both, each with its own voice.

**Why each in its own script, and not English letters?** The voice reads exactly what you write. When Hindi is written in Hindi script (देवनागरी) and Tamil in Tamil script (தமிழ்), every letter tells the voice exactly how the word should sound. The same words typed in English letters ("koi darwaze par hai") can be read in more than one way, so the voice may guess wrong.

**What was tested:** the sample announcements in **Hindi (`hi-IN`) and Tamil (`ta-IN`)**, rendered live and played back from the server on a laptop. Nothing else.

**What you can write, and what to expect:**

| What you write | Example | Language code in [announcements.json](announcements.json) | What to expect |
|---|---|---|---|
| **Hindi, in Hindi script** | `कोई दरवाज़े पर है।` | `hi-IN` | **Recommended.** Used in the sample and tested. |
| **Tamil, in Tamil script** | `வாசலில் யாரோ இருக்கிறார்கள்.` | `ta-IN` | **Recommended.** Used in the sample and tested. |
| **English** | `Someone is at the door.` | `en-IN` (Indian English) | Should work, but **not tested** with this cookbook. Listen to one clip first. |
| **Hindi, typed in English letters** ("Hinglish" typing) | `Koi darwaze par hai.` | `hi-IN` | **Not recommended, and not tested.** Words may be read like English and sound wrong. Retype it in Hindi script (tip below). |
| **Hindi with a few English words** | `इन्वर्टर चालू है, ए.सी. और गीज़र बंद रखें।` | `hi-IN` | Write the English words in Hindi script too (इन्वर्टर, not "inverter"), as the sample does, so the line is read in one smooth voice. |
| **Another Indian language**, in its own script | Kannada, Bengali, Marathi ... | `kn-IN`, `bn-IN`, `mr-IN` ... | **Not tested.** See [Add another language](#add-another-language) and try one short announcement first. |

> **Tip: typing in Hindi or Tamil script without that keyboard.** Use [Google Input Tools](https://www.google.com/inputtools/try/) or the keyboard built into Windows, Mac or your phone. You type `darwaza` in English letters and it turns into `दरवाज़ा` as you go. Paste the result into your file.

## What's in this folder

| File | What it is | Do you need to change it? |
|---|---|---|
| [announce_proxy.py](announce_proxy.py) | **The program itself.** You run this. | No |
| [dry_run.py](dry_run.py) | **The free tester.** Runs the program against a pretend Gnani service, so nothing is charged ([Step 4](#step-4-test-it-for-free)). | No |
| [announcements.json](announcements.json) | **The list of announcements**, in Hindi and Tamil, and which voice speaks each language. | Only to change what your house says ([how](#write-your-own-announcements)) |
| [.env.example](.env.example) | **A template for your private API key.** You copy it to a file called `.env`. | **Yes, once** ([Step 3](#step-3-add-your-api-key)) |
| [requirements.txt](requirements.txt) | The list of Python add-ons this program needs. | No |
| [sample.mp3](sample.mp3) | What the finished announcements sound like, so you know what to expect. | No |
| `cache/` | Appears after [Step 5](#step-5-make-the-announcements-for-real). Holds every audio clip (`cache/clips/`), a list of them (`index.json`), the settings to paste into Home Assistant (`home_assistant_scripts.yaml`), and the server's password (`server_password.txt`). | No. [Forgetting a clip](#security-and-privacy) says what you can delete. |
| `out/` | Appears after the free test in [Step 4](#step-4-test-it-for-free). Holds only test files. | No. You can delete it. |
| `.venv/` | Appears after [Step 1](#step-1-make-a-private-python-space). Python's private copy of the add-ons. | No |

**Everything you need is in this folder.** You don't need any other folder or download besides Python, the add-ons from [Step 2](#step-2-install-the-add-ons) and your API key (plus Home Assistant and a speaker for [Step 8](#step-8-connect-home-assistant)).

## Before you start (one time only)

You need three things to make and test the announcements. If you have already done this for another cookbook, skip to [point 4](#4-an-always-on-computer-on-your-home-network).

### 1. Python 3.10 or newer

Python is the language this program is written in.

- **Windows:** download it from [python.org/downloads](https://www.python.org/downloads/). When the installer opens, **tick "Add python.exe to PATH"** at the bottom before you click **Install**.
- **Mac:** download it from [python.org/downloads](https://www.python.org/downloads/) and run the installer.

### 2. A Gnani API key

This is a password that lets the program use Gnani's voices and bills your account. Sign up at [app.gnani.ai](https://app.gnani.ai) and copy your key. It starts with `vach_`. **You only put it on the computer that runs the proxy.**

### 3. A terminal open in this folder

A **terminal** is a window where you type commands.

- **Windows:** open this folder (`12-smart-home-announcements`) in File Explorer. Click the address bar at the top, type `powershell` and press **Enter**. A blue or black window opens, already inside this folder.
- **Mac:** in Finder, right-click this folder and choose **Services > New Terminal at Folder**. (If you don't see it, open the **Terminal** app, type `cd ` with a space after it, drag this folder into the window, and press **Enter**.)

**Keep this window open.** Every command in this guide is typed into it.

> **Mac only:** keep this folder somewhere like a `Projects` folder in your home folder, not in Downloads, Desktop or Documents. macOS can block Python from reading files in those three.

**This cookbook needs a few more things before you connect it to your home:**

### 4. An always-on computer on your home network

The proxy must be running whenever an announcement plays. Good choices are the machine that runs Home Assistant, a NAS (a home storage box), or a Raspberry Pi. A laptop works for trying it out, but announcements stop when it sleeps.

### 5. Home Assistant and a speaker

| What | Needed for |
|---|---|
| **Home Assistant**, already set up | [Step 8](#step-8-connect-home-assistant) only |
| **A speaker Home Assistant can play web addresses on**: a Google Cast speaker, a Sonos, or a VLC or MPD player on a Raspberry Pi | [Step 8](#step-8-connect-home-assistant) only |
| **A web browser** (Chrome, Edge, Firefox or Safari) | Listening to the clips and checking the server in [Step 7](#step-7-start-the-server) |

**You don't need Home Assistant or a speaker for Steps 1 to 7.**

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

There are three stages:

| Stage | What happens | Step |
|---|---|---|
| **Prerender** | Make every announcement once and save it. | [Step 5](#step-5-make-the-announcements-for-real) |
| **Self-test** | A quick check of the whole round trip. | [Step 6](#step-6-check-the-round-trip) |
| **Serve** | Start the server for your speakers. | [Step 7](#step-7-start-the-server) |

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

**Windows:**

```powershell
.venv\Scripts\activate
```

**Mac:**

```bash
source .venv/bin/activate
```

**You should see** `(.venv)` at the start of the line. That means it worked.

> **Important:** every time you open a **new** terminal to use this cookbook, run **1b** again. You don't need to repeat 1a.
>
> **Windows:** if you see "running scripts is disabled on this system", see [If something goes wrong](#if-something-goes-wrong).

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

This reads [requirements.txt](requirements.txt) and downloads what's listed. It takes under a minute.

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

No quotes and no spaces. **Save the file and close the editor.**

> **Mac:** files that start with a dot are hidden. Press **Cmd + Shift + .** in Finder to see them.

### Step 4: Test it for free

**Where to type this:** in the same terminal, with `(.venv)` at the start of the line. If you closed it, open a new terminal in this folder ([how](#3-a-terminal-open-in-this-folder)) and run [Step 1b](#step-1-make-a-private-python-space) first.

This runs the program against a pretend version of Gnani's service. **Nothing is sent and nothing is charged.** It tells you how many characters a real run would bill. The test saves into a separate test folder, `out/test_cache`, so it never mixes with your real clips.

**4a. Test the prerender stage:**

**Windows:**

```powershell
python dry_run.py announce_proxy.py prerender --cache out/test_cache
```

**Mac:**

```bash
python3 dry_run.py announce_proxy.py prerender --cache out/test_cache
```

**You should see** a line with a password for the server (yours will be different), one line per clip, then a total:

```text
Made a password for the server and saved it in out\test_cache\server_password.txt: k3Vt9QmZx1LwB7rA
  rendered  hi-IN/doorbell          3.5 s  कोई दरवाज़े पर है। <pauses> कृपया देख लीजिए।
  rendered  ta-IN/doorbell          4.7 s  வாசலில் யாரோ இருக்கிறார்கள். <pauses> தயவுசெ
  rendered  hi-IN/water_tank_full   3.5 s  पानी की टंकी भर गई है। मोटर बंद कर दी गई है।
  ...
  rendered  ta-IN/fallback          5.3 s  வீட்டில் ஒரு புதிய அறிவிப்பு உள்ளது. தயவுசெய
Rendered 14 new clip(s), 0 already cached.
Saved out\test_cache/index.json and home_assistant_scripts.yaml. Billable characters: 739
[dry run] 14 request(s), 739 billable characters
```

(On a Mac the path in the `Saved` line is `out/test_cache/index.json`.)

**4b. Test the self-test stage,** against the same test folder:

**Windows:**

```powershell
python dry_run.py announce_proxy.py selftest --cache out/test_cache
```

**Mac:**

```bash
python3 dry_run.py announce_proxy.py selftest --cache out/test_cache
```

**You should see:**

```text
  hit       hi-IN/doorbell
  named announcement     hit       3.5 s
  miss      hi-IN   25 chars  आरव स्कूल से घर आ गया है।
  new text, first time   miss      2.0 s
  hit       hi-IN   25 chars  आरव स्कूल से घर आ गया है।
  same text again        hit       2.0 s
  fallback  hi-IN  (not cached, and the proxy is running cache-only)
  internet down          fallback  3.4 s
Self-test passed against out\test_cache. Billable characters: 25
[dry run] 1 request(s), 25 billable characters
```

The clips in `out/test_cache` are just beeps, because nothing was really sent. That's expected. **You can delete the `out` folder now.**

### Step 5: Make the announcements for real

**Where to type this:** in the same terminal window as Steps 1 to 4. Check the line still starts with `(.venv)`. If you closed the window, open a new terminal in this folder ([how](#3-a-terminal-open-in-this-folder)) and run [Step 1b](#step-1-make-a-private-python-space) first.

This sends each sentence to Timbre 3 once and saves the clips in the `cache` folder. It also writes the settings for Home Assistant, so it needs two things from you:

| Setting | What it is | Example |
|---|---|---|
| `--base-url` | The address your speakers will use to reach this computer: `http://`, then this computer's address on your network, then `:8765`. If the proxy runs on the Home Assistant machine, you can leave this setting out and keep the default, `http://homeassistant.local:8765`. | `http://192.168.1.20:8765` |
| `--media-player` | Your speaker's name in Home Assistant. You find it under **Settings > Devices & services > Entities**. It starts with `media_player.` | `media_player.kitchen` |

**5a. Find this computer's address on your network:**

**Windows:**

```powershell
ipconfig
```

**Mac:**

```bash
ipconfig getifaddr en0
```

**You should see** an address like `192.168.1.20`. On Windows, it's on the line **IPv4 Address**.

**5b. Make the announcements.** Replace `192.168.1.20` with your address and `media_player.kitchen` with your speaker's name:

**Windows:**

```powershell
python announce_proxy.py prerender --base-url http://192.168.1.20:8765 --media-player media_player.kitchen
```

**Mac:**

```bash
python3 announce_proxy.py prerender --base-url http://192.168.1.20:8765 --media-player media_player.kitchen
```

This takes about a minute and costs about ₹1.33. **You should see** one line per clip. Here is a real run. It was the second try: the first was stopped by the service's rate limit after four clips, so those four show as `cached` and were not billed again.

```text
  cached    hi-IN/doorbell          3.2 s  कोई दरवाज़े पर है। <pauses> कृपया देख लीजिए।
  cached    ta-IN/doorbell          4.4 s  வாசலில் யாரோ இருக்கிறார்கள். <pauses> தயவுசெ
  cached    hi-IN/water_tank_full   3.4 s  पानी की टंकी भर गई है। मोटर बंद कर दी गई है।
  cached    ta-IN/water_tank_full   4.1 s  தண்ணீர் தொட்டி நிரம்பிவிட்டது. மோட்டார் நிறு
  rendered  hi-IN/power_cut         4.9 s  बिजली चली गई है। इन्वर्टर चालू है, ए.सी. और 
  rendered  ta-IN/power_cut         6.1 s  மின்சாரம் போய்விட்டது. இன்வெர்ட்டர் இயங்குகி
  rendered  hi-IN/medicine          3.6 s  <slow> दादी जी, शाम की दवाई का समय हो गया है
  ...
  rendered  hi-IN/fallback          3.5 s  घर में एक नई सूचना है। कृपया फ़ोन पर देखें।
  rendered  ta-IN/fallback          4.5 s  வீட்டில் ஒரு புதிய அறிவிப்பு உள்ளது. தயவுசெய
Rendered 10 new clip(s), 4 already cached.
Saved C:\Users\you\cookbooks\12-smart-home-announcements\cache/index.json and home_assistant_scripts.yaml. Billable characters: 536
```

(The `Saved` line shows the full path to this folder on your computer.)

**The first run also prints a line starting `Made a password for the server`.** The server uses it in [Step 7](#step-7-start-the-server), and the Home Assistant settings already have it in every address. To choose your own, put it in `cache/server_password.txt` (at least 8 letters or numbers) and run this step again.

**If it stops partway with an error about the API, wait a minute and run the same command again.** It picks up where it stopped and never pays for a clip twice.

### Step 6: Check the round trip

Same terminal, line starts with `(.venv)`:

**Windows:**

```powershell
python announce_proxy.py selftest
```

**Mac:**

```bash
python3 announce_proxy.py selftest
```

This starts the server for a moment on your own computer and asks it for clips the way Home Assistant would: one saved announcement, one new phrase twice (paid for once, then served from the cache), and one new phrase with the internet "switched off", which plays the fallback line. **You should see** (real output):

```text
  hit       hi-IN/doorbell
  named announcement     hit       3.2 s
  miss      hi-IN   25 chars  आरव स्कूल से घर आ गया है।
  new text, first time   miss      2.1 s
  hit       hi-IN   25 chars  आरव स्कूल से घर आ गया है।
  same text again        hit       2.1 s
  fallback  hi-IN  (not cached, and the proxy is running cache-only)
  internet down          fallback  3.5 s
Self-test passed against C:\Users\you\cookbooks\12-smart-home-announcements\cache. Billable characters: 25
```

| Word | What it means |
|---|---|
| `hit` | The clip came from the cache. Free. |
| `miss` | The clip was just made (and paid for). |
| `fallback` | The backup line played. |

The two prerender runs together billed 739 characters for the 14 clips (203 + 536), the same as the free test counted. The self-test adds 25 characters, and only the first time.

**The self-test stops by itself.** You don't need to press anything.

### Step 7: Start the server

By default only this computer can reach the server. Your speakers are other devices, so the command below adds `--host 0.0.0.0`, which opens it to your Wi-Fi. **Every address then needs the password** from `cache/server_password.txt`. Without it, nobody can play your announcements or use your credits.

**The password travels in plain text**, because home speakers can't use anything stronger. Only run the server on a home network you trust, not on office, café or hotel Wi-Fi, and never open port 8765 to the internet.

Same terminal, line starts with `(.venv)`:

**Windows:**

```powershell
python announce_proxy.py serve --port 8765 --host 0.0.0.0
```

**Mac:**

```bash
python3 announce_proxy.py serve --port 8765 --host 0.0.0.0
```

**You should see:**

```text
Serving 14 announcements on http://0.0.0.0:8765 (live + cache). Ctrl+C to stop.
Every address needs the password in C:\Users\you\cookbooks\12-smart-home-announcements\cache\server_password.txt, like this: ...wav?password=...
```

The server is now waiting. **Leave this window open.** If you close it, the announcements stop. (Windows may ask whether to let Python use the network. Allow it on **private networks**, so your speakers can reach it.)

**To check it, open these addresses in a web browser** on the same computer. Replace `YOURPASSWORD` with the one in `cache/server_password.txt`:

| Open this address | What you get |
|---|---|
| `http://localhost:8765/health?password=YOURPASSWORD` | A short line showing how many announcements are ready, how many are missing, and how many clips it has. Without the password it only says `{"ok": true}`. |
| `http://localhost:8765/a/hi-IN/doorbell.wav?password=YOURPASSWORD` | The doorbell announcement in Hindi. It plays in the browser. |
| `http://localhost:8765/say.wav?password=YOURPASSWORD&lang=hi-IN&text=नमस्ते` | Any text you like, made once and then kept (paid for the first time) |

From a phone or another computer on the same Wi-Fi, use this computer's address instead of `localhost`, for example `http://192.168.1.20:8765/health`.

Each time a clip is played, the terminal prints one short line, like `  hit       hi-IN/doorbell`.

**To stop the server**, click the terminal window and press **Ctrl + C** (hold the Ctrl key and press C, on Windows and Mac). You'll see a line starting `Stopped.` with how many characters were billed while it ran.

**To start it again later:** open a terminal in this folder ([how](#3-a-terminal-open-in-this-folder)), run [Step 1b](#step-1-make-a-private-python-space), then the `serve` command above.

### Step 8: Connect Home Assistant

**8a. Open the ready-made scripts** in a text editor. Use a **second** terminal in this folder if the server is running in the first one:

**Windows:**

```powershell
notepad cache\home_assistant_scripts.yaml
```

**Mac:**

```bash
open -e cache/home_assistant_scripts.yaml
```

It has one ready-made Home Assistant script per announcement and language, plus one for any text.

**8b. In Home Assistant:**

1. **Open your `scripts.yaml` file** (for example with the File editor add-on) and **paste the contents at the end.**
2. Go to **Developer tools > YAML** and click **Scripts** under "Reload".
3. Go to **Settings > Automations & scenes > Scripts**. You'll see scripts like "Announce: doorbell (hi-IN)". **Click one and choose Run** to hear it on your speaker.

Each script is a plain "play this web address" step:

```yaml
announce_doorbell_hi:
  alias: "Announce: doorbell (hi-IN)"
  sequence:
    - action: media_player.play_media
      target:
        entity_id: media_player.living_room_speaker
      data:
        media_content_id: "http://homeassistant.local:8765/a/hi-IN/doorbell.wav?password=YOURPASSWORD"
        media_content_type: music
```

The file already has your real password in each address, so **don't share it or post it online.**

**8c. Call them from automations.** For example, when the tank sensor says full:

```yaml
automation:
  - alias: Water tank full
    triggers:
      - trigger: state
        entity_id: binary_sensor.tank_full
        to: "on"
    actions:
      - action: switch.turn_off
        target: {entity_id: switch.water_motor}
      - action: script.announce_water_tank_full_hi
```

For text that changes, call `script.announce_text_hi` with a `message`. Home Assistant's `urlencode` filter makes the Hindi safe to put in a web address.

> **Note:** this proxy, its cache and its fallback were tested live on a laptop. It has **not yet been tested inside Home Assistant or on a real smart speaker.**

## Make it your own

### Write your own announcements

Open [announcements.json](announcements.json) in any text editor (Notepad, TextEdit, VS Code).

> **Save it as plain text, UTF-8.** Notepad and VS Code do this by default. **In TextEdit (Mac), first choose Format > Make Plain Text.**

#### The rules

| Part | What it means | Rules |
|---|---|---|
| `voices` | Which voice speaks each language. `hi-IN` is Hindi and `ta-IN` is Tamil. | One line per language. Each voice must be one of [the 13 voices](#the-13-voices), spelled exactly. |
| `announcements` | One entry per announcement. | The name on the left (`doorbell`) becomes part of a web address, so use **only small letters `a-z`, numbers `0-9` and `_`**. No capitals, no spaces. |
| Inside each announcement | One line per language: the language code, then the sentence. | **Every language you use must also be in `voices`.** You can leave a language out of one announcement. |
| `fallback` | **A special announcement.** When the proxy can't make new text (no internet, the service is down, or over the hourly limit), it plays this line instead. | **Keep one for each language.** |

**JSON is strict.** Keep the quotes around every name and sentence, a comma after every entry except the last one, and the `{ }` brackets exactly as in the example.

#### Example: part of the sample file

The left side is exactly what's in [announcements.json](announcements.json) (only three of the seven announcements shown). The right side (after `->`) is an explanation and is **not** part of the file.

```text
{
  "voices": {"hi-IN": "Shivani", "ta-IN": "Kalpana"},     -> Hindi spoken by Shivani, Tamil by Kalpana
  "announcements": {
    "doorbell": {                                          -> address: /a/hi-IN/doorbell.wav
      "hi-IN": "कोई दरवाज़े पर है। <pauses> कृपया देख लीजिए।",   -> short pause before the instruction
      "ta-IN": "வாசலில் யாரோ இருக்கிறார்கள். <pauses> ..."     -> the same in Tamil
    },
    "medicine": {
      "hi-IN": "<slow> दादी जी, शाम की दवाई का समय हो गया है।",  -> spoken slowly, for an elder
      "ta-IN": "<slow> பாட்டி, மாலை மாத்திரை ..."
    },
    "fallback": {                                          -> the backup line, one per language
      "hi-IN": "घर में एक नई सूचना है। कृपया फ़ोन पर देखें।",
      "ta-IN": "வீட்டில் ஒரு புதிய அறிவிப்பு உள்ளது. ..."      -> no comma after the last entry
    }
  }
}
```

#### A blank template to start from

This one is in English, spoken by the voice Shivani. English (`en-IN`) is **not tested**, so listen to the first clips.

```json
{
  "voices": {"en-IN": "Shivani"},
  "announcements": {
    "doorbell": {
      "en-IN": "Someone is at the door. <pauses> Please take a look."
    },
    "laundry_done": {
      "en-IN": "The washing machine has finished."
    },
    "fallback": {
      "en-IN": "There is a new message for the house. Please check your phone."
    }
  }
}
```

**After you edit the file, run [Step 5](#step-5-make-the-announcements-for-real) again.** Only new or changed sentences are sent and paid for. Then restart the server ([Step 7](#step-7-start-the-server)) so it sees the new list.

#### Run your own file

To keep the sample and use a new file instead, save yours as, say, `my_announcements.json` in this folder and run (same terminal, line starts with `(.venv)`):

**Windows:**

```powershell
python announce_proxy.py prerender --announcements my_announcements.json --base-url http://192.168.1.20:8765 --media-player media_player.kitchen
```

**Mac:**

```bash
python3 announce_proxy.py prerender --announcements my_announcements.json --base-url http://192.168.1.20:8765 --media-player media_player.kitchen
```

To test your file for free first, put `dry_run.py` in front and use a test folder, the same way as in [Step 4](#step-4-test-it-for-free):

**Windows:**

```powershell
python dry_run.py announce_proxy.py prerender --announcements my_announcements.json --cache out/test_cache
```

**Mac:**

```bash
python3 dry_run.py announce_proxy.py prerender --announcements my_announcements.json --cache out/test_cache
```

> The self-test ([Step 6](#step-6-check-the-round-trip)) asks for a `doorbell` announcement and tests in Hindi by default. If your file has no `doorbell`, or no `hi-IN`, the self-test reports an error. That doesn't affect the server.

### Add another language

1. **Add the language and a voice to `voices`**, for example `"kn-IN": "Lakshmi"`.
2. **Add a `"kn-IN": "..."` line to each announcement**, written in that language's own script, **including `fallback`**.

Other languages have **not been tested** with this cookbook, so listen to one clip before you rely on it.

#### The 13 voices

Write the name exactly as shown, with a capital first letter. If you use a name that isn't on this list, the program stops before sending anything and shows you the list.

| Voice | | Voice | |
|---|---|---|---|
| Avinash | male | Chetana | female |
| Shivani | female | Vasudha | female |
| Lakshmi | female | Harshad | male |
| Kalpana | female | Riyaa | female |
| Shubham | male | Tarika | female |
| Prakash | male | Devansh | male |
| Yashraj | male | | |

You can listen to the voices in the Gnani docs at [docs.gnani.ai](https://docs.gnani.ai). Try a few on your own text before you pick one.

### Audio tag tips for home announcements

Put a tag in angle brackets where the way of speaking should change: `<slow> दादी जी, शाम की दवाई का समय हो गया है।`. The effect lasts until the next tag or the end of the sentence.

**Only these 13 tags work:**

| Kind | Tags |
|---|---|
| Laughter | `<giggle>` `<laugh>` |
| Breath | `<sigh>` `<exhales>` `<sniffles>` `<yawns>` `<coughs>` `<clears throat>` |
| Voice | `<whispers>` `<shouting>` `<excited>` |
| Pace | `<slow>` |
| Silence | `<pauses>` (about half a second) |

The program checks every tag before anything is sent. If you make a typo like `<wisper>`, it stops and tells you **before anything is charged**. Tags count as characters you pay for, angle brackets included.

- **Keep alerts plain.** The doorbell and water tank lines have no emotion tags. A single `<pauses>` before the instruction makes it easier to catch from another room.
- **`<slow>` suits reminders for elders.** The medicine line is slower without sounding like an alarm.
- **`<whispers>` on goodnight** works well at night volume. Avoid `<shouting>` and `<excited>`: on small speakers they distort and startle.
- **Write numbers as words** (`दस मिनट`, not `10 मिनट`) so they are read the same way every time.
- **Every different sentence is a new clip.** Put changing values (times, temperatures) in a fixed set of announcements where you can, and leave `/say.wav` for names and one-off messages.

### Change the server's limits

The `/say.wav` address (any text) has two safety limits, so a looping automation can't use up your credits. The hourly one also holds when many requests arrive at the same moment:

| Limit | Default | Change it with |
|---|---|---|
| Longest text it accepts | 200 characters | `--max-chars` |
| New phrases per hour (after that it plays the fallback line) | 30 | `--max-new-per-hour` |

For example, to allow only 10 new phrases an hour:

**Windows:**

```powershell
python announce_proxy.py serve --host 0.0.0.0 --max-new-per-hour 10
```

**Mac:**

```bash
python3 announce_proxy.py serve --host 0.0.0.0 --max-new-per-hour 10
```

**To never call Gnani at all** and play saved clips only, add `--offline` to the `serve` command. The proxy also switches to saved clips only by itself if it can't find a key.

The server answers three kinds of address. When it is open to your Wi-Fi, add `?password=...` to each (or `&password=...` if there is already a `?`):

| Address | What it does | Needs internet |
|---|---|---|
| `/a/hi-IN/doorbell.wav` | A pre-made announcement | No |
| `/say.wav?lang=hi-IN&text=...` | Any text; made once, then kept | First time only |
| `/health` | Counts of announcements and saved clips. Without the password: only that the server is running | No |

Each answer carries a label called `X-Cache`: `hit`, `miss` (just made) or `fallback`.

## If something goes wrong

The program checks your announcements before it sends anything, so most mistakes cost nothing. Find the message you see:

| You see | What it means | How to fix it |
|---|---|---|
| `running scripts is disabled on this system` (Windows) | Windows blocks the activate command by default. | Run `Set-ExecutionPolicy -Scope Process Bypass`, answer `Y`, then run `.venv\Scripts\activate` again. This only affects the window you have open. |
| `python is not recognized` or the Microsoft Store opens (Windows) | Python isn't installed, or "Add python.exe to PATH" wasn't ticked. | Run the Python installer again, choose **Modify**, and tick **Add Python to environment variables**. Then close and reopen the terminal. |
| `command not found: python` (Mac) | A Mac calls it `python3`. | Use the **Mac** boxes in this guide, which all say `python3`. |
| `No module named 'dotenv'` or `No module named 'requests'` | The add-ons aren't installed, or `(.venv)` isn't active. | Run [Step 1b](#step-1-make-a-private-python-space), then [Step 2](#step-2-install-the-add-ons) again. |
| `Error: Set GNANI_API_KEY in your environment or in a .env file.` | The program can't find your key. | Check there is a file named exactly `.env` (not `.env.txt`) in this folder, with your key in it. See [Step 3](#step-3-add-your-api-key). |
| `Error: GNANI_API_KEY should start with vach_...` | The key was pasted with extra characters. | Open `.env` and make sure the line is `GNANI_API_KEY=vach_...` with no quotes or spaces. |
| `Timbre API returned 401` or `403` | The key is wrong or has expired. | Copy a fresh key from [app.gnani.ai](https://app.gnani.ai). |
| `Retrying (1 of 3): the API returned 429` | You sent many requests quickly and the service asked you to slow down. | Nothing. The program waits and tries again by itself. |
| `The API returned 429 on all 4 tries` | The service is still asking you to slow down. | Wait a minute and run the same command again. Clips already made are kept and not paid for again. |
| `.env.txt` instead of `.env` (Windows) | Notepad added `.txt` when saving. | Run `ren .env.txt .env` in the terminal. |
| `Error: Unknown audio tag(s) ['wisper']` | A tag in your announcements is misspelled or not supported. | Fix it using the [list of 13 tags](#audio-tag-tips-for-home-announcements). |
| `Announcement name 'Door Bell' should use only a-z, 0-9 and _` | An announcement name has capitals, spaces or other characters. | Rename it, for example to `door_bell`. |
| `doorbell: no voice set for kn-IN in 'voices'.` | You wrote a line in a language that has no voice. | Add the language and a voice to `voices` in [announcements.json](announcements.json). |
| `'Shivani ' is not a voice this cookbook uses` | A voice name is misspelled. | Use a name from [the 13 voices](#the-13-voices), exactly as written. |
| `Expecting ',' delimiter` or `Expecting property name enclosed in double quotes` | [announcements.json](announcements.json) has a missing comma or quote, or an extra comma after the last entry. | Compare it with [the example](#example-part-of-the-sample-file). The message says the line and column. |
| `Error: Missing field 'announcements' in an input file.` (or `'voices'`) | The file is missing one of its two main parts. | Use the [blank template](#a-blank-template-to-start-from) as a starting point. |
| `Error: File not found: ...` | The file name after `--announcements` is wrong, or the file isn't in this folder. | Check the spelling, including `.json` at the end. |
| `... came back 0.10 s long. Delete ... and run again.` | A clip came back almost empty. | Delete the file named in the message and run [Step 5](#step-5-make-the-announcements-for-real) again. |
| `Error: cache\index.json not found. Run prerender first.` | You ran `selftest` or `serve` before making the clips. | Run [Step 5](#step-5-make-the-announcements-for-real) first. |
| `Error: /a/hi-IN/doorbell.wav returned 404: ...` (self-test) | Your announcements file has no `doorbell` in Hindi, which the self-test asks for. | Not a problem for the server. Add a `doorbell` announcement in `hi-IN` if you want the self-test to pass. |
| `No usable API key (...). Serving cached clips only.` | The server can't read your key, so it plays saved clips only. | Saved announcements still work. To allow new text, fix `.env` as in [Step 3](#step-3-add-your-api-key) and restart the server. |
| `No announcement 'doorbel' in hi-IN. Run prerender after editing announcements.json.` | The address asks for an announcement that doesn't exist. | Check the spelling in the address, or run [Step 5](#step-5-make-the-announcements-for-real) after adding it. |
| `Text is 240 characters; the limit is 200.` | The text sent to `/say.wav` is too long. | Shorten it, or start the server with a bigger `--max-chars`. |
| `fallback  hi-IN  (over 30 new phrases this hour)` | The hourly limit on new phrases was reached, so the backup line played. | Wait, or start the server with a bigger `--max-new-per-hour`. |
| `401  Wrong or missing password...` | The address has no password, or an old one. | Run [Step 5](#step-5-make-the-announcements-for-real) again and paste the new `home_assistant_scripts.yaml` into Home Assistant ([Step 8](#step-8-connect-home-assistant)). |
| `Only this computer can reach it...` | The server was started without `--host 0.0.0.0`. | Fine for trying it out. For speakers, use the [Step 7](#step-7-start-the-server) command. |
| `fallback  hi-IN  (the clip for doorbell is gone...)` | That announcement's file was deleted, so the backup line played. | Run [Step 5](#step-5-make-the-announcements-for-real) again. |
| The speaker plays nothing | The speaker can't reach this computer. | Open `http://<this computer's address>:8765/health` from a phone on the same Wi-Fi. If it doesn't load, check the address in `--base-url`, that the server window is still open, that you started it with `--host 0.0.0.0`, and that your firewall allows it. |

## How it works, in one picture

```mermaid
flowchart LR
  A[announcements.json] --> B[prerender: Timbre 3]
  B --> C[cache/clips + index.json]
  B --> D[home_assistant_scripts.yaml]
  subgraph Home network
    E[Home Assistant automation] -- URL only --> F[speaker]
    F -- GET /a/hi-IN/doorbell.wav --> G[announce_proxy serve]
    G --> C
    G -. new text only .-> H[Timbre 3 API]
  end
```

Reading it left to right:

1. **announcements.json** is the list of things your house can say.
2. **prerender: Timbre 3.** The program checks every tag and name, then sends each sentence to Gnani's text-to-speech service once.
3. **cache/clips + index.json.** Each clip is saved under a code made from its text, voice, language and model, so the same sentence is never paid for twice. `index.json` lists them all.
4. **home_assistant_scripts.yaml** is the ready-made set of Home Assistant scripts that you paste in.
5. **Home Assistant automation.** When something happens at home (the doorbell rings), Home Assistant tells the speaker which web address to play. It only knows the address, never your key.
6. **speaker** asks the proxy for that address over your Wi-Fi.
7. **announce_proxy serve** is the server. It hands back the saved clip from the cache. This works with no internet.
8. **Timbre 3 API.** Only when you ask for brand-new text does the proxy call Gnani, once. The new clip is then saved for next time.

## For developers: how the code works

Everything is in one file, [announce_proxy.py](announce_proxy.py). The main pieces:

| Part of the file | What it does |
|---|---|
| `timbre-client` block (top) | A small client for the Timbre 3 REST API (a plain web request per clip), shared by every cookbook. It retries empty audio and fixes the WAV header. The same block is used in the other Timbre cookbooks, so if you change it, change it there too. |
| [dry_run.py](dry_run.py) (separate file) | Swaps `requests.post` for a fake that returns a beep as long as the text, runs `announce_proxy.py` unchanged (including its local server for `selftest`), logs every request to `out/dry_run_requests.json` and prints the billable character count. |
| `ALLOWED_TAGS`, `check_tags()` | The 13 supported tags, and a check that fails before any paid request. |
| `cache_key()`, `Cache` | Names each clip by a hash of model, voice, language and text, and renders only what is missing. |
| `load_announcements()` | Reads and checks `announcements.json`. |
| `server_password()` | Reads the server's password from the cache folder, or makes one the first time. |
| `ha_scripts()` | Writes `home_assistant_scripts.yaml`. |
| `prerender()` | Renders every announcement into the cache and writes `index.json`. |
| `Proxy`, `Handler` | The web server: `/health`, `/a/...` and `/say.wav`, with the length limit, hourly cap and fallback. |
| `open_proxy()`, `serve()`, `selftest()` | Start the server for real, or on a spare local port for the self-test. |
| `main()` | Reads the command line and runs `prerender`, `serve` or `selftest`. |

### Step 1: Write the announcements

One entry per announcement, one line per language, and a voice per language. The names become URLs, so keep them to `a-z`, `0-9` and `_`.

```json announcements.json
{
  "voices": {"hi-IN": "Shivani", "ta-IN": "Kalpana"},
  "announcements": {
    "doorbell": {
      "hi-IN": "कोई दरवाज़े पर है। <pauses> कृपया देख लीजिए।",
      "ta-IN": "வாசலில் யாரோ இருக்கிறார்கள். <pauses> தயவுசெய்து பாருங்கள்."
    },
    "medicine": {
      "hi-IN": "<slow> दादी जी, शाम की दवाई का समय हो गया है।",
      "ta-IN": "<slow> பாட்டி, மாலை மாத்திரை சாப்பிடும் நேரம் ஆகிவிட்டது."
    },
    "fallback": {
      "hi-IN": "घर में एक नई सूचना है। कृपया फ़ोन पर देखें।",
      "ta-IN": "வீட்டில் ஒரு புதிய அறிவிப்பு உள்ளது. தயவுசெய்து ஃபோனில் பாருங்கள்."
    }
  }
}
```

The `fallback` entry is special. When the proxy can't render new text (no internet, API down, or over the hourly cap), it plays this line so the house still says something.

### Step 2: Pre-render into the cache

Every tag is checked before anything is sent. Each clip goes to `cache/clips/` under its hash, and anything already there is skipped, so re-running after you add one announcement renders only that one.

```python
def cache_key(text: str, voice: str, language: str) -> str:
    return hashlib.sha256(f"{MODEL}|{voice}|{language}|{text}".encode("utf-8")).hexdigest()[:20]
```

Files are written to a `.part` name and renamed when complete, so a crash or a rate-limit stop never leaves a half clip that looks cached. If the API stops you partway (it returned 429 four times in a row on our first run), run the same command again a minute later and it picks up where it stopped.

Prerender also writes `home_assistant_scripts.yaml`. Pass `--base-url` with the address your speakers can reach and `--media-player` with your speaker's entity ID:

```bash
python announce_proxy.py prerender --base-url http://192.168.1.20:8765 --media-player media_player.kitchen
```

### Step 3: Serve on your network

```bash
python announce_proxy.py serve --port 8765 --host 0.0.0.0
```

The default `--host` is `127.0.0.1`, which only this computer can reach. On any other host, every URL needs `password=`, compared with `hmac.compare_digest`. The proxy answers three URLs:

| URL | What it does | Needs internet |
|---|---|---|
| `/a/hi-IN/doorbell.wav` | A pre-rendered announcement | No |
| `/say.wav?lang=hi-IN&text=...` | Any text; rendered once, then cached | First time only |
| `/health` | Counts of announcements and cached clips; just `{"ok": true}` without the password | No |

Each response has an `X-Cache` header: `hit`, `miss` (just rendered) or `fallback`. `/say.wav` refuses text over 200 characters and unknown tags, and allows at most 30 new phrases an hour (`--max-chars`, `--max-new-per-hour`), so a looping automation can't drain your credits. `--offline` never calls the API at all; the proxy also drops to cache-only on its own if no key is set.

### Step 4: Call it from Home Assistant

Paste the generated scripts into `scripts.yaml` and reload scripts. Each one is a plain `media_player.play_media` call, as shown in [Step 8](#step-8-connect-home-assistant) above. For text that changes, call `script.announce_text_hi` with a `message`; the generated script builds the URL with `{{ message | urlencode }}`.

`selftest` starts the proxy on a spare local port and calls it the way Home Assistant would: a named clip, new text twice (billed once, then a cache hit), and new text with the API switched off, which plays the fallback.

### Command-line options

The script has three subcommands: `prerender`, `serve` and `selftest`.

| Subcommand | Option | Default | Meaning |
|---|---|---|---|
| `prerender` | `--announcements` | `announcements.json` | The announcements file |
| `prerender` | `--cache` | `cache` | Where clips, `index.json` and the YAML go |
| `prerender` | `--base-url` | `http://homeassistant.local:8765` | Where Home Assistant and your speakers reach this proxy |
| `prerender` | `--media-player` | `media_player.living_room_speaker` | The speaker entity in the generated scripts |
| `serve`, `selftest` | `--cache` | `cache` | The cache folder made by `prerender` |
| `serve`, `selftest` | `--max-chars` | `200` | Longest text `/say.wav` accepts |
| `serve`, `selftest` | `--max-new-per-hour` | `30` | Cap on new (billed) phrases per hour |
| `serve` | `--host` | `127.0.0.1` | This computer only. `0.0.0.0` lets speakers on your Wi-Fi fetch clips, with the password |
| `serve` | `--port` | `8765` | The port to listen on |
| `serve` | `--offline` | off | Never call the API; cached clips only |
| `selftest` | `--language` | `hi-IN` | Language to test |
| `selftest` | `--text` | `आरव स्कूल से घर आ गया है।` | The new phrase to test with |

Defaults are found next to the script, so it runs from any folder.

## Security and privacy

- The key is read from `.env` on the proxy only. Home Assistant, the speakers and the generated YAML hold only local URLs with the server's own password, which can't be used with Gnani.
- Other devices need the password in `cache/server_password.txt`. It is sent unencrypted, and Home Assistant may write the addresses in its own logs, so keep the proxy on your home network. Don't port-forward 8765 to the internet; use Home Assistant's own remote access instead.
- **To change the password**, delete `server_password.txt`, run [Step 5](#step-5-make-the-announcements-for-real) again, paste the new scripts into Home Assistant and restart the server.
- Announcement text (names, who is at the door) is sent to the Timbre API the first time it is rendered, and kept in `cache/` after. To forget something said through `/say.wav`, delete its clip from `cache/clips/`; asked for again, it is made (and billed) again. To forget an announcement, take it out of `announcements.json`, delete its clip and run prerender. If you only delete the clip, the server plays the fallback line instead.

## Cost

You pay once per unique sentence. Gnani charges ₹18 per 10,000 characters, and tags count as characters. The sample's 14 clips (7 announcements in 2 languages) cost 739 characters, about ₹1.33. Replaying them costs nothing, with or without internet. The self-test adds 25 characters for one new phrase, and only on its first run. A household that makes 50 new names or messages a month at about 30 characters each adds roughly 1,500 characters a month, about ₹2.70. [Step 4](#step-4-test-it-for-free) tells you the exact count for your own announcements before you spend anything.

| Service | What it does | Price | Limit |
|---|---|---|---|
| Timbre 3 (`timbre-v3.0`) | Text to speech | ₹18 per 10,000 characters (₹1.80 per 1,000) | 60 requests a minute |

The 60-a-minute limit is why a first prerender of many clips can stop partway with `429`: run the same command again a minute later.

Rates are from [app.gnani.ai](https://app.gnani.ai) as of 25 Nov 2026 and can change, so check there before you plan a budget.

> **Last tested:** 23 Nov 2026 with `timbre-v3.0`, Python 3.14. Proxy, caching and fallback tested live on a laptop; not yet tested inside Home Assistant or on a real smart speaker.

## Next steps

Other Timbre cookbooks that build on this one:

- **Talking toy on Raspberry Pi**, to play pre-rendered clips from GPIO buttons on a Pi speaker
- **Audio host for a quiz app**, another render-once, manifest-driven app
- **Payment soundbox for small shops**, for announcements of any amount, spoken live online or built from stored phrases offline

<details>
<summary><strong>Full script</strong> (the whole of announce_proxy.py, for reading on the web)</summary>

```python announce_proxy.py
"""A caching announcement proxy for Home Assistant: the API key stays here, common clips play offline.

Pre-render the common announcements once (needs internet and a Gnani API key):
    python3 announce_proxy.py prerender --announcements announcements.json --cache cache

Serve them on your home network (cached clips keep working with no internet):
    python3 announce_proxy.py serve --cache cache --port 8765 --host 0.0.0.0

Check the whole round trip without Home Assistant:
    python3 announce_proxy.py selftest --cache cache
"""

from __future__ import annotations

import argparse
import hashlib
import hmac
import io
import json
import os
import re
import secrets
import threading
import time
import urllib.error
import urllib.parse
import urllib.request
import wave
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path


# --- gnani-key:start ---
def load_key() -> None:
    """Read .env from this folder, or the main folder. An empty GNANI_API_KEY there doesn't hide the key in the
    main folder's .env. A key already set in the terminal is used first, and a note says so if .env has another."""
    import sys

    from dotenv import dotenv_values, load_dotenv

    terminal = os.getenv("GNANI_API_KEY", "").strip()
    files = [folder / ".env" for folder in Path(__file__).resolve().parents if (folder / ".env").is_file()]
    if files:
        load_dotenv(files[0])  # the nearest .env gives every setting; only the key can come from one further up
    saved = next((key for f in files if (key := (dotenv_values(f).get("GNANI_API_KEY") or "").strip())), "")
    if saved and not terminal:
        os.environ["GNANI_API_KEY"] = saved
    elif saved and saved != terminal and not os.getenv("TIMBRE_DRY_RUN"):
        print("Note: using the GNANI_API_KEY set in this terminal, not the one in .env. To use .env instead, run "
              "Remove-Item Env:GNANI_API_KEY (Windows) or unset GNANI_API_KEY (Mac), then try again.", file=sys.stderr)
# --- gnani-key:end ---


load_key()

# Default files live next to this script, so it works from any folder.
HERE = Path(__file__).resolve().parent

# --- timbre-client:start ---
MODEL = "timbre-v3.0"  # Timbre 3 model ID, kept in sync from tools/tags.json
API_URL = "https://api.vachana.ai/api/v1/tts/inference"
SPEEDS = (0.8, 1.0, 1.2)  # the only speeds Timbre 3 supports; anything between is rounded to one of these
TRIES = 4  # one request plus up to 3 retries when the API sends empty audio or a temporary error
VOICES = ("Avinash", "Shivani", "Lakshmi", "Kalpana", "Shubham", "Prakash", "Devansh", "Yashraj", "Chetana", "Vasudha", "Harshad", "Riyaa", "Tarika")  # kept in sync from tools/tags.json


class TimbreError(RuntimeError):
    """The Timbre API returned an error."""


def AudioConfig(sample_rate: int = 48000, encoding: str = "linear_pcm", container: str = "wav") -> dict:
    """Output format for a request. Defaults to 16-bit mono WAV."""
    return {"sample_rate": sample_rate, "encoding": encoding, "num_channels": 1,
            "sample_width": 2, "container": container}


def fix_wav_header(data: bytes) -> bytes:
    """Write the real length into a WAV header.

    The API streams WAVs whose header says the length is unknown (0xFFFFFFFF), so
    players and Python's wave module report about 25 hours. The audio is complete;
    only the header is wrong. Rewriting it makes every clip report its true length.
    """
    import struct

    if data[:4] != b"RIFF" or data[8:12] != b"WAVE":
        return data  # not a WAV (OGG and so on): leave it alone
    fmt, pcm, pos = None, None, 12
    while pos + 8 <= len(data):
        chunk_id, size = data[pos:pos + 4], struct.unpack("<I", data[pos + 4:pos + 8])[0]
        body = pos + 8
        if chunk_id == b"fmt ":
            fmt = data[body:body + size]
        elif chunk_id == b"data":
            end = body + size
            if size in (0, 0xFFFFFFFF) or end > len(data):  # unknown length: the data runs to the end
                end = len(data)
            pcm = data[body:end]
            break
        pos = body + size + (size & 1)
    if fmt is None or pcm is None or len(fmt) < 16:
        return data
    block_align = struct.unpack("<H", fmt[12:14])[0] or 1
    pcm = pcm[:len(pcm) - len(pcm) % block_align]  # whole frames only
    chunks = b"fmt " + struct.pack("<I", len(fmt)) + fmt + b"data" + struct.pack("<I", len(pcm)) + pcm
    return b"RIFF" + struct.pack("<I", 4 + len(chunks)) + b"WAVE" + chunks


def run(main) -> None:
    """Run a script's main(). A failure prints one clear line instead of a traceback."""
    import sys

    try:
        main()
    except (TimbreError, ValueError, OSError, EOFError, KeyError) as err:
        if isinstance(err, KeyError):
            message = f"Missing field {err} in an input file. Check that file for a missing or misspelled name."
        elif isinstance(err, FileNotFoundError) and err.filename:
            message = f"File not found: {err.filename}"
        else:
            message = str(err)
        sys.exit(f"Error: {message}")
    except KeyboardInterrupt:
        sys.exit("Stopped.")
    except Exception as err:  # errors from add-on libraries: one line instead of a traceback
        library = type(err).__module__.split(".")[0]
        if library == "openai":
            sys.exit(f"Error from the LLM (Evon or the model in LLM_BASE_URL): {err}. "
                     "Check GNANI_API_KEY, or LLM_API_KEY and LLM_BASE_URL in .env.")
        if library == "wave":
            sys.exit(f"Error: could not read a WAV file ({err}). Use a 16-bit PCM .wav file.")
        raise


def keep_sample(out, default, force: bool) -> None:
    """Refuse to replace a sample file or folder this cookbook ships with, unless --force is given."""
    out, default = Path(out), Path(default)
    if not force and out.exists() and out.resolve() == default.resolve():
        raise ValueError(f"{out.name} is the sample that comes with this cookbook, so it was not replaced. "
                         f"Pass --out with a new name (for example --out out/{out.name}), or add --force to replace it.")


class TimbreClient:
    """Minimal client for the Timbre 3 REST endpoint."""

    def __init__(self, api_key: str | None = None, timeout: int = 60):
        key = (api_key or os.getenv("GNANI_API_KEY", "")).strip().strip("\"'").strip()
        if not key:
            raise TimbreError("Set GNANI_API_KEY in your environment or in a .env file.")
        if not os.getenv("TIMBRE_DRY_RUN") and (not key.startswith("vach_") or any(c.isspace() for c in key)):
            raise TimbreError("GNANI_API_KEY should start with vach_ and have no spaces or extra characters. "
                              "Paste the key into .env exactly as shown at https://app.gnani.ai, with nothing around it.")
        self.api_key = key
        self.timeout = timeout

    def synthesize(self, text: str, *, voice: str, language: str, model: str = MODEL,
                   speed: float | None = None, audio_config: dict | None = None,
                   output_file: str | Path | None = None) -> bytes:
        import requests  # imported here so offline scripts (the Pi player) don't need it

        if voice not in VOICES:  # names are case-sensitive; checking here avoids a half-finished paid run
            raise TimbreError(f"'{voice}' is not a voice this cookbook uses. Choose one of: {', '.join(VOICES)}.")

        if speed is not None and speed not in SPEEDS:
            raise TimbreError(f"Speed {speed} is not supported. Use {', '.join(map(str, SPEEDS))}.")

        config = audio_config or AudioConfig()
        body = {"text": text, "model": model, "voice": voice, "language": language, "audio_config": config}
        if speed is not None:
            body["speed"] = speed
        import sys
        import time

        is_wav = config.get("container", "wav") == "wav"
        for attempt in range(1, TRIES + 1):
            try:
                response = requests.post(
                    API_URL,
                    headers={"X-API-Key-ID": self.api_key, "Content-Type": "application/json"},
                    json=body,
                    timeout=self.timeout,
                )
            except requests.RequestException as err:
                raise TimbreError(f"Could not reach the Timbre API: {err}") from None
            if response.status_code != 200 and response.status_code != 429 and response.status_code < 500:
                try:
                    detail = response.json().get("message") or response.text
                except ValueError:
                    detail = response.text
                hint = " Check GNANI_API_KEY." if response.status_code in (401, 403) else ""
                raise TimbreError(f"Timbre API returned {response.status_code}: {detail.strip()}{hint}")
            # The API sometimes answers 200 with an empty WAV (header only, no sound), or a
            # temporary 429/5xx. Both usually work on the next request, so ask again.
            if response.status_code != 200:
                problem = f"the API returned {response.status_code}"
            elif len(response.content) <= (44 if is_wav else 0):
                problem = "the API sent back empty audio"
            else:
                break
            if attempt == TRIES:
                raise TimbreError(f"{problem[0].upper()}{problem[1:]} on all {TRIES} tries for: {text[:40]!r}. Try again in a minute.")
            wait = 2 * attempt
            print(f"  Retrying ({attempt} of {TRIES - 1}): {problem}. Sending the same request again in {wait}s, "
                  f"so this line takes a little longer.", file=sys.stderr)
            time.sleep(wait)
        audio = response.content
        if is_wav:
            audio = fix_wav_header(audio)
        if output_file is not None:
            Path(output_file).parent.mkdir(parents=True, exist_ok=True)
            Path(output_file).write_bytes(audio)
        return audio
# --- timbre-client:end ---

AUDIO = AudioConfig(sample_rate=24000)  # clear on smart speakers, small enough to cache thousands of clips

# --- timbre-tags:start ---
ALLOWED_TAGS = {
    # Laughter
    "giggle", "laugh",
    # Breath
    "sigh", "exhales", "sniffles", "yawns", "coughs", "clears throat",
    # Vocal
    "whispers", "shouting", "excited",
    # Pacing
    "slow",
    # Silence
    "pauses",
}
# --- timbre-tags:end ---
TAG_RE = re.compile(r"<([^<>\n]+)>")


def check_tags(text: str) -> None:
    """Fail fast on tags the API would silently drop."""
    unknown = sorted({t for t in TAG_RE.findall(text) if t not in ALLOWED_TAGS})
    if unknown:
        raise ValueError(
            f"Unknown audio tag(s) {unknown} in {text[:60]!r}. "
            "The API strips unknown tags without an error, so fix them first."
        )


def cache_key(text: str, voice: str, language: str) -> str:
    """Same text, voice, language and model always map to the same file, so it is rendered only once."""
    return hashlib.sha256(f"{MODEL}|{voice}|{language}|{text}".encode("utf-8")).hexdigest()[:20]


def seconds(audio: bytes) -> float:
    with wave.open(io.BytesIO(audio)) as w:
        return w.getnframes() / w.getframerate()


class Cache:
    """Clips on disk under cache/clips/, named by cache_key(). Renders only what is missing."""

    def __init__(self, folder: Path, client: TimbreClient | None):
        self.folder = folder
        self.client = client  # None means cache-only: nothing new is ever sent to the API
        self.lock = threading.Lock()
        self.billable = 0

    def path(self, key: str) -> Path:
        return self.folder / "clips" / f"{key}.wav"

    def get(self, text: str, voice: str, language: str) -> tuple[Path, bool]:
        """Return (clip path, was it already cached). Raises TimbreError if it must render and can't."""
        key = cache_key(text, voice, language)
        path = self.path(key)
        if path.exists():
            return path, True
        with self.lock:  # two requests for the same new phrase render it once
            if path.exists():
                return path, True
            if self.client is None:
                raise TimbreError("not cached, and the proxy is running cache-only")
            audio = self.client.synthesize(text, voice=voice, model=MODEL, language=language,
                                           audio_config=AUDIO)
            tmp = path.with_suffix(".part")
            tmp.parent.mkdir(parents=True, exist_ok=True)
            tmp.write_bytes(audio)
            tmp.replace(path)  # a half-written file never looks like a cached clip
            self.billable += len(text)
            return path, False


def load_announcements(path: Path) -> dict:
    config = json.loads(path.read_text(encoding="utf-8"))
    for language, voice in config["voices"].items():
        if voice not in VOICES:  # otherwise a typo only shows up after earlier announcements are paid for
            raise ValueError(f"'{voice}' ({language} in {path.name}) is not a voice this cookbook uses. Choose one of: {', '.join(VOICES)}.")
    for name, by_language in config["announcements"].items():
        if not re.fullmatch(r"[a-z0-9_]+", name):
            raise ValueError(f"Announcement name {name!r} should use only a-z, 0-9 and _ (it becomes a URL).")
        for language, text in by_language.items():
            if language not in config["voices"]:
                raise ValueError(f"{name}: no voice set for {language} in 'voices'.")
            check_tags(text)
    return config


def server_password(folder: Path) -> str:
    """The password every web address needs when the server is open to your network. Made once, then kept."""
    path = folder / "server_password.txt"
    password = path.read_text(encoding="utf-8-sig").strip() if path.exists() else ""
    if not password:
        password = secrets.token_urlsafe(12)
        folder.mkdir(parents=True, exist_ok=True)
        path.write_text(password + "\n", encoding="utf-8")
        print(f"Made a password for the server and saved it in {path}: {password}")
    if len(password) < 8:
        raise ValueError(f"The password in {path} is too short. Use at least 8 letters or numbers, "
                         "or delete the file to get a new one.")
    return password


def ha_scripts(index: dict, base_url: str, media_player: str, password: str) -> str:
    """Home Assistant scripts.yaml: one script per announcement and language, plus one for any text."""
    out = ["# Generated by announce_proxy.py. Paste into scripts.yaml (or under script: in configuration.yaml).",
           "# The password in each URL is the proxy's own. The Gnani API key stays on the proxy.", ""]
    password = urllib.parse.quote(password, safe="")

    def play(url: str) -> list[str]:
        return ["  sequence:",
                "    - action: media_player.play_media",
                "      target:",
                f"        entity_id: {media_player}",
                "      data:",
                f'        media_content_id: "{url}"',
                "        media_content_type: music", ""]

    for entry in index["announcements"].values():
        script_id = f"announce_{entry['name']}_{entry['language'][:2]}"
        out += [f"{script_id}:", f'  alias: "Announce: {entry["name"]} ({entry["language"]})"']
        out += play(f"{base_url}/a/{entry['language']}/{entry['name']}.wav?password={password}")
    for language in index["voices"]:
        out += [f"announce_text_{language[:2]}:", f'  alias: "Announce any text ({language})"',
                "  fields:", "    message:", "      description: What to say", "      required: true"]
        out += play(f"{base_url}/say.wav?password={password}&lang={language}&text={{{{ message | urlencode }}}}")
    return "\n".join(out)


def prerender(args) -> None:
    config = load_announcements(args.announcements)
    cache = Cache(args.cache, TimbreClient())
    password = server_password(args.cache)
    index = {"model": MODEL, "voices": config["voices"], "announcements": {}}
    rendered = 0
    for name, by_language in config["announcements"].items():
        for language, text in by_language.items():
            path, was_cached = cache.get(text, config["voices"][language], language)
            length = seconds(path.read_bytes())
            if length < 0.3:
                raise TimbreError(f"{language}/{name} came back {length:.2f} s long. Delete {path} and run again.")
            rendered += not was_cached
            index["announcements"][f"{language}/{name}"] = {
                "name": name, "language": language, "voice": config["voices"][language],
                "text": text, "file": f"clips/{path.name}", "seconds": round(length, 2)}
            status = "cached  " if was_cached else "rendered"
            print(f"  {status}  {language}/{name:<16} {length:4.1f} s  {text[:44]}")
    args.cache.mkdir(parents=True, exist_ok=True)
    (args.cache / "index.json").write_text(json.dumps(index, ensure_ascii=False, indent=2), encoding="utf-8")
    yaml_path = args.cache / "home_assistant_scripts.yaml"
    yaml_path.write_text(ha_scripts(index, args.base_url.rstrip("/"), args.media_player, password), encoding="utf-8")
    print(f"Rendered {rendered} new clip(s), {len(index['announcements']) - rendered} already cached.")
    print(f"Saved {args.cache}/index.json and {yaml_path.name}. Billable characters: {cache.billable}")


class Proxy(ThreadingHTTPServer):
    daemon_threads = True
    request_queue_size = 128  # the usual 5 is too few when every speaker asks at the same moment

    def __init__(self, address, cache: Cache, index: dict, max_chars: int, max_new_per_hour: int,
                 password: str | None = None):
        super().__init__(address, Handler)
        self.cache, self.index = cache, index
        self.max_chars, self.max_new_per_hour = max_chars, max_new_per_hour
        self.password = password  # None: only this computer can reach the server, so none is needed
        self.recent_renders: dict[str, float] = {}  # phrase key: when it was made
        self.limit_lock = threading.Lock()

    def take_slot(self, key: str) -> bool:
        """Reserve one of this hour's new phrases before it is made, so requests arriving together can't pass the limit.
        The same phrase asked for several times at once (one per speaker) is made once, so it takes one slot."""
        with self.limit_lock:
            now = time.time()
            self.recent_renders = {k: t for k, t in self.recent_renders.items() if t > now - 3600}
            if key not in self.recent_renders:
                if len(self.recent_renders) >= self.max_new_per_hour:
                    return False
                self.recent_renders[key] = now
            return True

    def finish(self, key: str, made: bool) -> None:
        """Count a phrase that was made; give the slot back if it wasn't."""
        with self.limit_lock:
            if made:
                self.recent_renders[key] = time.time()
            else:
                self.recent_renders.pop(key, None)


class Handler(BaseHTTPRequestHandler):
    server: Proxy

    def log_message(self, *_):  # the default log prints every URL; we print one short line per clip instead
        pass

    def send_clip(self, path: Path, status: str) -> None:
        data = path.read_bytes()
        self.send_response(200)
        self.send_header("Content-Type", "audio/wav")
        self.send_header("Content-Length", str(len(data)))
        self.send_header("X-Cache", status)
        self.end_headers()
        self.wfile.write(data)

    def send_json(self, answer: dict) -> None:
        body = json.dumps(answer).encode()
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def fail(self, code: int, message: str) -> None:
        body = json.dumps({"error": message}, ensure_ascii=False).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)
        print(f"  {code}  {message}")

    def do_GET(self) -> None:
        url = urllib.parse.urlsplit(self.path)
        index, cache = self.server.index, self.server.cache
        query = urllib.parse.parse_qs(url.query)
        given = query.get("password", [""])[0].encode("utf-8")
        allowed = self.server.password is None or hmac.compare_digest(given, self.server.password.encode("utf-8"))
        if url.path == "/health" and not allowed:  # enough to see that the server is reachable, and nothing more
            return self.send_json({"ok": True})
        if not allowed:
            return self.fail(401, "Wrong or missing password. Add ?password=... from server_password.txt to the address.")
        if url.path == "/health":
            ready = sum((cache.folder / e["file"]).is_file() for e in index["announcements"].values())
            return self.send_json({"ok": True, "announcements": ready, "missing": len(index["announcements"]) - ready,
                               "cached_clips": len(list((cache.folder / "clips").glob("*.wav"))),
                               "live": cache.client is not None})

        named = re.fullmatch(r"/a/([a-z]{2}-[A-Z]{2})/([a-z0-9_]+)\.wav", url.path)
        if named:  # a pre-rendered announcement: always served from disk, works offline
            entry = index["announcements"].get(f"{named[1]}/{named[2]}")
            if not entry:
                return self.fail(404, f"No announcement {named[2]!r} in {named[1]}. Run prerender after editing announcements.json.")
            if not (cache.folder / entry["file"]).is_file():  # deleted by hand, for example
                return self.fallback(named[1], f"the clip for {named[2]} is gone; run prerender to make it again")
            print(f"  hit       {named[1]}/{named[2]}")
            return self.send_clip(cache.folder / entry["file"], "hit")

        if url.path != "/say.wav":
            return self.fail(404, "Use /a/{language}/{name}.wav, /say.wav?lang=..&text=.. or /health")

        # Any text, for messages that change (names, guests, deliveries). Cached after the first time.
        text = " ".join(query.get("text", [""])[0].split())
        language = query.get("lang", ["hi-IN"])[0]
        voice = index["voices"].get(language)
        if not text or not voice:
            return self.fail(400, f"Send text= and a lang= the proxy has a voice for: {', '.join(index['voices'])}")
        if len(text) > self.server.max_chars:
            return self.fail(400, f"Text is {len(text)} characters; the limit is {self.server.max_chars}.")
        try:
            check_tags(text)
        except ValueError as err:
            return self.fail(400, str(err))

        key = cache_key(text, voice, language)
        if not cache.path(key).exists() and not self.server.take_slot(key):
            return self.fallback(language, f"over {self.server.max_new_per_hour} new phrases this hour")
        try:
            path, was_cached = cache.get(text, voice, language)
        except TimbreError as err:  # no internet, API down, or cache-only: say the generic line instead
            self.server.finish(key, made=False)
            return self.fallback(language, str(err))
        except Exception:  # anything else, such as a full disk
            self.server.finish(key, made=False)
            raise
        if not was_cached:
            self.server.finish(key, made=True)
        status = "hit" if was_cached else "miss"
        print(f"  {status:<8}  {language}  {len(text):3d} chars  {text[:44]}")
        self.send_clip(path, status)

    def fallback(self, language: str, reason: str) -> None:
        entry = self.server.index["announcements"].get(f"{language}/fallback")
        if not entry or not (self.server.cache.folder / entry["file"]).is_file():
            return self.fail(503, f"No clip to play ({reason}) and no 'fallback' clip for {language}.")
        print(f"  fallback  {language}  ({reason[:70]})")
        self.send_clip(self.server.cache.folder / entry["file"], "fallback")


def open_proxy(args, host: str, port: int, live: bool, password: str | None = None) -> Proxy:
    index_path = args.cache / "index.json"
    if not index_path.exists():
        raise ValueError(f"{index_path} not found. Run prerender first.")
    index = json.loads(index_path.read_text(encoding="utf-8"))
    client = None
    if live:
        try:
            client = TimbreClient()
        except TimbreError as err:
            print(f"No usable API key ({err}). Serving cached clips only.")
    return Proxy((host, port), Cache(args.cache, client), index, args.max_chars, args.max_new_per_hour, password)


def serve(args) -> None:
    private = args.host in ("127.0.0.1", "localhost")  # only programs on this computer can connect
    if not (args.cache / "index.json").exists():
        raise ValueError(f"{args.cache / 'index.json'} not found. Run prerender first.")
    password = None if private else server_password(args.cache)
    proxy = open_proxy(args, args.host, args.port, live=not args.offline, password=password)
    mode = "live + cache" if proxy.cache.client else "cache only"
    print(f"Serving {len(proxy.index['announcements'])} announcements on http://{args.host}:{args.port} ({mode}). "
          "Ctrl+C to stop.")
    if private:
        print("Only this computer can reach it. For speakers on your Wi-Fi, stop it and add --host 0.0.0.0")
    else:
        print(f"Every address needs the password in {args.cache / 'server_password.txt'}, like this: ...wav?password=...")
        scripts = args.cache / "home_assistant_scripts.yaml"
        if not scripts.exists() or urllib.parse.quote(password, safe="") not in scripts.read_text(encoding="utf-8"):
            print("The Home Assistant scripts don't have this password yet. Run prerender again and paste them in again.")
    try:
        proxy.serve_forever()
    finally:
        print(f"Stopped. Billable characters this session: {proxy.cache.billable}")


def selftest(args) -> None:
    """Start the proxy on a spare local port and call it the way Home Assistant would."""
    proxy = open_proxy(args, "127.0.0.1", 0, live=True)
    threading.Thread(target=proxy.serve_forever, daemon=True).start()
    base = f"http://127.0.0.1:{proxy.server_address[1]}"
    language = args.language

    def fetch(path: str) -> tuple[str, float]:
        try:
            with urllib.request.urlopen(base + path, timeout=90) as response:
                return response.headers["X-Cache"], seconds(response.read())
        except urllib.error.HTTPError as err:
            raise TimbreError(f"{path} returned {err.code}: {err.read().decode('utf-8', 'replace')}") from None

    say = "/say.wav?" + urllib.parse.urlencode({"lang": language, "text": args.text})
    checks = [("named announcement", f"/a/{language}/doorbell.wav"),
              ("new text, first time", say),
              ("same text again", say)]
    try:
        for label, path in checks:
            status, length = fetch(path)
            print(f"  {label:<22} {status:<8} {length:4.1f} s")
        live_client, proxy.cache.client = proxy.cache.client, None  # pretend the internet is down
        status, length = fetch("/say.wav?" + urllib.parse.urlencode(
            {"lang": language, "text": f"{args.text} ({time.time():.0f})"}))
        proxy.cache.client = live_client
        print(f"  {'internet down':<22} {status:<8} {length:4.1f} s")
    finally:
        proxy.shutdown()
    print(f"Self-test passed against {args.cache}. Billable characters: {proxy.cache.billable}")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = parser.add_subparsers(dest="mode", required=True)

    p = sub.add_parser("prerender", help="render every announcement once into the cache")
    p.add_argument("--announcements", type=Path, default=HERE / "announcements.json")
    p.add_argument("--cache", type=Path, default=HERE / "cache")
    p.add_argument("--base-url", default="http://homeassistant.local:8765",
                   help="where Home Assistant and your speakers reach this proxy")
    p.add_argument("--media-player", default="media_player.living_room_speaker")

    for name in ("serve", "selftest"):
        s = sub.add_parser(name)
        s.add_argument("--cache", type=Path, default=HERE / "cache")
        s.add_argument("--max-chars", type=int, default=200, help="longest text /say.wav accepts")
        s.add_argument("--max-new-per-hour", type=int, default=30, help="cap on new (billed) phrases per hour")
        if name == "serve":
            s.add_argument("--host", default="127.0.0.1", help="this computer only; 0.0.0.0 lets speakers on your "
                           "Wi-Fi fetch clips, with the password")
            s.add_argument("--port", type=int, default=8765)
            s.add_argument("--offline", action="store_true", help="never call the API; cached clips only")
        else:
            s.add_argument("--language", default="hi-IN")
            s.add_argument("--text", default="आरव स्कूल से घर आ गया है।")
    args = parser.parse_args()
    {"prerender": prerender, "serve": serve, "selftest": selftest}[args.mode](args)


if __name__ == "__main__":
    run(main)
```

</details>
