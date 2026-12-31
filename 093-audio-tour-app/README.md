# Make an audio tour app for phones in Hindi and English

> **Reading this in VS Code, Notepad or TextEdit?** You're looking at the raw text, full of symbols like `#`, `**`, `|` and `` ``` ``. In **VS Code**, press **Ctrl + Shift + V** (Mac: **Cmd + Shift + V**) to see the formatted page, with real headings, bold text, tables and clickable links. On GitHub the page is formatted automatically.

Make an audio tour app (a self-guided audio guide) for a museum, campus or old building. Visitors open a web page or scan a QR code, and hear each stop in Hindi or English, voiced once by Timbre 3, Gnani's text-to-speech service.

> **Hear the result first:** open [sample.mp3](sample.mp3). It is 57 seconds: stop 1 in Hindi, the same stop in English, then stop 4 in Hindi. The words are in [tour.json](tour.json).

![Two phone screens: the list of numbered stops in English, and stop 2 open in Hindi with a play button, a position bar and the words](tour.png)

| | |
|---|---|
| **Time needed** | About 20 minutes the first time, plus 10 to put it online |
| **Difficulty** | Beginner, no coding needed |
| **Languages of the sample** | Hindi and English. See [Which languages does this work with?](#which-languages-does-this-work-with) |
| **What else you need** | A web browser. To put the tour online: a web host, such as a free GitHub account. |

## Contents

1. [What this does, in plain words](#what-this-does-in-plain-words)
2. [Why it uses QR codes, not the phone's location](#why-it-uses-qr-codes-not-the-phones-location)
3. [Which languages does this work with?](#which-languages-does-this-work-with)
4. [What's in this folder](#whats-in-this-folder)
5. [Before you start (one time only)](#before-you-start-one-time-only)
6. [How to copy the commands in this guide](#how-to-copy-the-commands-in-this-guide)
7. [Run it, step by step](#run-it-step-by-step)
8. [Make it your own](#make-it-your-own)
9. [Put the tour online](#put-the-tour-online)
10. [Does it work with no signal inside the building?](#does-it-work-with-no-signal-inside-the-building)
11. [If something goes wrong](#if-something-goes-wrong)
12. [How it works, in one picture](#how-it-works-in-one-picture)
13. [For developers: how the code works](#for-developers-how-the-code-works)
14. [Before you open it to visitors](#before-you-open-it-to-visitors)
15. [Next steps](#next-steps)
16. [Common questions](#common-questions)

## What this does, in plain words

An **audio tour** is a guide in your pocket. You stand at a numbered stop, press play, and a voice tells you what you're looking at.

The sample is *Morpankhi Baoli* (मोरपंखी बावड़ी, "the peacock-feather stepwell"). **The place and its stories are made up**, and the page says so to visitors.

**You give it one small file:**

| File | What's in it | Example from the sample |
|---|---|---|
| [tour.json](tour.json) | The title, the voices, and the words for each stop in each language | Stop 4: "This is the lowest part of the well. Look up." |

**Timbre 3** reads each stop aloud once. Your computer turns the sound into small MP3 files and builds the page.

**You get:**

| You get | What it is |
|---|---|
| `site` | A folder with the whole tour: one web page and its sound files. You put this folder online. |
| `signs.html` | A page to print, with a QR code for every stop |

**What a visitor can do:**

- Pick a stop from the list, or scan its QR code to open it.
- Switch between Hindi and English at any time.
- Read the words of every stop, which helps in a noisy place or for someone who can't hear the voice.
- Tap **Next stop**, and see which stops they have heard.
- Close the page and carry on later from the same second, in the same browser.
- Save the tour before going in, for use without signal ([limits](#does-it-work-with-no-signal-inside-the-building)).

Visitors need no key, no account and no app store. The voices are already made, so a visit never calls Gnani, however many people come.

## Why it uses QR codes, not the phone's location

Some tour apps use GPS to guess the nearest stop. This one doesn't, and it works fully without it:

- **GPS is too rough for stops this close.** A phone is typically accurate to about 5 metres under open sky, and worse near walls or indoors ([GPS.gov](https://www.gps.gov/gps-accuracy)). In a small building, the next stop can be nearer than that.
- **A QR code is exact.** It opens stop 3 only when the visitor is at the sign for stop 3.
- **There is less to go wrong.** Browsers give a location only on an `https://` address or on your own computer (`localhost`), and only if the visitor agrees.

GPS suits a long outdoor walk, with stops 50 metres or more apart. You would have to add that yourself.

## Which languages does this work with?

Timbre 3 reads the words you write in each language. This audio tour was tested in Hindi and English. Nothing is translated for you.

| Language in [tour.json](tour.json) | Write the text in | What to expect |
|---|---|---|
| `hi-IN` and `en-IN` | Hindi script and English | **Recommended.** This is what the sample uses and what was tested. |
| `mr-IN`, `ta-IN`, `bn-IN` or another Indian language | That language, in its own script | **Not tested.** The buttons on the page stay in English until you translate them ([how](#add-a-language)). |

**A stop can have one language only.** Stop 5 of the sample is only in Hindi. An English visitor sees "This stop is only in Hindi" and can still play it.

**Why Hindi script and not English letters?** The voice reads exactly what you write. The same words typed in English letters ("seedhiyan neeche jaati hain") can be read in more than one way. **Hindi typed in English letters is not recommended, and not tested.**

> **Tip: typing in Hindi script without a Hindi keyboard.** Use [Google Input Tools](https://www.google.com/inputtools/try/) or the Hindi keyboard built into Windows, Mac or your phone. You type `darwaza` in English letters and it turns into `दरवाज़ा` as you go. Paste the result into your file.

## What's in this folder

| File | What it is | Do you need to change it? |
|---|---|---|
| [make_tour.py](make_tour.py) | **The program itself.** You run this. | Only for a slower or faster voice ([how](#change-the-voice)) |
| [dry_run.py](dry_run.py) | **The tester.** Runs the program against a pretend Gnani service, so nothing is sent to Gnani ([Step 4](#step-4-do-a-test-run)). | No |
| [tour.json](tour.json) | **Your tour:** the title, voices and stops. | **Yes**, to use your own ([how](#write-your-own-tour)) |
| [tour_template.html](tour_template.html) | The empty phone page that the program fills in. | Only to change colours or button words |
| [signs_template.html](signs_template.html) | The empty page for the printed signs. | No |
| [sw.js](sw.js) | The part that opens a saved tour with no signal. | No |
| [.env.example](.env.example) | **A template for your private API key.** You copy it to a file called `.env`. | **Yes, once** ([Step 3](#step-3-add-your-api-key)) |
| [requirements.txt](requirements.txt) | The list of Python add-ons this program needs. | No |
| [sample.mp3](sample.mp3), [tour.png](tour.png) | What the result sounds and looks like. | No |
| `out/` | Appears after your first run. Your tour is saved here. | No |
| `.venv/` | Appears after [Step 1](#step-1-make-a-private-python-space). Python's private copy of the add-ons. | No |

**Everything you need is in this folder.** You don't need any other folder or download besides Python, the add-ons from [Step 2](#step-2-install-the-add-ons) and your API key.

## Before you start (one time only)

You need Python, an API key and a terminal. If you have already done this for another cookbook, go straight to [How to copy the commands](#how-to-copy-the-commands-in-this-guide).

### 1. Python 3.10 or newer

Python is the language this program is written in.

- **Windows:** download it from [python.org/downloads](https://www.python.org/downloads/). When the installer opens, **tick "Add python.exe to PATH"** at the bottom before you click **Install**.
- **Mac:** download it from [python.org/downloads](https://www.python.org/downloads/) and run the installer.

### 2. A Gnani API key

This is a password that lets the program use Gnani's voices through your account. Sign up at [app.gnani.ai](https://app.gnani.ai) and copy your key. It starts with `vach_`. **Steps 1 to 4 work without a real key**, so you can try the test run first.

### 3. A terminal open in this folder

A **terminal** is a window where you type commands. On Windows it is called **PowerShell**; on a Mac it is called **Terminal**.

- **Windows:** open this folder (`093-audio-tour-app`) in File Explorer. Click the address bar at the top, type `powershell` and press **Enter**. A blue or black window opens, already inside this folder.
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

This creates a folder called `.venv` that keeps this program's add-ons (ready-made Python code it uses, listed in [requirements.txt](requirements.txt)) separate from the rest of your computer.

**1a. Create the space** (only once; it prints nothing when it works):

**Windows:**

```powershell
python -m venv .venv
```

**Mac:**

```bash
python3 -m venv .venv
```

**1b. Switch it on** (this is called "activating" it):

**Windows:** PowerShell blocks this command by default, so first run **one** of these two. If you are not sure, use Option A. If you already ran Option B before, go straight to the command that switches it on.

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

This reads [requirements.txt](requirements.txt) and downloads what's listed. It takes under a minute.

**You should see** a line starting with `Successfully installed`. A `[notice] A new release of pip is available` line after it is safe to ignore.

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

**3c. Paste your key** right after the `=` sign. The file already has a line `GNANI_API_KEY=`; when you're done it looks like this (with your real key):

```text
GNANI_API_KEY=vach_abc123yourkeyhere
```

No quotes and no spaces. No key yet? Leave it empty for now and add it before Step 5. **Save the file and close the editor**, then go back to the terminal.

> **Mac:** files that start with a dot are hidden. Press **Cmd + Shift + .** in Finder to see them.

### Step 4: Do a test run

This runs the whole program against a pretend version of Gnani's service. **Nothing is sent to Gnani.** It tells you how many characters a real run would use.

**Windows:**

```powershell
python dry_run.py make_tour.py make --out out/test_tour
```

**Mac:**

```bash
python3 dry_run.py make_tour.py make --out out/test_tour
```

**You should see** one line per stop and language, then a summary. In this box, `...` stands for lines left out:

```text
    1  hi-IN    21.8s  voiced now     मोर वाला दरवाज़ा
    1  en-IN    24.6s  voiced now     The peacock gate
    2  hi-IN    17.4s  voiced now     लंबी सीढ़ियाँ
    ...
    5  hi-IN    17.3s  voiced now     चौकीदार की कहानी
Saved a tour of 5 stop(s) in 2 language(s) to out\test_tour\site (170 s of audio, 1.4 MB). Characters: 2122
[dry run] 9 request(s), 2122 characters
```

(On a Mac, folders are shown with `/`, as in `out/test_tour/site`.) The numbers count what a real run would send.

This tour beeps instead of speaking, and its page says that it is a test. That's expected. To look at it, run the command in [Step 6](#step-6-open-your-tour) with `--out out/test_tour` added at the end.

### Step 5: Run it for real

**Where to type this:** in the same terminal window as Steps 1 to 4. Check the line still starts with `(.venv)`. If you closed the window, open a new terminal in this folder ([how](#3-a-terminal-open-in-this-folder)) and run [Step 1b](#step-1-make-a-private-python-space) first. This step uses the real key you saved in [Step 3](#step-3-add-your-api-key), and credits from your Gnani account.

**Windows:**

```powershell
python make_tour.py make
```

**Mac:**

```bash
python3 make_tour.py make
```

This takes about 20 seconds. **You should see:**

```text
    1  hi-IN    22.3s  voiced now     मोर वाला दरवाज़ा
    1  en-IN    20.4s  voiced now     The peacock gate
    2  hi-IN    16.5s  voiced now     लंबी सीढ़ियाँ
    ...
    5  hi-IN    18.7s  voiced now     चौकीदार की कहानी
Saved a tour of 5 stop(s) in 2 language(s) to out\tour\site (154 s of audio, 1.2 MB). Characters: 2122
```

Each line shows the stop number, the language, the length and the title. The voice varies a little each time, so your lengths may differ slightly.

Run it again and every line says `already saved`, with `Characters: 0`. If you change one stop, only that stop is sent.

### Step 6: Open your tour

**Windows:**

```powershell
python make_tour.py serve
```

**Mac:**

```bash
python3 make_tour.py serve
```

**You should see:**

```text
On this computer: http://localhost:8093
Press Ctrl + C to stop.
```

Open `http://localhost:8093` in your browser. Pick a stop and press **Play**. Then reload the page: it opens at the same stop and the same second.

**Keep the terminal open while you look.** Press **Ctrl + C** in it when you're done, on a Mac too.

What the program saved, in the `out` folder, then `tour`:

| File | What it is | What to do with it |
|---|---|---|
| `site/` | The tour: `index.html`, `sw.js` and the `audio` folder | Put this online ([how](#put-the-tour-online)) |
| `clips/` | The original recordings | Keep it on your computer. It lets a re-run skip stops that haven't changed. Don't put it online. |

### Step 7 (optional): Try it on your phone

This works before the tour is online, while your phone and computer are on the same Wi-Fi.

**Windows:**

```powershell
python make_tour.py serve --phone
```

**Mac:**

```bash
python3 make_tour.py serve --phone
```

**You should see** a second address, such as `On a phone on the same Wi-Fi: http://192.168.1.20:8093`. Type **your** address into the phone's browser, with `http://` in front.

- **Windows may ask about the firewall.** Click **Allow** for private networks.
- **Use your home or office Wi-Fi.** While this runs, anyone on the same Wi-Fi can open the tour. Guest and hotel Wi-Fi often block phones from reaching computers.
- **Saving for offline use doesn't work here.** It needs an `https://` address.

## Make it your own

### Write your own tour

1. Make a copy of [tour.json](tour.json) and name it `my_tour.json`.
2. Open it in any text editor (Notepad, TextEdit, VS Code) and replace the words.
3. Run the command below.

> **Save it as plain text, UTF-8.** Notepad and VS Code do this by default. **In TextEdit (Mac), first choose Format > Make Plain Text**, or the program can't read the file.

This is a complete small tour. You can paste it as it is:

```json
{
  "title": {"hi-IN": "हमारा स्कूल", "en-IN": "Our school"},
  "about": {"hi-IN": "आवाज़ कंप्यूटर से बनी है।", "en-IN": "The voice is made by a computer."},
  "languages": ["hi-IN", "en-IN"],
  "voices": {"hi-IN": "Kalpana", "en-IN": "Avinash"},
  "stops": [
    {
      "number": 1,
      "hi-IN": {"title": "पुस्तकालय", "text": "यह हमारा पुस्तकालय है। यहाँ बैठकर आप कोई भी किताब पढ़ सकते हैं।"},
      "en-IN": {"title": "The library", "text": "This is our library. You can sit here and read any book you like."}
    },
    {
      "number": 2,
      "en-IN": {"title": "The garden", "text": "The children planted this garden. Please stay on the path."}
    }
  ]
}
```

**A missing comma is the most common mistake.** Put a comma between two items, and none after the last one. Keep each text on one line: don't press **Enter** inside the quotes.

| Field | What it means | Rules |
|---|---|---|
| `title` | The name of the tour | **Needed**, one line per language |
| `about` | A small note at the bottom of the page | Optional |
| `languages` | The languages, in the order of the buttons | **Needed**. A visitor first sees their phone's language if it is in the list, or else the first one. |
| `voices` | One voice per language | **Needed**. Choose from [the 13 voices](#the-13-voices). |
| `stops` | The stops, in walking order | **Needed**, at least one |
| `number` | The number on the sign | **Needed**. A whole number, without quotes, different for every stop. |
| `text` | What the voice says | Up to 6,000 characters. Visitors stay with 30 to 90 seconds more easily. |

**Keep a stop's number once its sign is printed.** The QR code holds only the number. You can move stops around in the file or remove one, and the other signs still work.

**Windows:**

```powershell
python make_tour.py make --tour my_tour.json --out out/my_tour
```

**Mac:**

```bash
python3 make_tour.py make --tour my_tour.json --out out/my_tour
```

To see it, add the same `--out`:

**Windows:**

```powershell
python make_tour.py serve --out out/my_tour
```

**Mac:**

```bash
python3 make_tour.py serve --out out/my_tour
```

To check your file first without sending anything:

**Windows:**

```powershell
python dry_run.py make_tour.py make --tour my_tour.json --out out/test_mine
```

**Mac:**

```bash
python3 dry_run.py make_tour.py make --tour my_tour.json --out out/test_mine
```

### Writing tips for a spoken tour

- **Start with where to look.** "Look above the gate" helps more than a date.
- **Say where to walk at the end.** The page doesn't start the next stop by itself, because the visitor needs time to walk.
- **Warn about steps, low doors and wet floors** in the words, before the visitor reaches them.
- **Write numbers and dates as words** where the reading matters: "सन उन्नीस सौ", not "1900".

### Add a language

1. Add its code to `languages`, for example `"mr-IN"`.
2. Add a line for it in `title` and `voices`.
3. Add a block for it to each stop that has it.
4. For the button words, open [tour_template.html](tour_template.html), find `const WORDS`, copy the `en` block, name the copy `mr` and translate the words in quotes.

### Change the voice

Change the name in `voices`. Every stop in that language is then voiced again.

For a slower voice, open [make_tour.py](make_tour.py), find `SPEED = None` and change it to `SPEED = 0.8` (or `1.2` for faster). Every stop is then voiced again.

#### The 13 voices

Timbre 3 voices in this cookbook: 7 female and 6 male. Write the name exactly as shown, with a capital first letter. If you use a name that isn't on this list, the program stops before sending anything and shows you the list.

| Voice | | Voice | |
|---|---|---|---|
| Avinash | male | Chetana | female |
| Shivani | female | Vasudha | female |
| Lakshmi | female | Harshad | male |
| Kalpana | female | Riyaa | female |
| Shubham | male | Tarika | female |
| Prakash | male | Devansh | male |
| Yashraj | male | | |

You can listen to the voices in the Gnani docs at [docs.gnani.ai](https://docs.gnani.ai). The sample uses Kalpana for both languages.

### Add feelings with audio tags

**Audio tags** are words in angle brackets that change how a line is spoken. The sample uses `<pauses>` to give the visitor a moment before "clap once". The effect of a voice tag lasts until the next tag or the end of the text. In a stop longer than 800 characters it can end sooner, so repeat the tag further on. Tags are never shown on the page.

**Only these 13 tags work:**

| Kind | Tags |
|---|---|
| Laughter | `<giggle>` `<laugh>` |
| Breath | `<sigh>` `<exhales>` `<sniffles>` `<yawns>` `<coughs>` `<clears throat>` |
| Voice | `<whispers>` `<shouting>` `<excited>` |
| Pace | `<slow>` |
| Silence | `<pauses>` (about half a second) |

If you make a typo like `<wisper>`, the program stops and tells you **before anything is sent**.

**Avoid `<whispers>` in a tour.** A whisper is hard to hear on a phone in a busy place.

## Put the tour online

Visitors need a web address that starts with `https://`. Any web host that serves plain files works, including your museum's or school's own website: give the `site` folder to whoever runs it.

**GitHub Pages** is one option for beginners. It works with a free account, but **the files are public**, and GitHub [doesn't allow it](https://docs.github.com/en/pages/getting-started-with-github-pages/github-pages-limits) for running an online business. If you sell tickets or tours, use another host.

1. Sign up at [github.com](https://github.com). Click **+** at the top, then **New repository** (a folder on GitHub).
2. Give it a short name such as `my-tour`, choose **Public** and create it.
3. Choose to upload files (**Add file > Upload files**). Open `out/tour/site` on your computer and drag **everything inside it** onto the page: `index.html`, `sw.js` and the `audio` folder. Then click **Commit changes**.
4. Open **Settings > Pages**. Under **Source** choose **Deploy from a branch**, then the branch `main` and the folder `/ (root)`. Click **Save**.
5. Wait up to 10 minutes. Your tour is at `https://YOUR-NAME.github.io/my-tour/`.

Upload only what is inside `site`. **Never upload `.env`: it holds your key.** The browser takes up to 100 files at a time, so upload a bigger `audio` folder in parts.

**Check it on a real phone, using mobile data,** before you print anything. Open every stop once.

### Print the QR code signs

Run this with your own address in place of the example:

**Windows:**

```powershell
python make_tour.py signs --url https://example.github.io/my-tour/
```

**Mac:**

```bash
python3 make_tour.py signs --url https://example.github.io/my-tour/
```

For your own tour, add `--tour my_tour.json --out out/my_tour`.

**You should see:**

```text
    1  https://example.github.io/my-tour/#1
    2  https://example.github.io/my-tour/#2
    ...
Saved 5 sign(s) to out\tour\signs.html. Open it in a browser and print it.
```

Each stop gets its own page, with a big number, the title and the code. **Scan one printed sign with a phone before you put them all up.** If your web address changes later, every sign must be printed again.

### Change a stop later

Edit the file, run `make` again, and put the new `site` folder online the same way. A new sound file gets a new name, so visitors never hear old sound with new words. On GitHub, old sound files stay in the `audio` folder. They do no harm, and you can delete them there.

## Does it work with no signal inside the building?

**The audio tour works offline only if the visitor saves it first, while they have signal.** The page has a **Save on this phone** button for this. Without saving, a stop needs signal to load.

| Situation | What happens |
|---|---|
| Saved, then no signal | The list and all stops in the saved language open and play. QR codes work too, if they open in the same browser. |
| Not saved, then no signal | A page that is already open still shows the words, but a new stop's sound won't load. A new QR code won't open. |
| Saved in Hindi, then switched to English | English words show, but the English sound won't load. Save each language you want. |
| You changed the tour after the visitor saved it | They get the new one when they have signal. Without signal they still have the old one, complete. |

What to know before you count on it:

- **It needs an `https://` address** (or `localhost`, for your own check).
- **It is saved in one browser.** Some QR scanner and chat apps open links in a small browser of their own, which can't see it.
- **Phones can clear it.** Safari's published rule removes a website's saved data after [seven days of use without a visit](https://webkit.org/blog/10218/full-third-party-cookie-blocking-and-more/). Ask visitors to save on the day.
- **Put a sign at the entrance**, where there is signal: "Open the tour and tap Save on this phone."
- **Test it yourself:** save the tour, switch on flight mode, close the page and scan a sign.

## If something goes wrong

The program checks your file before it sends anything, so most mistakes are caught early. Find the message you see:

| You see | What it means | How to fix it |
|---|---|---|
| `running scripts is disabled on this system` (Windows) | Windows blocks the activate command by default. | Run Option A or Option B from [Step 1b](#step-1-make-a-private-python-space), then run `.venv\Scripts\activate` again. If it is still blocked, your company may control this setting: type `cmd`, press **Enter**, and run `.venv\Scripts\activate` there. |
| `python is not recognized` or the Microsoft Store opens (Windows) | Python isn't installed, or "Add python.exe to PATH" wasn't ticked. | Run the Python installer again, choose **Modify**, and tick **Add Python to environment variables**. Then close and reopen the terminal. |
| `command not found: python` (Mac) | A Mac calls it `python3`. | Use the **Mac** boxes in this guide, which all say `python3`. |
| `No module named 'dotenv'`, `'requests'`, `'lameenc'` or `'qrcode'` | The add-ons aren't installed, or `(.venv)` isn't active. | Run [Step 1b](#step-1-make-a-private-python-space), then [Step 2](#step-2-install-the-add-ons) again. |
| `Error: Set GNANI_API_KEY in your environment or in a .env file.` | The program can't find your key. | Check there is a file named exactly `.env` (not `.env.txt`) in this folder, with your key in it. See [Step 3](#step-3-add-your-api-key). |
| `Error: GNANI_API_KEY should start with vach_...` | The key was pasted with extra characters. | Open `.env` and make sure the line is `GNANI_API_KEY=vach_...` with no quotes or spaces. |
| `Timbre API returned 401` or `403` | The key is wrong or has expired. | Copy a fresh key from [app.gnani.ai](https://app.gnani.ai). |
| `Error: File not found: my_tour.json` | The file name is wrong, or the file isn't in this folder. | Check the spelling, and that it isn't saved as `my_tour.json.txt`. |
| `Error: my_tour.json is not plain UTF-8 text. ...` | The file wasn't saved as plain UTF-8 text. | Save it again as UTF-8. In TextEdit, choose **Format > Make Plain Text** first. |
| `Error: my_tour.json, line 12: Expecting ',' delimiter. ...`, `Illegal trailing comma ...` or `Invalid control character ...` | A comma, quote or bracket is missing or extra, or you pressed **Enter** inside a text. | Look at that line and the one above it. Keep each text on one line. |
| `Error: "en-IN" is there twice in the block that starts with ...` | You copied a block and didn't change its name. | Rename one of the two, for example to `"hi-IN"`, or delete it. |
| `Error: Missing field 'stops' in an input file. ...` | A needed name is missing or misspelled. | Compare with [the table of fields](#write-your-own-tour). |
| `Error: my_tour.json must start with { and end with }, ...` | The outer brackets are missing or wrong. | Start from the [small tour](#write-your-own-tour). |
| `Error: "languages" in my_tour.json must be a list with each language once, ...` | The list is empty, isn't a list, or repeats a language. | Write it like `["hi-IN", "en-IN"]`. |
| `Error: 'hindi' in "languages" is not a language code. ...` | The language isn't written as a code. | Use a code such as `hi-IN`. |
| `Error: "title" in my_tour.json must have one line per language, ...` (or `"voices"`, `"about"`) | It is a single text instead of one per language. | Write it like `{"hi-IN": "...", "en-IN": "..."}`. |
| `Error: "title" in my_tour.json has no title in en-IN.` | One language has no title. | Add it. |
| `Error: "voices" in my_tour.json has no voice for en-IN. ...` | One language has no voice. | Add a line for it. |
| `Error: 'Kalpna' (voices, hi-IN) is not a voice this cookbook uses. ...` | The voice name is misspelled. | Use a name from [the 13 voices](#the-13-voices), exactly as written. |
| `Error: my_tour.json has no stops. Add at least one.` | The list of stops is empty. | Add a stop. |
| `Error: A stop is written as '...'. Put each stop in { }, ...` | A stop is only a text. | Copy the shape of a stop from the [small tour](#write-your-own-tour). |
| `Error: A stop has the number '1'. ...` | The number is in quotes, or isn't a whole number. | Write `"number": 1`. |
| `Error: Two stops have the number 3. ...` | Two stops share a number. | Give one a new number. |
| `Error: Stop 1 has 'hi_IN', which is not in "languages" ...` | A language is misspelled inside a stop, or missing from `languages`. | Fix the spelling (`hi-IN`) or add the language. |
| `Error: Stop 5 has no text in any language.` | The stop has only a number. | Add at least one language, or delete the stop. |
| `Error: Stop 1 (hi-IN) has no "text". To leave a language out, delete its whole block.` (or `"title"`) | It is missing or empty, or holds only a tag. | Fill it in. To leave the language out, delete its whole block. |
| `Error: Stop 1 (hi-IN) has 8000 characters. ...` | The stop is too long. | Split it into two stops. |
| `Error: Unknown audio tag(s) ['wisper'] ...` | A tag is misspelled or not supported. | Fix it using the [list of 13 tags](#add-feelings-with-audio-tags). |
| `Error: There is a < that is not part of a complete tag in ...` (or `>`) | A tag isn't closed, or you used the sign for "less than". | Close the tag, like `<pauses>`, or write the words. |
| `Error: Timbre sent audio in an unexpected format. ...` | The sound isn't what was asked for. | Run it again. |
| `Retrying (1 of 3): the API returned 429` or `sent back empty audio` | Gnani's service is busy, or had a short hiccup. | Nothing. The program tries again by itself. |
| `Error: The API returned 429 on all 4 tries ...` | Too many requests in a short time, for example from another program using the same key. | Wait a minute and run the same command. Finished stops are not sent again. |
| `Error: There is no tour in out/tour yet. Run make first.` | `serve` found nothing to show. | Do [Step 5](#step-5-run-it-for-real) first, or add the same `--out` you used with `make`. |
| `Error: Port 8093 is in use by another program, or by this one in another window. Close that, or add --port 8094.` | The tour is open in another terminal, or another program uses that port. | Press **Ctrl + C** in the other window, or add `--port 8094` and open that number. |
| `Error: --port 99999 is not possible. ...` | The number is too big, or 0. | Use a number from 1024 to 65535, such as `8094`. |
| `Error: This computer is not on a network, ...` | `--phone` needs Wi-Fi. | Join the Wi-Fi and run it again. |
| `Error: 'mytour' is not a web address. ...` | `--url` needs the full address. | Copy it from the browser, starting with `https://`. |
| `Error: That is the page of your files on GitHub. ...` | You copied the address of the repository. | Use the address shown in **Settings > Pages**. |
| `Error: Only this computer can open that address. ...` | `localhost` means "this computer", so a visitor's phone can't use it. | [Put the tour online](#put-the-tour-online), then use that address. |
| `Error: '...' is not the address of the tour's folder. ...` | It ends in a page name, or has a `?` in it. | Use the part that ends in `/`. |
| `Note: this address starts with http://, ...` | The signs work, but visitors can't save the tour. | Use an `https://` address. |
| `Note: a stop's number or title changed, so the old signs.html was removed. ...` | The signs no longer match the tour. | Run `signs` again and reprint what changed. |
| `.env.txt` instead of `.env` (Windows) | Notepad added `.txt` when saving. | Run `ren .env.txt .env` in the terminal. |
| The phone can't open the `http://192...` address | The phone is on another network, or a firewall blocks it. | Check both are on the same Wi-Fi, and allow Python in the firewall message. If it still fails, put the tour online and test there. |
| The page says "The sound didn't load" | There is no signal, or the sound file isn't online. | Tap **Try again**. If it stays, check that the whole `audio` folder was uploaded. |
| The page says "There is no stop 7 in this tour" | The sign is for a stop you removed. | Take the sign down, or add the stop back with the same number. |
| The page says "This is a test run with beeps" | It was made with `dry_run.py`. | Run `make` for real, and put that `site` folder online. |

## How it works, in one picture

```mermaid
flowchart LR
  A[tour.json] --> B[Timbre 3 reads<br/>each stop once]
  B --> C[Small MP3 files]
  A --> D[Phone page]
  C --> E[site folder,<br/>put online]
  D --> E
  E --> F[Visitor's phone]
  G[QR code signs] --> F
```

Reading it left to right:

1. **tour.json** holds your words.
2. **Timbre 3 reads each stop once**, in each language.
3. **Small MP3 files** load fast on mobile data: about half a megabyte a minute.
4. **Phone page** has the list, the words and the play button.
5. **site folder** is all you put online.
6. **QR code signs** open the right stop on the **visitor's phone**.

## For developers: how the code works

The builder, [make_tour.py](make_tour.py), is a Python script that calls the Timbre 3 text-to-speech API. The page is one file with no libraries, [tour_template.html](tour_template.html), plus a service worker, [sw.js](sw.js). The main pieces:

| Part | What it does |
|---|---|
| `timbre-client` block (top) | A small client for the Timbre 3 REST API, shared by every cookbook. It retries empty audio and fixes the WAV header. If you change it, change it in the other cookbooks too. |
| [dry_run.py](dry_run.py) (separate file) | Swaps `requests.post` for a fake that returns a beep of 0.08 s per character. Logs every request to `out/dry_run_requests.json`. |
| `load_tour()`, `check_stop()`, `check_tags()` | Validate everything before the first request. |
| `split_text()` | Cuts a long stop into parts of up to 800 characters. |
| `ClipStore` | Voices a part, or finds it in `clips/`. |
| `to_mp3()` | Encodes a stop as 64 kbps mono MP3 with `lameenc`. |
| `write_site()` | Writes the site, then deletes the MP3 files it no longer uses. |
| `cmd_signs()`, `stops_mark()` | Draw the QR codes, and notice when printed signs are out of date. |
| `SiteHandler`, `SiteServer` | The preview server, with byte ranges. |

### Where the settings are

- **Voices, languages and words:** `tour.json`.
- **Sound:** `AUDIO` (sample rate), `SPEED` and `MP3_KBPS`, just below the `timbre-client` block. Clips must stay 16-bit mono WAV, because `read_wav()` and `to_mp3()` expect that.
- **Long stops:** `MAX_CHARS`, `MAX_STOP` and `GAP`, in the same place.

### Clips are named by their content

```python
entry = {"text": text, "voice": voice, "language": language, "model": MODEL, "audio": AUDIO}
if SPEED is not None:
    entry["speed"] = SPEED
key = hashlib.sha256(json.dumps(entry, sort_keys=True).encode()).hexdigest()[:16]
real, beep = self.folder / f"{key}.wav", self.folder / f"{key}_test.wav"
```

- Moving, adding or removing a stop never sends the others again.
- If you add a setting that changes the sound, put it in `entry` too. Otherwise the old clips are used again.
- Test beeps are saved under a different name, so a real run can't pick one up. Each test makes them again, so its count is right.
- A clip that can't be read counts as missing and is voiced again.
- The site is written only after every stop is voiced. A run that fails halfway leaves the old site as it was.
- The published MP3 has a hash of its own bytes in its name. Browsers and `sw.js` can therefore keep a file for good.
- `clips/` keeps old recordings, so going back to an earlier text sends nothing. Delete the folder to free the space.

### Long stops

Timbre takes up to 2,048 characters in a request, tags included. `split_text()` cuts at sentence ends, then at a comma, then at a space. The parts are joined as WAV with 0.4 s of silence before encoding, so the MP3 has no seams. A voice tag such as `<slow>` lasts to the end of its part only.

### Progress and links

The open stop is in the address (`#3`), so a reload, the back button and a QR code all use the same path. `localStorage` holds the language, the heard stops, the last stop and the second reached in each sound file:

```javascript
const HOME = new URL("./", location.href).href; // the tour's own address: two tours on one website stay apart
const KEY = "audio-tour:" + HOME;
```

A changed stop has a new file name, so its saved position is dropped while its "Heard" mark stays. A stop counts as heard when its sound ends.

### Offline

- `save()` in the page fetches the sound of the current language and stores the page **last**. A half-finished save never replaces a complete older one.
- `page()` in `sw.js` asks the network first and opens the saved page if there is no answer in 4 seconds.
- `clip()` answers `Range` requests with a `206` reply cut from the saved file. Safari asks for media in pieces, and a plain `200` from a service worker [doesn't play there](https://dev.to/philnash/service-workers-beware-safaris-range-request-38i7).
- After you change `sw.js`, reload twice, or use your browser's "Update on reload" setting.

### Commands and options

`make`:

| Option | Default | Meaning |
|---|---|---|
| `--tour` | `tour.json` | The file with your stops |
| `--out` | `out/tour` | The folder to save everything in |

`serve`:

| Option | Default | Meaning |
|---|---|---|
| `--out` | `out/tour` | The folder used with `make` |
| `--phone` | off | Lets phones on the same Wi-Fi open the tour |
| `--port` | `8093` | The number after the colon in the address |

`signs`:

| Option | Default | Meaning |
|---|---|---|
| `--url` | needed | The web address of the tour |
| `--tour` | `tour.json` | The same file you used with `make` |
| `--out` | `out/tour` | Where to save `signs.html` |

Defaults are found next to the script, so it runs from any folder.

## Before you open it to visitors

- **Check every fact.** The voice says exactly what you write. Ask someone who knows the place to read it.
- **Say that the voice is made by a computer.** The `about` line is a good spot. Kalpana is a Timbre 3 voice, not a real guide.
- **Ask for permission** to put signs up, and to use anyone's stories or words.
- **Walk the tour with a phone**, at the busiest and quietest corners.
- **The page collects nothing.** Progress stays in the visitor's browser. Your web host may keep its own visit logs.

> **Last tested:** 30 Dec 2026 with `timbre-v3.0`, Python 3.14 on Windows. The page, saving and playing with the server switched off were checked in Chrome 159 on a computer, at phone screen size. **Not tested:** a real iPhone or Android phone, Safari, Firefox, Mac, a published website, printed signs, and languages other than Hindi and English. The Hindi was not reviewed by a native speaker.

## Next steps

Other Timbre cookbooks that build on this one:

- **Bilingual read-along storybook**, to light up each word on the page as it is read
- **Railway and bus station announcements**, for spoken notices at the same place, over loudspeakers
- **Listen-to-article for publishers**, to add a play button to longer pages on your website

## Common questions

- **How do I make an audio tour app without coding?** Install Python, add your Gnani key, write your stops in `tour.json`, run the commands in this guide and put the `site` folder online. Timbre 3 makes the voices.
- **Do visitors have to install an app?** No. It is a web page that opens from a link or a QR code.
- **Does the audio tour work offline?** Only after the visitor taps **Save on this phone** while they have signal, and only on an `https://` address.
- **Does it use GPS?** No. Visitors pick a stop or scan its QR code.
- **Can I use my own recordings instead?** Not with this program. It makes every sound file from the text.
- **Which languages can the audio guide speak?** Hindi and English are tested. Timbre 3 can read other Indian languages in their own script, but this cookbook was not tested with them.

<details>
<summary><strong>Full script</strong> (the whole of make_tour.py, for reading on the web)</summary>

```python make_tour.py
"""Make an audio tour app: a phone web page with numbered stops, voiced once with Timbre 3 in one or more languages.

Voice the tour and make the page:
    python3 make_tour.py make --tour tour.json --out out/tour
Look at it on this computer (add --phone to open it on a phone on the same Wi-Fi):
    python3 make_tour.py serve
After you put it online, make a printable QR code sign for every stop:
    python3 make_tour.py signs --url https://example.com/tour/
"""

from __future__ import annotations

import argparse
import functools
import hashlib
import html
import http.server
import io
import json
import os
import re
import socket
import sys
import wave
from array import array
from pathlib import Path
from urllib.parse import urlsplit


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

        if voice not in VOICES:  # names are case-sensitive; checking here avoids a half-finished run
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

AUDIO = AudioConfig(sample_rate=24000)  # clear speech; Timbre's WAV is only kept on this computer
SPEED = None  # the normal pace; 0.8 is slower and 1.2 is faster (Timbre 3 has no speeds in between)
MP3_KBPS = 64  # about half a megabyte a minute, which suits a visitor on mobile data
MAX_CHARS = 800  # a longer stop is sent in parts, cut at sentence ends (Timbre takes up to 2,048 characters)
MAX_STOP = 6000  # characters, about seven minutes of standing in front of one thing
GAP = 0.4  # seconds of silence between two parts of a long stop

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
LANGUAGE_RE = re.compile(r"^[a-z]{2}-[A-Z]{2}$")
SENTENCE_END = re.compile(r"(?<=[.!?।॥])\s+|\n+")
AUDIO_FILE = re.compile(r"^\d+_[a-z]{2}-[A-Z]{2}_[0-9a-f]{12}\.mp3$")  # the names this program gives its MP3 files


# ---------------------------------------------------------------------------
# Reading tour.json: check everything before the first request
# ---------------------------------------------------------------------------

def check_tags(text: str) -> None:
    """Fail fast on tags the API would silently drop."""
    unknown = sorted({t for t in TAG_RE.findall(text) if t not in ALLOWED_TAGS})
    if unknown:
        raise ValueError(
            f"Unknown audio tag(s) {unknown} in {text[:60]!r}. "
            "The API strips unknown tags without an error, so fix them first."
        )
    stray = re.search(r"[<>]", TAG_RE.sub("", text))
    if stray:
        raise ValueError(f"There is a {stray[0]} that is not part of a complete tag in {text[:60]!r}. "
                         "Write tags like <pauses>, and write 'less than' or 'more than' in words.")


def plain(text: str) -> str:
    """The words a visitor reads: no audio tags, no double spaces. Line breaks stay."""
    return "\n".join(" ".join(line.split()) for line in TAG_RE.sub(" ", text).splitlines() if line.strip())


def no_repeats(pairs: list[tuple]) -> dict:
    """Python keeps only the last of two equal names, so a copied block that was not renamed would vanish silently."""
    names = [name for name, _ in pairs]
    again = next((name for name in names if names.count(name) > 1), None)
    if again is not None:
        raise ValueError(f'"{again}" is there twice in the block that starts with "{pairs[0][0]}": {str(pairs[0][1])[:40]}. Rename or delete one.')
    return dict(pairs)


def read_json(path: Path):
    try:
        return json.loads(path.read_text(encoding="utf-8-sig"), object_pairs_hook=no_repeats)
    except UnicodeDecodeError:
        raise ValueError(f"{path.name} is not plain UTF-8 text. Save it again as UTF-8.") from None
    except json.JSONDecodeError as err:
        raise ValueError(f"{path.name}, line {err.lineno}: {err.msg}. Look for a comma, quote or bracket that is missing or "
                         "extra there or on the line above, or a line break inside a text.") from None


def load_tour(path: Path) -> dict:
    tour = read_json(path)
    if not isinstance(tour, dict):
        raise ValueError(f"{path.name} must start with {{ and end with }}, like the sample.")
    languages = tour["languages"]
    if not isinstance(languages, list) or not languages or len(set(map(str, languages))) != len(languages):
        raise ValueError(f'"languages" in {path.name} must be a list with each language once, like ["hi-IN", "en-IN"].')
    for name in ("title", "voices", "about"):
        if not isinstance(tour[name] if name != "about" else tour.get(name, {}), dict):
            raise ValueError(f'"{name}" in {path.name} must have one line per language, like "hi-IN": "...".')
    for lang in languages:
        if not isinstance(lang, str) or not LANGUAGE_RE.match(lang):
            raise ValueError(f'{lang!r} in "languages" is not a language code. Write it like "hi-IN" or "en-IN".')
        if lang not in tour["voices"]:
            raise ValueError(f'"voices" in {path.name} has no voice for {lang}. Add a line like "{lang}": "Kalpana".')
        if tour["voices"][lang] not in VOICES:
            raise ValueError(f"'{tour['voices'][lang]}' (voices, {lang}) is not a voice this cookbook uses. "
                             f"Choose one of: {', '.join(VOICES)}.")
        if not isinstance(tour["title"].get(lang), str) or not tour["title"][lang].strip():
            raise ValueError(f'"title" in {path.name} has no title in {lang}.')
    if not isinstance(tour["stops"], list) or not tour["stops"]:
        raise ValueError(f"{path.name} has no stops. Add at least one.")
    seen = set()
    for stop in tour["stops"]:
        check_stop(stop, languages, seen)
    return tour


def check_stop(stop: dict, languages: list[str], seen: set[int]) -> None:
    if not isinstance(stop, dict):
        raise ValueError(f"A stop is written as {str(stop)[:40]!r}. Put each stop in {{ }}, like the sample.")
    number = stop["number"]
    if isinstance(number, bool) or not isinstance(number, int) or number < 1:
        raise ValueError(f"A stop has the number {number!r}. Use a whole number from 1 up, without quotes.")
    if number in seen:
        raise ValueError(f"Two stops have the number {number}. Give every stop its own number.")
    seen.add(number)
    unknown = [key for key in stop if key != "number" and key not in languages]
    if unknown:
        raise ValueError(f"Stop {number} has {unknown[0]!r}, which is not in \"languages\" ({', '.join(languages)}). "
                         "Fix the spelling or add the language.")
    if not any(lang in stop for lang in languages):
        raise ValueError(f"Stop {number} has no text in any language.")
    for lang in (x for x in languages if x in stop):
        words = stop[lang]
        for field in ("title", "text"):
            value = words.get(field) if isinstance(words, dict) else None
            if not isinstance(value, str) or not re.search(r"\w", plain(value)):
                raise ValueError(f'Stop {number} ({lang}) has no "{field}". To leave a language out, delete its whole block.')
        check_tags(words["text"])
        if len(words["text"]) > MAX_STOP:
            raise ValueError(f"Stop {number} ({lang}) has {len(words['text'])} characters. The most is {MAX_STOP}, about "
                             "seven minutes. Split it into two stops.")


def split_text(text: str, limit: int = MAX_CHARS) -> list[str]:
    """A long stop in parts of up to `limit` characters, cut at sentence ends. A giant sentence is cut at a space."""
    parts = [""]
    for sentence in (s.strip() for s in SENTENCE_END.split(text)):
        while len(sentence) > limit:
            cut = max(sentence.rfind(", ", 0, limit) + 1, 0) or sentence.rfind(" ", 0, limit)
            cut = cut if cut > 0 else limit
            opened = sentence.rfind("<", 0, cut)
            if opened > sentence.rfind(">", 0, cut):  # never cut <clears throat> in half
                cut = opened or limit
            parts, sentence = [*parts, sentence[:cut].strip(), ""], sentence[cut:].strip()
        if len(parts[-1]) + 1 + len(sentence) > limit:
            parts.append("")
        parts[-1] = f"{parts[-1]} {sentence}".strip()
    # A part with only a tag or a full stop in it has nothing to say, and Timbre would send back empty audio.
    return [p for p in parts if re.search(r"\w", plain(p))]


def stops_mark(tour: dict) -> str:
    """Fingerprint of what is printed on the signs: numbers and titles."""
    shown = [[tour["title"]], *[[s["number"], {x: s[x]["title"] for x in tour["languages"] if x in s}]
                                for s in sorted(tour["stops"], key=lambda s: s["number"])]]
    return hashlib.sha256(json.dumps(shown, ensure_ascii=False, sort_keys=True).encode()).hexdigest()[:12]


# ---------------------------------------------------------------------------
# make: one Timbre request per part, then one MP3 per stop and language
# ---------------------------------------------------------------------------

def read_wav(path: Path) -> array | None:
    """The samples of a saved clip, or None if it is missing or damaged, so it is voiced again."""
    try:
        with wave.open(io.BytesIO(path.read_bytes())) as w:
            if (w.getsampwidth(), w.getnchannels(), w.getframerate()) != (2, 1, AUDIO["sample_rate"]):
                return None
            samples = array("h", w.readframes(w.getnframes()))
    except (OSError, EOFError, wave.Error, ValueError):
        return None
    return samples or None


class ClipStore:
    """Every voiced part, saved in clips/ under a name made from its text, voice, language and audio settings.

    A name made from the content means that moving or adding a stop never sends the others again.
    """

    def __init__(self, folder: Path, client: TimbreClient):
        self.folder, self.client, self.sent = folder, client, 0
        self.test = bool(os.getenv("TIMBRE_DRY_RUN"))
        self.used_beep = False
        self.beeps: set[str] = set()  # made in this run

    def get(self, text: str, voice: str, language: str) -> array:
        entry = {"text": text, "voice": voice, "language": language, "model": MODEL, "audio": AUDIO}
        if SPEED is not None:  # everything that changes the sound must be in the name, or an old clip is used again
            entry["speed"] = SPEED
        key = hashlib.sha256(json.dumps(entry, sort_keys=True).encode()).hexdigest()[:16]
        real, beep = self.folder / f"{key}.wav", self.folder / f"{key}_test.wav"
        samples = read_wav(real)
        if samples is None and self.test:  # dry_run.py saves beeps under their own name, so a real run never uses one
            self.used_beep = True
            if key in self.beeps:  # beeps of an earlier test are made again, so the count is what a real run would send
                samples = read_wav(beep)
            self.beeps.add(key)
        if samples is None:
            path = beep if self.test else real
            self.client.synthesize(text, voice=voice, language=language, speed=SPEED, audio_config=AUDIO,
                                   output_file=path)
            self.sent += len(text)
            samples = read_wav(path)
            if samples is None:
                path.unlink(missing_ok=True)
                raise ValueError("Timbre sent audio in an unexpected format. Expected 16-bit mono WAV. Run it again.")
        return samples


def to_mp3(samples: array) -> bytes:
    import lameenc

    encoder = lameenc.Encoder()
    encoder.set_bit_rate(MP3_KBPS)
    encoder.set_in_sample_rate(AUDIO["sample_rate"])
    encoder.set_channels(1)
    encoder.set_quality(2)
    encoder.silence()
    return bytes(encoder.encode(samples.tobytes()) + encoder.flush())


def cmd_make(args) -> None:
    tour = load_tour(args.tour)
    template = (HERE / "tour_template.html").read_text(encoding="utf-8")
    store = ClipStore(args.out / "clips", TimbreClient())
    rate, site = AUDIO["sample_rate"], args.out / "site"
    pages, files, total = [], {}, 0.0
    for stop in tour["stops"]:
        page = {"number": stop["number"]}
        for lang in (x for x in tour["languages"] if x in stop):
            before, joined = store.sent, array("h")
            for part in split_text(stop[lang]["text"]):
                if joined:
                    joined.extend(array("h", bytes(2 * int(GAP * rate))))
                joined.extend(store.get(part, tour["voices"][lang], lang))
            mp3, seconds = to_mp3(joined), len(joined) / rate
            name = f"{stop['number']}_{lang}_{hashlib.sha256(mp3).hexdigest()[:12]}.mp3"
            files[name] = mp3
            page[lang] = {"title": plain(stop[lang]["title"]), "text": plain(stop[lang]["text"]),
                          "audio": f"audio/{name}", "seconds": round(seconds, 1), "bytes": len(mp3)}
            total += seconds
            state = "voiced now" if store.sent > before else "already saved"
            print(f"  {stop['number']:>3}  {lang}  {seconds:>6.1f}s  {state:<13}  {page[lang]['title']}")
        pages.append(page)

    # The site is written only after every stop is voiced, so a run that stops halfway leaves the old tour working.
    data = {"title": tour["title"], "about": tour.get("about", {}), "languages": tour["languages"], "stops": pages,
            "test": store.used_beep}
    data["version"] = hashlib.sha256(json.dumps(data, sort_keys=True).encode()).hexdigest()[:12]
    write_site(site, template, data, files)
    drop_old_signs(args.out / "signs.html", tour)
    size = sum(map(len, files.values())) / 1e6
    print(f"Saved a tour of {len(pages)} stop(s) in {len(tour['languages'])} language(s) to {shown(site)} "
          f"({total:.0f} s of audio, {size:.1f} MB). Characters: {store.sent}")


def write_site(site: Path, template: str, data: dict, files: dict[str, bytes]) -> None:
    (site / "audio").mkdir(parents=True, exist_ok=True)
    for name, mp3 in files.items():
        (site / "audio" / name).write_bytes(mp3)
    text = json.dumps(data, ensure_ascii=False).replace("<", "\\u003c")  # no text can close the script tag early
    title = html.escape(str(data["title"][data["languages"][0]]))
    page = template.replace(">Audio tour<", f">{title}<", 1).replace("/*TOUR_DATA*/null", text)
    (site / "index.html").write_text(page, encoding="utf-8", newline="\n")
    (site / "sw.js").write_bytes((HERE / "sw.js").read_bytes())
    for old in (site / "audio").iterdir():  # sound of stops that were changed or removed
        if AUDIO_FILE.match(old.name) and old.name not in files:
            old.unlink()


def shown(path: Path) -> str:
    """A short path when it is under the current folder."""
    try:
        short = os.path.relpath(path)
    except ValueError:  # on another drive (Windows)
        return str(path)
    return str(path) if short.startswith("..") else short


# ---------------------------------------------------------------------------
# signs: a printable page with one QR code per stop
# ---------------------------------------------------------------------------

def drop_old_signs(path: Path, tour: dict) -> None:
    if path.exists() and f"<!-- stops:{stops_mark(tour)} -->" not in path.read_text(encoding="utf-8"):
        path.unlink()
        print("Note: a stop's number or title changed, so the old signs.html was removed. Run signs again.")


def clean_url(url: str) -> str:
    """The address of the tour page, ending in /, so that #3 can be added for stop 3."""
    parts = urlsplit(url.strip())
    if parts.scheme not in ("http", "https") or not parts.netloc or " " in url.strip():
        raise ValueError(f"'{url}' is not a web address. Copy the whole address of your tour, starting with https://.")
    host, path = (parts.hostname or "").lower(), re.sub(r"index\.html$", "", parts.path)
    # A sign with a wrong address is only noticed after printing, so stop at the addresses that can't be the tour.
    if host in ("github.com", "www.github.com"):
        raise ValueError("That is the page of your files on GitHub. Use the address of the tour, which looks like "
                         "https://your-name.github.io/my-tour/ (on GitHub, see Settings > Pages).")
    if host in ("localhost", "127.0.0.1"):
        raise ValueError("Only this computer can open that address. Put the tour online first, then use its web address.")
    if parts.query or re.search(r"\.(html?|php)$", path, re.IGNORECASE):
        raise ValueError(f"'{url}' is not the address of the tour's folder. Use the address that ends in / and has no ? in it.")
    return f"{parts.scheme}://{parts.netloc}{path if path.endswith('/') else path + '/'}"


def cmd_signs(args) -> None:
    import qrcode
    from qrcode.image.svg import SvgPathImage

    tour, url = load_tour(args.tour), clean_url(args.url)
    if url.startswith("http://"):
        print("Note: this address starts with http://, so phones can't save the tour for offline use. "
              "Use an https:// address for real visitors.")
    signs = []
    for stop in tour["stops"]:
        link = f"{url}#{stop['number']}"
        qr = qrcode.make(link, image_factory=SvgPathImage, error_correction=qrcode.constants.ERROR_CORRECT_M, border=4)
        titles = "".join(f'<p class="title" lang="{x}">{html.escape(plain(stop[x]["title"]))}</p>'
                         for x in tour["languages"] if x in stop)
        signs.append(f'<section class="sign"><p class="number">{stop["number"]}</p>{titles}'
                     f'{qr.to_string(encoding="unicode")}<p class="link">{html.escape(link)}</p></section>')
        print(f"  {stop['number']:>3}  {link}")
    page = (HERE / "signs_template.html").read_text(encoding="utf-8")
    page = page.replace("<!-- SIGNS -->", f"<!-- stops:{stops_mark(tour)} -->\n" + "\n".join(signs))
    args.out.mkdir(parents=True, exist_ok=True)
    (args.out / "signs.html").write_text(page, encoding="utf-8", newline="\n")
    print(f"Saved {len(signs)} sign(s) to {shown(args.out / 'signs.html')}. Open it in a browser and print it.")


# ---------------------------------------------------------------------------
# serve: look at the tour before it is online
# ---------------------------------------------------------------------------

class SiteHandler(http.server.SimpleHTTPRequestHandler):
    """Sends the files of the site folder. iPhones ask for sound in pieces ("Range"), which Python's own handler ignores."""

    # Written out because Windows can have other types in its registry, and a browser refuses sw.js as plain text.
    extensions_map = {".html": "text/html; charset=utf-8", ".js": "text/javascript", ".mp3": "audio/mpeg",
                      "": "application/octet-stream"}

    def end_headers(self) -> None:
        self.send_header("Cache-Control", "no-cache")
        self.send_header("Accept-Ranges", "bytes")
        super().end_headers()

    def log_message(self, *_) -> None:
        pass

    def list_directory(self, path):
        self.send_error(404)

    def do_GET(self) -> None:
        wanted = re.fullmatch(r"bytes=(\d*)-(\d*)", self.headers.get("Range", ""))
        path = Path(self.translate_path(self.path))
        if not wanted or not any(wanted.groups()) or not path.is_file():
            return super().do_GET()
        data = path.read_bytes()
        first, last = wanted.groups()
        start = int(first) if first else max(0, len(data) - int(last))
        end = min(int(last), len(data) - 1) if first and last else len(data) - 1
        if start > end:
            self.send_response(416)
            self.send_header("Content-Range", f"bytes */{len(data)}")
            self.send_header("Content-Length", "0")
            return self.end_headers()
        self.send_response(206)
        self.send_header("Content-Type", self.guess_type(str(path)))
        self.send_header("Content-Range", f"bytes {start}-{end}/{len(data)}")
        self.send_header("Content-Length", str(end - start + 1))
        self.end_headers()
        self.wfile.write(data[start:end + 1])


class SiteServer(http.server.ThreadingHTTPServer):
    # On Windows, reusing an address lets two programs share one port without an error, and one of them gets no visitors.
    allow_reuse_address = os.name != "nt"

    def handle_error(self, request, client_address) -> None:  # a phone that stops loading a clip is not a problem
        if not isinstance(sys.exc_info()[1], ConnectionError):
            super().handle_error(request, client_address)


def wifi_address() -> str:
    """This computer's address on the Wi-Fi. Nothing is sent: connecting a UDP socket only picks the network card."""
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
        try:
            s.connect(("192.0.2.1", 9))
            return s.getsockname()[0]
        except OSError:
            raise ValueError("This computer is not on a network, so a phone can't reach it. Join the Wi-Fi first.") from None


def cmd_serve(args) -> None:
    site = args.out / "site"
    if not (site / "index.html").is_file():
        raise ValueError(f"There is no tour in {shown(args.out)} yet. Run make first.")
    if not 1 <= args.port <= 65535:
        raise ValueError(f"--port {args.port} is not possible. Use a number from 1024 to 65535.")
    address = f"http://{wifi_address()}:{args.port}" if args.phone else ""
    handler = functools.partial(SiteHandler, directory=str(site))
    try:
        server = SiteServer(("0.0.0.0" if args.phone else "127.0.0.1", args.port), handler)
    except OSError:
        raise ValueError(f"Port {args.port} is in use by another program, or by this one in another window. "
                         f"Close that, or add --port {args.port + 1}.") from None
    print(f"On this computer: http://localhost:{args.port}", flush=True)
    if address:
        print(f"On a phone on the same Wi-Fi: {address}", flush=True)
    print("Press Ctrl + C to stop.", flush=True)
    with server:
        server.serve_forever()


def main() -> None:
    for stream in (sys.stdout, sys.stderr):  # Windows can't print Hindi into a file or a pipe without this
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = parser.add_subparsers(dest="command", required=True)
    make = sub.add_parser("make", help="voice the tour with Timbre 3 and make the web page")
    make.add_argument("--tour", type=Path, default=HERE / "tour.json", help="the file with your stops")
    make.add_argument("--out", type=Path, default=HERE / "out/tour")
    serve = sub.add_parser("serve", help="open the finished tour on this computer or on a phone on the same Wi-Fi")
    serve.add_argument("--out", type=Path, default=HERE / "out/tour")
    serve.add_argument("--phone", action="store_true", help="let phones on the same Wi-Fi open it")
    serve.add_argument("--port", type=int, default=8093)
    signs = sub.add_parser("signs", help="make a printable QR code sign for every stop")
    signs.add_argument("--url", required=True, help="the address where you put the tour online")
    signs.add_argument("--tour", type=Path, default=HERE / "tour.json")
    signs.add_argument("--out", type=Path, default=HERE / "out/tour")
    args = parser.parse_args()
    {"make": cmd_make, "serve": cmd_serve, "signs": cmd_signs}[args.command](args)


if __name__ == "__main__":
    run(main)
```

</details>
