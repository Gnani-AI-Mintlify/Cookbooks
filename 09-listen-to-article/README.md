# Listen-to-article for publishers

> **Reading this in VS Code, Notepad or TextEdit?** You're looking at the raw text, full of symbols like `#`, `**`, `|` and `` ``` ``. In **VS Code**, press **Ctrl + Shift + V** (Mac: **Cmd + Shift + V**) to see the formatted page, with real headings, bold text, tables and clickable links. On GitHub the page is formatted automatically.

Turn a news article or blog post into narrated audio, with clear pauses at headings and a list of where each section starts.

> **Hear the result first:** open [sample.mp3](sample.mp3). It is the 52-second narration this cookbook makes from the short Hindi article in [sample_article.md](sample_article.md).

| | |
|---|---|
| **Time needed** | About 15 minutes the first time |
| **Cost** | About ₹1.20 to run the sample (647 characters) |
| **Difficulty** | Beginner, no coding needed. Adding the player to a website needs some web know-how. |
| **Language of the sample** | Hindi, written in Hindi script (देवनागरी). See [Why is the sample in Hindi?](#why-is-the-sample-in-hindi) |

## Contents

1. [What this does, in plain words](#what-this-does-in-plain-words)
2. [Why is the sample in Hindi?](#why-is-the-sample-in-hindi)
3. [What's in this folder](#whats-in-this-folder)
4. [Before you start (one time only)](#before-you-start-one-time-only)
5. [How to copy the commands in this guide](#how-to-copy-the-commands-in-this-guide)
6. [Run it, step by step](#run-it-step-by-step)
7. [Make it your own](#make-it-your-own)
8. [If something goes wrong](#if-something-goes-wrong)
9. [How it works, in one picture](#how-it-works-in-one-picture)
10. [For developers: how the code works](#for-developers-how-the-code-works)
11. [Accessibility](#accessibility)
12. [Cost](#cost)
13. [Next steps](#next-steps)

## What this does, in plain words

**You give it one file:**

| File | What's in it | Example |
|---|---|---|
| **The article** | One news story or blog post, written as **Markdown**. Markdown is plain text with a few simple marks: a line starting with `#` is the title, `##` is a heading, and a blank line starts a new paragraph. Most website editors can export an article this way. | `## कैसे काम करता है यह सिस्टम` (a heading: "How this system works") |

It sends the article, piece by piece, to Gnani's text-to-speech service (called **Timbre 3**), which turns written text into spoken audio. Then it joins the pieces into one audio file, with:

- **the title and headings read a little slower**, so listeners can hear the structure,
- **longer pauses before and after headings**, and short pauses between paragraphs,
- **pictures and code left out**, and links read as their words only.

**You get two files:**

| You get | What it is |
|---|---|
| **article.wav** | The whole article, read aloud. |
| **chapters.json** | A small list saying at what second each section starts. A web page can use it to show "jump to section" buttons under the audio player. |

Readers who prefer to listen, including readers with low vision, can then play the article or jump straight to the section they want.

The program reads the article in **one voice and one language**. It does not translate.

## Why is the sample in Hindi?

**Why Hindi?** Timbre 3 is built for Indian languages, and Hindi news sites are a natural home for listen-to-article audio. So the sample is a short, made-up Hindi news story about saving rainwater, *शहर में बारिश के पानी को बचाने की नई पहल* ("A new drive to save rainwater in the city"). It has a title, two headings, a picture, a list and a link, so you can hear how each kind of line is handled.

**Why Hindi script and not English letters?** The voice reads exactly what you write. When Hindi is written in Hindi script (देवनागरी), every letter tells the voice exactly how the word should sound. The same words typed in English letters ("shahar mein baarish") can be read in more than one way, so the voice may guess wrong. News sites in Hindi already publish in Hindi script, so you can usually use the article as it is.

**What you can write, and what to expect:**

| What the article is written in | Example | Set `--language` to | What to expect |
|---|---|---|---|
| **Hindi, in Hindi script** | `छत से पानी एक पाइप के ज़रिए फ़िल्टर तक जाता है।` | `hi-IN` (the default) | **Recommended.** This is what the sample uses and what was tested. |
| **English** | `Water flows from the roof through a pipe to a filter.` | `en-IN` (Indian English) | Should work, but **not tested** with this cookbook. Run a short article first and listen ([how](#try-a-short-test-first)). |
| **Hindi, typed in English letters** ("Hinglish" typing) | `Chhat se paani ek pipe ke zariye filter tak jaata hai.` | `hi-IN` | **Not recommended, and not tested.** Words may be read like English and sound wrong. Use the article in Hindi script instead. |
| **Hindi with a few English words** | `पूरा सिस्टम लगाने में दो दिन लगते हैं।` | `hi-IN` | Works best when the English word is also in Hindi script (सिस्टम, not "system"), as in the sample. Words left in English letters inside Hindi text are **not tested**. |

> **Tip: typing in Hindi script without a Hindi keyboard.** Use [Google Input Tools](https://www.google.com/inputtools/try/) or the Hindi keyboard built into Windows, Mac or your phone. You type `paani` in English letters and it turns into `पानी` as you go.

Other Indian languages, such as Tamil (`ta-IN`), Bengali (`bn-IN`) or Marathi (`mr-IN`), work the same way: the article in that language's own script, with the matching code after `--language`. These have **not been tested** with this cookbook, so try a short article first.

The program does not translate, so **`--language` must match the language the article is written in.**

## What's in this folder

| File | What it is | Do you need to change it? |
|---|---|---|
| [article_to_audio.py](article_to_audio.py) | **The program itself.** You run this. | No |
| [dry_run.py](dry_run.py) | **The free tester.** Runs the program against a pretend Gnani service, so nothing is charged ([Step 4](#step-4-test-it-for-free)). | No |
| [sample_article.md](sample_article.md) | **The article** it reads aloud: a short, made-up Hindi news story about saving rainwater. | Only to narrate your own article ([how](#use-your-own-article)) |
| [.env.example](.env.example) | **A template for your private API key.** You copy it to a file called `.env`. | **Yes, once** ([Step 3](#step-3-add-your-api-key)) |
| [requirements.txt](requirements.txt) | The list of Python add-ons this program needs. | No |
| [sample.mp3](sample.mp3) | What the finished result sounds like, so you know what to expect. | No |
| `out/` | Appears after your first run. Your finished audio and chapter list are saved in `out/article/`. | No |
| `.venv/` | Appears after [Step 1](#step-1-make-a-private-python-space). Python's private copy of the add-ons. | No |

**Everything you need is in this folder.** You don't need any other folder or download besides Python, the add-ons from [Step 2](#step-2-install-the-add-ons) and your API key.

## Before you start (one time only)

You need three things. If you have already done this for another cookbook, skip to [How to copy the commands](#how-to-copy-the-commands-in-this-guide).

### 1. Python 3.10 or newer

Python is the language this program is written in.

- **Windows:** download it from [python.org/downloads](https://www.python.org/downloads/). When the installer opens, **tick "Add python.exe to PATH"** at the bottom before you click **Install**.
- **Mac:** download it from [python.org/downloads](https://www.python.org/downloads/) and run the installer.

### 2. A Gnani API key

This is a password that lets the program use Gnani's voices and bills your account. Sign up at [app.gnani.ai](https://app.gnani.ai) and copy your key. It starts with `vach_`.

### 3. A terminal open in this folder

A **terminal** is a window where you type commands.

- **Windows:** open this folder (`09-listen-to-article`) in File Explorer. Click the address bar at the top, type `powershell` and press **Enter**. A blue or black window opens, already inside this folder.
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

### 4. Optional: ffmpeg

**ffmpeg** is a free tool. You only need it if you want to turn the result into a small MP3 for a website. See [Save as MP3](#save-as-mp3).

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

**Where to type this:** in the same terminal window, with the line starting with `(.venv)`. If you closed it, open a new terminal in this folder ([how](#3-a-terminal-open-in-this-folder)) and run [Step 1b](#step-1-make-a-private-python-space) first.

This runs the whole program against a pretend version of Gnani's service. **Nothing is sent and nothing is charged.** It tells you how many characters a real run would bill.

**Windows:**

```powershell
python dry_run.py article_to_audio.py --out out/test_article
```

**Mac:**

```bash
python3 dry_run.py article_to_audio.py --out out/test_article
```

**You should see** one line for each piece of the article (title, heading or paragraph), then a summary:

```text
  title     शहर में बारिश के पानी को बचाने की नई पहल
  paragraph शहर के कई मोहल्लों में अब छतों पर गिरने वाला बारिश का प
  heading   कैसे काम करता है यह सिस्टम
  ...
  heading   निवासी क्या कहते हैं
  paragraph मोहल्ला समिति के सदस्यों के अनुसार, गर्मियों में टैंकर
Saved article.wav (1.0 min) and chapters.json. Billable characters: 647
[dry run] 8 request(s), 647 billable characters
```

The test audio in `out/test_article` is just a beep, because nothing was really sent. That's expected. The length is close to a real run but not exact.

### Step 5: Run it for real

**Where to type this:** in the same terminal window as Steps 1 to 4. Check the line still starts with `(.venv)`. If you closed the window, open a new terminal in this folder ([how](#3-a-terminal-open-in-this-folder)) and run [Step 1b](#step-1-make-a-private-python-space) first.

**Windows:**

```powershell
python article_to_audio.py
```

**Mac:**

```bash
python3 article_to_audio.py
```

This reads [sample_article.md](sample_article.md) with the voice **Shivani** in Hindi, and saves the result in `out/article`. It takes about a minute and costs about ₹1.20. **You should see** the same eight lines as in the test, one per piece of the article, then:

```text
Saved article.wav (0.9 min) and chapters.json. Billable characters: 647
```

The short command uses these settings. Typing them out in full does exactly the same thing:

| Setting | Used by the short command | Change it with |
|---|---|---|
| The article | `sample_article.md` | `--article` |
| The voice | `Shivani` | `--voice` |
| The language | `hi-IN` (Hindi) | `--language` |
| Where the result goes | `out/article` | `--out` |

### Step 6: Listen to your result

Open the `out` folder inside this folder, then the `article` folder. You'll find:

| File | What it is | What to do with it |
|---|---|---|
| **article.wav** | The whole article, read aloud. | Double-click to play. It should sound like [sample.mp3](sample.mp3). |
| **chapters.json** | Each section heading and the second it starts at. | Open it in any text editor, or give it to whoever looks after your website ([how it's used](#add-a-player-to-the-article-page)). |

From the real run of the sample, `chapters.json` was:

```json chapters.json
{
  "source": "sample_article.md",
  "voice": "Shivani",
  "language": "hi-IN",
  "seconds": 52.1,
  "chapters": [
    {"title": "कैसे काम करता है यह सिस्टम", "start": 17.24},
    {"title": "निवासी क्या कहते हैं", "start": 40.34}
  ]
}
```

| Field | What it means |
|---|---|
| `source`, `voice`, `language` | Which article, voice and language were used. |
| `seconds` | The length of the whole article: 52.1 seconds. |
| `chapters` | One entry per `##` or `###` heading. `start` is the second it begins: the first section at 17.24 seconds, the second at 40.34. |

## Make it your own

### Use your own article

Save your article as a Markdown file (ending in `.md`) in this folder, say `my_article.md`. Most website editors can export Markdown, and a web page can be converted with free tools like [pandoc](https://pandoc.org). Or write it by hand in any text editor (Notepad, TextEdit, VS Code).

> **Save it as plain text, UTF-8.** Notepad and VS Code do this by default. **In TextEdit (Mac), first choose Format > Make Plain Text**, or the program can't read the file.

#### The rules for every line

| Kind of line | How to write it | Example | How it's read |
|---|---|---|---|
| **Title** | `# ` (one hash and a space), then the title. | `# शहर में बारिश के पानी को बचाने की नई पहल` | Slowly, with a 1.2 second pause after it. |
| **Section heading** | `## ` or `### `, then the heading. | `## निवासी क्या कहते हैं` | Slowly, with a 1 second pause before and half a second after. Gets its own entry in `chapters.json`. |
| **Paragraph** | Ordinary text. Lines next to each other are joined into one paragraph. | `छत से पानी एक पाइप के ज़रिए ...` | Normally, with a 0.6 second pause between paragraphs. |
| **Blank line** | Leave it empty. | | Ends the paragraph. |
| **List item** | `- ` or `* ` (a dash or star and a space), then the text. | `- पूरा सिस्टम लगाने में दो दिन लगते हैं।` | As its own short paragraph. The dash is not read. |
| **Picture** | `!`, the description in `[ ]`, then the picture's file name in `( )` | `![टंकी की तस्वीर](...)` (the sample's picture, `tank.jpg`) | **Left out.** |
| **Link** | The words in `[ ]`, then the web address in `( )` | `[नगर निगम की वेबसाइट](https://example.org)` | Only the words are read, not the address. |
| **Bold and italics** | `**bold**`, `*italics*` | `**ज़रूरी**` | The marks are removed and the word is read normally. |
| **Code block** | Between two lines of three backticks. | | **Skipped.** |
| **Table** | Rows with `\|` between the cells, and a line of dashes under the first row. | `\| City \| Trains \|` | One sentence per row, each cell after its column's name: "City: Pune, Trains: 12." |

All pauses are added on your computer, so they're free. Numbers and dates stay as written. Timbre 3 reads them the way a person would, so `60,000 लीटर` comes out right.

**Watch out for:** a space is needed after the hashes (`## Heading`, not `##Heading`), and only one to three hashes count as a heading. Anything else is read as an ordinary paragraph, hash marks and all.

#### Example: the sample article, explained

The left side is what's in [sample_article.md](sample_article.md) (long lines are shortened with `...`). The right side (after `->`) is an explanation and is **not** part of the file.

```text
# शहर में बारिश के पानी को बचाने की नई पहल          -> title: read slowly, then 1.2 s pause
                                                 -> blank line
शहर के कई मोहल्लों में अब छतों पर ...                 -> paragraph, read normally
                                                 -> blank line
![टंकी की तस्वीर](...)                             -> picture (tank.jpg): left out
                                                 -> blank line
## कैसे काम करता है यह सिस्टम                      -> 1 s pause, heading read slowly; chapter 1 starts here
                                                 -> blank line
छत से पानी एक पाइप के ज़रिए फ़िल्टर तक ...            -> 0.5 s pause, then the paragraph
                                                 -> blank line
- एक औसत घर साल में लगभग 60,000 लीटर ...           -> list item, read as its own paragraph
- पूरा सिस्टम लगाने में आमतौर पर दो दिन लगते हैं।        -> next list item
                                                 -> blank line
## निवासी क्या कहते हैं                             -> 1 s pause, heading read slowly; chapter 2 starts here
                                                 -> blank line
मोहल्ला समिति के ... [नगर निगम की वेबसाइट](...) देखें।  -> paragraph; the link is read as its words only
```

That is 8 pieces, so a real run sends 8 requests.

#### A blank template to start from

Copy this into a new file called `my_article.md`, then replace each part. This one is in English, so use `--language en-IN` when you run it (English has **not been tested** with this cookbook, so listen to a short test first).

```markdown
# The title of your article

The first paragraph. Say what happened, where and when.

## The first section heading

A paragraph for this section. Lines that sit next to each other are joined into one paragraph.

- A list item, read as its own short paragraph.
- Another list item.

## The second section heading

The last paragraph. Links like [this one](https://example.org) are read as their words only.
```

#### Run your own article

Test it for free first, the same way as in [Step 4](#step-4-test-it-for-free). This also shows the exact character count:

**Windows:**

```powershell
python dry_run.py article_to_audio.py --article my_article.md --out out/test_my_article
```

**Mac:**

```bash
python3 dry_run.py article_to_audio.py --article my_article.md --out out/test_my_article
```

Then run it for real:

**Windows:**

```powershell
python article_to_audio.py --article my_article.md --out out/my_article
```

**Mac:**

```bash
python3 article_to_audio.py --article my_article.md --out out/my_article
```

Your audio and chapter list are saved in `out/my_article`. Use a different `--out` folder for each article, or the new run replaces the old files.

#### Try a short test first

Before a long article in a new language or with a new voice, make a tiny article with just a title and one paragraph, run it for real (it costs a few paise), and listen. If it sounds right, run the whole article.

### Change the voice or language

Add `--voice` and `--language` to the command. For example, to read your article with the voice Yashraj in Hindi:

**Windows:**

```powershell
python article_to_audio.py --article my_article.md --voice Yashraj --language hi-IN --out out/my_article
```

**Mac:**

```bash
python3 article_to_audio.py --article my_article.md --voice Yashraj --language hi-IN --out out/my_article
```

| Option | What it means | Rules |
|---|---|---|
| `--voice` | The voice that reads the article. | One of the [13 voices](#the-13-voices) below. Spelling and capital letters matter. |
| `--language` | The language the article is written in, like `hi-IN` for Hindi or `en-IN` for English. | Must match the article. The program does not translate. See [Why is the sample in Hindi?](#why-is-the-sample-in-hindi) |

For news, pick a steady professional voice. For features and blogs, a warmer conversational voice suits the tone.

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

### Add feelings with audio tags

You can put a tag in angle brackets in your article where the voice should change, like `<slow>` before an important number. The effect lasts until the next tag or the end of that paragraph.

**Only these 13 tags work:**

| Kind | Tags |
|---|---|
| Laughter | `<giggle>` `<laugh>` |
| Breath | `<sigh>` `<exhales>` `<sniffles>` `<yawns>` `<coughs>` `<clears throat>` |
| Voice | `<whispers>` `<shouting>` `<excited>` |
| Pace | `<slow>` |
| Silence | `<pauses>` |

If you make a typo like `<wisper>`, the program stops and tells you **before anything is charged**.

**Tips for articles:**

- **Use tags sparingly.** A news reader who sighs or laughs sounds like an opinion.
- **Let the program handle pauses as silence, which is free.** Use `<pauses>` only inside a sentence, for example before a quote.
- **`<slow>` on figures that matter**, like a death toll or an exam date, gives listeners time to take them in.

### Save as MP3

The program saves WAV files, which are large. For a website, turn it into a small MP3 with the free tool [ffmpeg](https://ffmpeg.org/download.html) (on a Mac, you can install it with `brew install ffmpeg` if you use Homebrew). Then run (the same command on Windows and Mac):

```bash
ffmpeg -i out/article/article.wav -b:a 64k article.mp3
```

Speech sounds clean at 64 kbps.

### Add a player to the article page

This part is for whoever looks after your website. Put `article.mp3` and `chapters.json` on your web server (here, in a folder called `/audio/`), and add this to the article page. It shows an audio player and one button per section that jumps to that point:

```html
<audio id="listen" controls preload="none" src="/audio/article.mp3"></audio>
<ol id="chapters"></ol>
<script>
  fetch("/audio/chapters.json").then((r) => r.json()).then(({ chapters }) => {
    const list = document.getElementById("chapters");
    for (const c of chapters) {
      const item = document.createElement("li");
      const button = document.createElement("button");
      button.textContent = c.title;
      button.onclick = () => { const a = document.getElementById("listen"); a.currentTime = c.start; a.play(); };
      item.appendChild(button);
      list.appendChild(item);
    }
  });
</script>
```

## If something goes wrong

The program checks your article before it sends anything, so most mistakes cost nothing. Find the message you see:

| You see | What it means | How to fix it |
|---|---|---|
| `running scripts is disabled on this system` (Windows) | Windows blocks the activate command by default. | Run `Set-ExecutionPolicy -Scope Process Bypass`, answer `Y`, then run `.venv\Scripts\activate` again. This only affects the window you have open. |
| `python is not recognized` or the Microsoft Store opens (Windows) | Python isn't installed, or "Add python.exe to PATH" wasn't ticked. | Run the Python installer again, choose **Modify**, and tick **Add Python to environment variables**. Then close and reopen the terminal. |
| `command not found: python` (Mac) | A Mac calls it `python3`. | Use the **Mac** boxes in this guide, which all say `python3`. |
| `No module named 'dotenv'` or `No module named 'requests'` | The add-ons aren't installed, or `(.venv)` isn't active. | Run [Step 1b](#step-1-make-a-private-python-space), then [Step 2](#step-2-install-the-add-ons) again. |
| `Error: Set GNANI_API_KEY in your environment or in a .env file.` | The program can't find your key. | Check there is a file named exactly `.env` (not `.env.txt`) in this folder, with your key in it. See [Step 3](#step-3-add-your-api-key). |
| `Error: GNANI_API_KEY should start with vach_...` | The key was pasted with extra characters. | Open `.env` and make sure the line is `GNANI_API_KEY=vach_...` with no quotes or spaces. |
| `Timbre API returned 401` or `403` | The key is wrong or has expired. | Copy a fresh key from [app.gnani.ai](https://app.gnani.ai). |
| `Error: File not found: my_article.md` | There's no file with that name in this folder. | Check the spelling after `--article`, and that the file is saved in this folder. |
| `Error: Unknown audio tag(s) ['wisper']` | A tag in your article is misspelled or not supported. | Fix it using the [list of 13 tags](#add-feelings-with-audio-tags). |
| `'Shivani ' is not a voice this cookbook uses` | The name after `--voice` is misspelled. | Use a name from the [voice list](#the-13-voices), exactly as written. |
| `The article has no readable text.` | After removing pictures, code and marks, nothing was left to read. | Check the file has ordinary text, not only pictures or code. |
| A heading shows as `paragraph` in the test, or the `#` marks are read aloud | The heading has no space after the hashes (`##Heading`), or has four or more hashes. | Write `## Heading` with one to three hashes and a space. See [the rules for every line](#the-rules-for-every-line). |
| The test stops part-way through your article, with fewer lines than expected | A code block was opened with three backticks but never closed, so the rest of the file is skipped. | Add the closing line of three backticks, or remove the opening one. |
| `Retrying (1 of 3): the API sent back empty audio` | A temporary hiccup at Gnani's end. | Nothing. The program tries again by itself. |
| `.env.txt` instead of `.env` (Windows) | Notepad added `.txt` when saving. | Run `ren .env.txt .env` in the terminal. |
| The voice sounds wrong or reads Hindi words like English | The article is Hindi typed in English letters, or `--language` doesn't match the article. | Use Hindi in Hindi script and check `--language`. See [Why is the sample in Hindi?](#why-is-the-sample-in-hindi) |

## How it works, in one picture

```mermaid
flowchart LR
  A[sample_article.md<br/>the article] --> B[Split into title,<br/>headings, paragraphs]
  B --> C[Clean for speech<br/>and check tags]
  C --> D[Send each piece<br/>to Timbre 3]
  D --> E[Join with pauses<br/>and note section times]
  E --> F[out/article/article.wav<br/>out/article/chapters.json]
```

Reading it left to right:

1. **The article** is the Markdown file you give it.
2. **Split into pieces.** The program goes through the file line by line and sorts it into the title, section headings and paragraphs. Each table row becomes a sentence. Code blocks are skipped.
3. **Clean for speech and check tags.** Pictures are dropped, links keep only their words, and bold and italic marks are removed. Then every tag is checked against the allowed list. If anything is wrong, it stops here, before spending anything.
4. **Send each piece to Timbre 3.** Every piece is its own request, so a slow heading never slows the paragraph after it. Titles and headings get a `<slow>` tag. Very long paragraphs are split at the end of a sentence first.
5. **Join with pauses and note section times.** The pieces are joined with silences of different lengths (longest after the title, shorter between paragraphs). These pauses are added on your computer, so they're free. While joining, the program writes down the second each heading starts.
6. **The finished files** land in `out/article`.

## For developers: how the code works

Everything is in one file, [article_to_audio.py](article_to_audio.py). The main pieces:

| Part of the file | What it does |
|---|---|
| `timbre-client` block (top) | A small client for the Timbre 3 REST API, shared by every cookbook. It retries empty audio and fixes the WAV header. The same block is used in the other Timbre cookbooks, so if you change it, change it there too. |
| [dry_run.py](dry_run.py) (separate file) | Swaps `requests.post` for a fake that returns a beep as long as the text, runs `article_to_audio.py` unchanged, logs every request to `out/dry_run_requests.json` and prints the billable character count. |
| `GAP_MS` | The silence lengths around titles, headings and paragraphs. |
| `ALLOWED_TAGS`, `check_tags()` | The 13 supported tags, and a check that fails before any paid request. |
| `split_long()` | Splits paragraphs over 800 characters at sentence ends and carries the active tag across. |
| `clean_inline()` | Removes Markdown that shouldn't be read aloud. |
| `parse_article()` | Turns the Markdown file into title, heading and paragraph blocks. |
| `main()` | Validates, synthesises each block, adds the gaps, tracks chapter start times and saves both files. |

The script splits the article into heading blocks and paragraph blocks. Images and code blocks are dropped, and links keep only their text. Every block is its own request, so a `<slow>` heading never slows the paragraph after it. Silence between blocks is added locally.

### Step 1: Clean the Markdown for speech

```python
text = re.sub(r"!\[[^\]]*\]\([^)]*\)", "", text)  # images
text = re.sub(r"\[([^\]]+)\]\([^)]*\)", r"\1", text)  # links
text = re.sub(r"`([^`]*)`", r"\1", text)  # inline code
text = re.sub(r"(\*\*|__|\*|_)(.+?)\1", r"\2", text)  # bold and italics
```

Numbers and dates stay as written. Timbre normalizes them, so `60,000 लीटर` is read the way a person would say it.

### Step 2: Read headings a little slower

Listeners can't see the page, so structure has to be heard. Titles and headings get a `<slow>` tag and longer silence around them.

```python
GAP_MS = {"after_title": 1200, "before_heading": 1000, "after_heading": 500, "paragraph": 600}
...
text = f"<slow> {block['text']}" if block["kind"] != "paragraph" else block["text"]
```

### Step 3: Synthesize and track chapter times

Every request names the Timbre 3 model, set once as `MODEL` at the top of the script. Long paragraphs are split at sentence ends with the same tag-carrying helper used in the audiobook cookbook.

```python
if block["kind"] == "heading":
    chapters.append({"title": block["text"], "start": round(cursor, 2)})
...
audio = client.synthesize(chunk, voice=args.voice, model=MODEL,
                          language=args.language, audio_config=AUDIO)
```

### Command-line options

| Option | Default | Meaning |
|---|---|---|
| `--article` | `sample_article.md` | The Markdown article to read |
| `--voice` | `Shivani` | The Timbre 3 voice |
| `--language` | `hi-IN` | The article's language |
| `--out` | `out/article` | The folder to save `article.wav` and `chapters.json` in |

Defaults are found next to the script, so it runs from any folder.

## Accessibility

Audio should sit alongside the text, never in place of it, so keep the full article on the page. Label the player clearly ("Listen to this article") and check that the chapter buttons work with a keyboard.

## Cost

Gnani charges ₹18 per 10,000 characters, and tags count as characters (angle brackets included). The sample article is 647 characters, so it costs about ₹1.20. A 1,000-word Hindi article is roughly 5,000 to 6,000 characters, about ₹9 to ₹10.80. Because the pauses are added on your computer, the only tag cost is the `<slow>` on the title and each heading. [Step 4](#step-4-test-it-for-free) tells you the exact count for your own article before you spend anything.

| Service | What it does | Price |
|---|---|---|
| Timbre (`timbre-v3.0`) | Text to speech | ₹18 per 10,000 characters (₹1.80 per 1,000) |

Rates are from [app.gnani.ai](https://app.gnani.ai) as of 25 Nov 2026 and can change, so check there before you plan a budget.

> **Last tested:** 23 Nov 2026 with `timbre-v3.0`, Python 3.14.

## Next steps

Other Timbre cookbooks that build on this one:

- **Audiobooks from public-domain literature**, for multi-voice long-form
- **SRT to timed voiceover**, when the article has a video version
- **Hourly news bulletin**, to turn the newsroom's wire into an on-air bulletin
- **Low-latency narration server**, to read text aloud while it is still arriving, such as a live blog or an AI answer
- **Accessible textbook chapters for visually impaired students**, for a clip per paragraph, a playlist per heading, and tables and maths read out properly

<details>
<summary><strong>Full script</strong> (the whole of article_to_audio.py, for reading on the web)</summary>

```python article_to_audio.py
"""Turn a news article or blog post (Markdown) into listen-to-article audio with chapter markers.

Usage:
    python3 article_to_audio.py --article sample_article.md --voice "Shivani" --language hi-IN --out out/article
"""

from __future__ import annotations

import argparse
import io
import json
import os
import re
import wave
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

MAX_CHARS = 800
AUDIO = AudioConfig(sample_rate=24000)  # speech-only audio for a web player
# Gaps are added locally as silence, which costs nothing. A <pauses> tag would be billed.
GAP_MS = {"after_title": 1200, "before_heading": 1000, "after_heading": 500, "paragraph": 600}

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
SILENCE_TAGS = {"pauses"}
TAG_RE = re.compile(r"<([^<>\n]+)>")


def check_tags(text: str) -> None:
    """Fail fast on tags the API would silently drop."""
    unknown = sorted({t for t in TAG_RE.findall(text) if t not in ALLOWED_TAGS})
    if unknown:
        raise ValueError(
            f"Unknown audio tag(s) {unknown} in {text[:60]!r}. "
            "The API strips unknown tags without an error, so fix them first."
        )


def read_wav(data: bytes):
    with wave.open(io.BytesIO(data)) as w:
        params = w.getparams()
        frames = w.readframes(w.getnframes())
    if not frames and len(data) > 44:  # some streamed WAVs carry a zero data size
        frames = data[44:]
    return params, frames


def silence(params, ms: int) -> bytes:
    return b"\x00" * int(params.framerate * ms / 1000) * params.sampwidth * params.nchannels


def seconds(params, frames: bytes) -> float:
    return len(frames) / (params.framerate * params.sampwidth * params.nchannels)


def write_wav(path: Path, params, frames: bytes) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(path), "wb") as w:
        w.setnchannels(params.nchannels)
        w.setsampwidth(params.sampwidth)
        w.setframerate(params.framerate)
        w.writeframes(frames)


SENTENCE_END = re.compile(r"(?<=[.!?।])\s+")


def split_long(text: str, max_chars: int = MAX_CHARS) -> list[str]:
    """Split at sentence ends and carry the active tag into the next chunk."""
    if len(text) <= max_chars:
        return [text]
    chunks, current = [], ""
    for sentence in SENTENCE_END.split(text):
        if current and len(current) + len(sentence) + 1 > max_chars:
            chunks.append(current)
            current = sentence
        else:
            current = f"{current} {sentence}".strip()
    if current:
        chunks.append(current)
    carried, active = [], None
    for chunk in chunks:
        first = TAG_RE.match(chunk.lstrip())
        if active and not (first and first.group(1) not in SILENCE_TAGS):
            chunk = f"<{active}> {chunk}"
        carried.append(chunk)
        delivery = [t for t in TAG_RE.findall(chunk) if t not in SILENCE_TAGS]
        if delivery:
            active = delivery[-1]
    return carried


def clean_inline(text: str) -> str:
    """Strip Markdown that should not be read aloud, keep link text."""
    text = re.sub(r"!\[[^\]]*\]\([^)]*\)", "", text)  # images
    text = re.sub(r"\[([^\]]+)\]\([^)]*\)", r"\1", text)  # links
    text = re.sub(r"`([^`]*)`", r"\1", text)  # inline code
    text = re.sub(r"(\*\*|__|\*|_)(.+?)\1", r"\2", text)  # bold and italics
    return re.sub(r"\s+", " ", text).strip()


def table_cells(line: str) -> list[str]:
    return [clean_inline(c.replace("\\|", "|")) for c in re.split(r"(?<!\\)\|", re.sub(r"^\||(?<!\\)\|$", "", line))]


def read_table(lines: list[str]) -> list[str]:
    """A Markdown table as sentences, one per row, each cell after its column's name: 'City: Pune, Trains: 12.'"""
    heads, rows = table_cells(lines[0]), [table_cells(line) for line in lines[2:]]
    said = [", ".join(f"{h}: {c}" if h else c for h, c in zip(heads + [""] * len(row), row) if c) for row in rows]
    return [row + ("" if row[-1] in ".।?!" else ".") for row in said if row]


TABLE_RULE_RE = re.compile(r"\|?\s*:?-+:?\s*(?:\|\s*:?-+:?\s*)*\|?")  # the |---|---| line under a table's first row


def parse_article(path: Path) -> list[dict]:
    """Return blocks: title (#), heading (##, ###) and paragraph. A table becomes a sentence per row. Code blocks are skipped."""
    blocks, buffer, in_code = [], [], False

    def flush() -> None:
        if buffer:
            text = clean_inline(" ".join(buffer))
            if text:
                blocks.append({"kind": "paragraph", "text": text})
            buffer.clear()

    lines = [raw.strip() for raw in path.read_text(encoding="utf-8").splitlines()]
    table_end = 0
    for n, line in enumerate(lines):
        if n < table_end:
            continue
        if line.startswith("```"):
            in_code = not in_code
            flush()
            continue
        if in_code:
            continue
        if "|" in line and n + 1 < len(lines) and "|" in lines[n + 1] and TABLE_RULE_RE.fullmatch(lines[n + 1]):
            flush()
            table_end = next((i for i in range(n + 2, len(lines)) if "|" not in lines[i]), len(lines))
            blocks += [{"kind": "paragraph", "text": row} for row in read_table(lines[n:table_end])]
            continue
        if not line:
            flush()
        elif match := re.match(r"^(#{1,3})\s+(.+)$", line):
            flush()
            kind = "title" if len(match.group(1)) == 1 else "heading"
            blocks.append({"kind": kind, "text": clean_inline(match.group(2))})
        elif line.startswith(("- ", "* ")):
            flush()
            blocks.append({"kind": "paragraph", "text": clean_inline(line[2:])})
        else:
            buffer.append(line)
    flush()
    return blocks


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--article", type=Path, default=HERE / "sample_article.md")
    parser.add_argument("--voice", default="Shivani")
    parser.add_argument("--language", default="hi-IN")
    parser.add_argument("--out", type=Path, default=HERE / "out/article")
    args = parser.parse_args()

    blocks = parse_article(args.article)
    for block in blocks:
        check_tags(block["text"])

    client = TimbreClient()
    params, frames, chapters, billable, cursor = None, [], [], 0, 0.0

    previous = None
    for block in blocks:
        if previous is not None and params is not None:
            if previous == "title":
                ms = GAP_MS["after_title"]
            elif block["kind"] == "heading":
                ms = GAP_MS["before_heading"]
            elif previous == "heading":
                ms = GAP_MS["after_heading"]
            else:
                ms = GAP_MS["paragraph"]
            frames.append(silence(params, ms))
            cursor += ms / 1000
        if block["kind"] == "heading":
            chapters.append({"title": block["text"], "start": round(cursor, 2)})

        # Titles and headings are read a little slower so listeners can follow the structure.
        text = f"<slow> {block['text']}" if block["kind"] != "paragraph" else block["text"]
        for chunk in split_long(text):
            audio = client.synthesize(chunk, voice=args.voice, model=MODEL,
                                      language=args.language, audio_config=AUDIO)
            billable += len(chunk)
            p, f = read_wav(audio)
            params = params or p
            frames.append(f)
            cursor += seconds(params, f)
        previous = block["kind"]
        print(f"  {block['kind']:<9} {block['text'][:55]}")

    if params is None:
        raise SystemExit("The article has no readable text.")
    write_wav(args.out / "article.wav", params, b"".join(frames))
    meta = {"source": args.article.name, "voice": args.voice, "language": args.language,
            "seconds": round(cursor, 1), "chapters": chapters}
    (args.out / "chapters.json").write_text(json.dumps(meta, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Saved article.wav ({cursor / 60:.1f} min) and chapters.json. Billable characters: {billable}")


if __name__ == "__main__":
    run(main)
```

</details>
