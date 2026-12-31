# Anki text to speech: make a deck that speaks Hindi

> **Reading this in VS Code, Notepad or TextEdit?** You're looking at the raw text, full of symbols like `#`, `**`, `|` and `` ``` ``. In **VS Code**, press **Ctrl + Shift + V** (Mac: **Cmd + Shift + V**) to see the formatted page, with real headings, bold text, tables and clickable links. On GitHub the page is formatted automatically.

Add Hindi text to speech to Anki flashcards: turn a word list into an Anki deck with a spoken word and example sentence on each card. The voice is Timbre 3, Gnani's text-to-speech service.

> **Hear the result first:** open [sample.mp3](sample.mp3). It is 38 seconds: the 12 cards of the sample deck in order, each word followed by its example sentence. All of it is made from [hindi_words.csv](hindi_words.csv).

| | |
|---|---|
| **Time needed** | About 20 minutes the first time |
| **Difficulty** | Beginner, no coding needed |
| **Language of the sample** | Hindi words, written in Hindi script (देवनागरी), with English meanings. See [Which languages does this work with?](#which-languages-does-this-work-with) |
| **What else you need** | [Anki](https://apps.ankiweb.net), the free flashcard app, to study the deck. You can make and hear the deck without it. |

> **Not tested inside Anki yet.** The deck file was opened and checked, piece by piece, but it was not imported into the Anki app. Import the sample deck first, and [back up your collection](#before-you-share-or-rely-on-a-deck) before you import into one you care about.

## Contents

1. [What this does, in plain words](#what-this-does-in-plain-words)
2. [Which languages does this work with?](#which-languages-does-this-work-with)
3. [What's in this folder](#whats-in-this-folder)
4. [Before you start (one time only)](#before-you-start-one-time-only)
5. [How to copy the commands in this guide](#how-to-copy-the-commands-in-this-guide)
6. [Run it, step by step](#run-it-step-by-step)
7. [Make it your own](#make-it-your-own)
8. [Change the list and keep your progress](#change-the-list-and-keep-your-progress)
9. [If something goes wrong](#if-something-goes-wrong)
10. [How it works, in one picture](#how-it-works-in-one-picture)
11. [For developers: how the code works](#for-developers-how-the-code-works)
12. [Before you share or rely on a deck](#before-you-share-or-rely-on-a-deck)
13. [Next steps](#next-steps)
14. [Common questions](#common-questions)

## What this does, in plain words

**Anki** is a free app for learning with flashcards. A set of cards is called a **deck**. Anki shows you a card, you try to remember the answer, and it picks the day to show you that card again.

The sample is for Kavitha, a made-up nurse from Chennai who is starting work at a hospital in Bhopal. She speaks Tamil and English and needs everyday Hindi. She wants to hear each word, not only read it.

**You give it one small file:**

| File | What's in it | Example from the sample |
|---|---|---|
| [hindi_words.csv](hindi_words.csv) | One word on each line, with its meaning and an example sentence. It is a CSV file: a simple table saved as text, which Excel and Google Sheets can open. | `दर्द`, "pain", `दर्द कहाँ हो रहा है?` ("Where does it hurt?") |

| Step | What happens | Who does it |
|---|---|---|
| 1 | Each word and each example sentence is read aloud | **Timbre 3**, Gnani's text-to-speech service (it turns written text into speech) |
| 2 | Silence is cut from the ends, and every clip (short sound file) gets the same loudness | Your computer |
| 3 | The words and sounds are packed into one Anki deck file | Your computer |

**You get:**

| You get | What it is |
|---|---|
| `hindi_words.apkg` | The deck, with all its sounds inside. `.apkg` is Anki's own file type. |
| `preview.html` | A web page with every word and a play button, to check the voice before you import |

On each card, the front shows the word and says it. The back adds the meaning, how to say it in English letters, and the example sentence, also spoken. The sounds are inside the deck, so **studying doesn't use your Gnani account or the internet**.

## Which languages does this work with?

The words come only from your list. Nothing is translated, so you write the meanings yourself.

| Add this to the command | Write the words in | What to expect |
|---|---|---|
| Nothing (`hi-IN` is already set) | **Hindi, in Hindi script** | **Recommended.** This is what the sample uses and what was tested. |
| `--language ta-IN`, `mr-IN`, `en-IN` or another language Timbre 3 speaks | That language, in its own script | **Not tested.** Listen to the preview page before you import. |

The `meaning`, `roman` and `example_meaning` cells are never spoken, so they can be in any language. One list is read in one language. Make a separate list, and so a separate deck, for each language you learn.

**Why Hindi script and not English letters?** The voice reads exactly what you write. `kal` typed in English letters can be read in more than one way, so the voice may guess wrong. **Hindi typed in English letters is not recommended, and not tested.** Put the English letters in the `roman` cell, which is shown but not spoken.

> **Tip: typing in Hindi script without a Hindi keyboard.** Use [Google Input Tools](https://www.google.com/inputtools/try/) or the Hindi keyboard built into Windows, Mac or your phone. You type `paanee` in English letters and it turns into `पानी` as you go. Paste the result into your file.

## What's in this folder

| File | What it is | Do you need to change it? |
|---|---|---|
| [make_anki_deck.py](make_anki_deck.py) | **The program itself.** You run this. | No |
| [dry_run.py](dry_run.py) | **The tester.** Runs the program against a pretend Gnani service, so nothing is sent to Gnani ([Step 4](#step-4-do-a-test-run)). | No |
| [hindi_words.csv](hindi_words.csv) | **The word list:** 12 Hindi words for a hospital. | **Yes**, to use your own ([how](#write-your-own-word-list)) |
| [preview_template.html](preview_template.html) | The empty web page that the program fills in. | No |
| [check_rules.py](check_rules.py) | Automatic checks of the list rules and the deck file, for developers. | No |
| [.env.example](.env.example) | **A template for your private API key.** You copy it to a file called `.env`. | **Yes, once** ([Step 3](#step-3-add-your-api-key)) |
| [requirements.txt](requirements.txt) | The list of Python add-ons this program needs. | No |
| [sample.mp3](sample.mp3) | What the cards sound like. | No |
| `out/` | Appears after your first run. Your decks and sounds are saved here. | No |
| `.venv/` | Appears after [Step 1](#step-1-make-a-private-python-space). Python's private copy of the add-ons. | No |

**Everything you need is in this folder,** besides Python, the add-ons from [Step 2](#step-2-install-the-add-ons), your API key, and Anki.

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

- **Windows:** open this folder (`094-anki-text-to-speech`) in File Explorer. Click the address bar at the top, type `powershell` and press **Enter**. A blue or black window opens, already inside this folder.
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
python dry_run.py make_anki_deck.py --out out/test_deck
```

**Mac:**

```bash
python3 dry_run.py make_anki_deck.py --out out/test_deck
```

**You should see** one line per clip, then a summary. In this box, `...` stands for lines left out:

```text
12 words. Making 22 clip(s), 277 characters.
    1   0.3s  पानी
    2   1.6s  थोड़ा पानी पी लीजिए।
   ...
   22   0.3s  हाँ
Saved hindi_words_test.apkg and preview_test.html to out\test_deck. Deck: Hindi words (test). Words: 12 (12 new, 0 changed, 0 the same). Characters: 277
[dry run] 22 request(s), 277 characters
```

(On a Mac the folder is shown as `out/test_deck`.) If you run it a second time, it says `Characters: 0`, because the beeps are already saved. If the Hindi shows as boxes, only the terminal's font is missing it: the files are fine.

This deck beeps instead of speaking, because nothing was really sent. That's expected. **Don't import it into Anki.** If you do, it goes into its own deck called "Hindi words (test)", which you can delete.

### Step 5: Run it for real

**Where to type this:** in the same terminal window as Steps 1 to 4. Check the line still starts with `(.venv)`. If you closed the window, open a new terminal in this folder ([how](#3-a-terminal-open-in-this-folder)) and run [Step 1b](#step-1-make-a-private-python-space) first. This step uses the real key you saved in [Step 3](#step-3-add-your-api-key), and credits from your Gnani account.

**Windows:**

```powershell
python make_anki_deck.py
```

**Mac:**

```bash
python3 make_anki_deck.py
```

This takes under a minute. **You should see:**

```text
12 words. Making 22 clip(s), 277 characters.
    1   0.6s  पानी
    2   1.6s  थोड़ा पानी पी लीजिए।
    3   0.6s  दवा
    4   1.9s  यह दवा खाने के बाद लीजिए।
   ...
   22   0.5s  हाँ
Saved hindi_words.apkg and preview.html to out\hindi_words. Deck: Hindi words. Words: 12 (12 new, 0 changed, 0 the same). Characters: 277
```

Each line shows the clip number, its length and the words. The voice varies a little each time, so your lengths may differ slightly. There are 22 clips, not 24, because `हाँ` has no example and `कल` is on two cards but needs only one sound. Run it again and it says `Characters: 0`, because nothing changed. If you edit the list, only new and edited words are sent.

### Step 6: Listen, then import into Anki

Open the `out` folder inside this folder, then `hindi_words`. You'll find:

| File | What it is | How to open it |
|---|---|---|
| `preview.html` | Every card with play buttons | Double-click it. It opens in your browser. |
| `hindi_words.apkg` | The deck for Anki | Import it (below) |
| `clips/` | The sounds, as MP3 files | Keep it. The preview page plays from it, and a re-run skips words that haven't changed. |
| `hindi_words_memory.json` | When each card last changed | Nothing to open. Keep it, so Anki updates only the cards you changed. |

**First, listen to the preview page.** If a word sounds wrong, [fix it](#fix-a-word-that-sounds-wrong) before you import. **Then import the deck on your computer:**

1. Install Anki from [apps.ankiweb.net](https://apps.ankiweb.net) and open it.
2. Choose **File > Import** and pick `hindi_words.apkg`.
3. Keep the settings Anki shows, and click **Import**.
4. A deck called **Hindi words** appears. Click it, then **Study Now**. Each card should say its word as it opens.
5. **To study on your phone,** press **Sync** in Anki on the computer, then sync in the phone app with the same AnkiWeb account. The sounds are MP3, which the [Anki manual](https://docs.ankiweb.net/media.html) calls the most universally supported sound format across its apps.

## Make it your own

### Write your own word list

1. Make a new spreadsheet in Excel or Google Sheets.
2. Put the column names on the first line, exactly as in the table below.
3. Write one word on each line after it.
4. Save it in this folder as `my_words.csv`. In **Excel**, choose **File > Save As** and the type **CSV UTF-8 (Comma delimited)**. In **Google Sheets**, choose **File > Download > Comma-separated values**, then move the file from your Downloads folder into this one and rename it `my_words.csv`.

> **To open a CSV file in Excel again,** use **Data > From Text/CSV**, not a double-click. Excel can scramble the Hindi in a CSV file that it opens directly. If that happens, close it without saving. The program stops if it finds scrambled letters.

| Column | What goes in it | Needed? |
|---|---|---|
| `word` | The word to learn. Shown and spoken. | **Yes** |
| `meaning` | What it means | **Yes** |
| `roman` | How to say it, in English letters | No |
| `example` | A sentence with the word. Shown and spoken, up to 300 characters. | No |
| `example_meaning` | What the sentence means | No |
| `say` | What the voice should say instead of the word ([when to use it](#fix-a-word-that-sounds-wrong)) | No |
| `id` | A name for this card, for a word that is in the list twice | No |

You can leave out any column that isn't needed. You can also type the file by hand in Notepad or VS Code. This is a complete list:

```text
word,meaning,example
नाम,name,आपका नाम क्या है?
चाय,tea,"एक चाय, बिना चीनी।"
कल,yesterday,
```

- **If a cell has a comma in it, put double quotes around that cell**, as in the second word. Excel and Google Sheets do this for you.
- **An empty cell still needs its comma**, as in the last line. A word with no example gets a card with one sound.

**Windows:**

```powershell
python make_anki_deck.py --words my_words.csv
```

**Mac:**

```bash
python3 make_anki_deck.py --words my_words.csv
```

The deck is saved in `out/my_words` and is called "My words" in Anki. To choose another name, add `--deck "Hindi for work"`. **Pick the name once.** A new name makes a new deck with new cards. If you use `--out`, give each list its own folder, because `preview.html` shows only the last list.

To check your list first without sending anything:

**Windows:**

```powershell
python dry_run.py make_anki_deck.py --words my_words.csv --out out/test_mine
```

**Mac:**

```bash
python3 dry_run.py make_anki_deck.py --words my_words.csv --out out/test_mine
```

### One word with two meanings

`कल` means both "yesterday" and "tomorrow". Give each meaning its own line, and write something in the `id` cell of the second one:

```text
word,meaning,example,id
कल,yesterday,मैं कल आई थी।,
कल,tomorrow,आप कल फिर आइए।,kal-tomorrow
```

Without the `id`, the program stops and tells you which line repeats. Two lines that are the same in every cell are used once.

### Fix a word that sounds wrong

The voice hears one word with no sentence around it, so it has less to go on than you do.

**Write short forms in full.** The voice misreads a short form such as `डॉ.` or `कि.मी.` when it stands alone. Put the full word in the `say` cell. The card still shows what you typed in `word`:

```text
word,meaning,say
डॉ.,Dr. (short for doctor),डॉक्टर
कि.मी.,kilometre,किलोमीटर
```

The `say` cell is only for the word. In an example sentence, write the full word instead.

If the text is right but the clip sounds odd, make that sound again. Copy the word from your list:

**Windows:**

```powershell
python make_anki_deck.py --redo पानी
```

**Mac:**

```bash
python3 make_anki_deck.py --redo पानी
```

This sends the word and its example again. For your own list, add `--words my_words.csv`.

### Also learn from the meaning to the word

Add `--both-ways` to get a second card for each word, which shows the meaning and asks for the word:

**Windows:**

```powershell
python make_anki_deck.py --both-ways
```

**Mac:**

```bash
python3 make_anki_deck.py --both-ways
```

No new sound is needed. You can turn it on later: the next import adds the new cards beside the old ones. Then add it every time, because leaving it out empties the second cards. Turning it on or off updates every card, which also [replaces edits you made inside Anki](#change-the-list-and-keep-your-progress).

### Change the voice or the speed

- **Voice:** add `--voice` and a name, such as `--voice Prakash`.
- **Speed:** Timbre 3 has three speeds. Add `--speed 0.8` for slower or `--speed 1.2` for faster. Normal is `1.0`.

Either one makes every sound again, and so updates every card. Use the same options every time you run that list.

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

You can listen to the voices in the Gnani docs at [docs.gnani.ai](https://docs.gnani.ai). The sample uses Shivani.

### Add feelings with audio tags

**Audio tags** are words in angle brackets that change how a line is spoken. In an example cell, `<slow> धीरे-धीरे चलिए।` is read slowly, and the card shows only the sentence. The effect lasts until the next tag or the end of the cell.

**Timbre 3 supports these 13 audio tags, and no others:**

| Kind | Tags |
|---|---|
| Laughter | `<giggle>` `<laugh>` |
| Breath | `<sigh>` `<exhales>` `<sniffles>` `<yawns>` `<coughs>` `<clears throat>` |
| Voice | `<whispers>` `<shouting>` `<excited>` |
| Pace | `<slow>` |
| Silence | `<pauses>` (about half a second) |

If you make a typo like `<wisper>`, the program stops and tells you **before anything is sent**. Tags suit sentences better than single words.

## Change the list and keep your progress

Your list can grow while you study. Edit it, run the same command, and import the new `.apkg` file into Anki again. Each card carries a hidden ID made from the deck name and the word, and Anki uses it to find the card it already has.

| You change this in the list | What the next import should do |
|---|---|
| A meaning, an example or a sound | Updates the card. Your review history stays. |
| Add a new line | Adds a new card |
| The order of the lines | Nothing changes for cards you already have |
| The voice, the speed or `--both-ways` | Updates **every** card. Your review history stays. |
| Delete a line | **Nothing.** Importing never deletes cards. The program lists the word, so you can delete the card in Anki. |
| Fix the spelling of a word | Makes a **new** card, unless you do the step below |

**To fix a spelling and keep the history,** put the old spelling in the `id` cell of that line, then correct the word. If `पनी` should be `पानी`:

```text
word,meaning,id
पानी,water,पनी
```

**If you edited a card inside Anki,** your edit stays until that card changes on your computer: you edit its line, make its sound again with `--redo`, or change the voice, the speed or `--both-ways`. The next import then puts the list's text back. **Make edits you want to keep in the list, not in Anki.**

**Four things to leave alone:** the deck name, the file name of the list (the deck name comes from it), any `id` you already wrote, and the fields of the card type in Anki. You can rename the deck, or move cards to another deck, inside Anki.

After many changes, old sounds can stay behind in Anki. **Tools > Check Media** finds them and offers to delete them.

## If something goes wrong

The program checks the whole list before it sends anything. Find the message you see:

| You see | What it means | How to fix it |
|---|---|---|
| `running scripts is disabled on this system` (Windows) | Windows blocks the activate command by default. | Run Option A or Option B from [Step 1b](#step-1-make-a-private-python-space), then run `.venv\Scripts\activate` again. If it is still blocked, your company may control this setting: type `cmd`, press **Enter**, and run `.venv\Scripts\activate` there. |
| `python is not recognized` or the Microsoft Store opens (Windows) | Python isn't installed, or "Add python.exe to PATH" wasn't ticked. | Run the Python installer again, choose **Modify**, and tick **Add Python to environment variables**. Then close and reopen the terminal. |
| `command not found: python` (Mac) | A Mac calls it `python3`. | Use the **Mac** boxes in this guide, which all say `python3`. |
| `Error: Set GNANI_API_KEY in your environment or in a .env file.` | The program can't find your key. | Check there is a file named exactly `.env` (not `.env.txt`) in this folder, with your key in it. See [Step 3](#step-3-add-your-api-key). |
| `Error: GNANI_API_KEY should start with vach_...` | The key was pasted with extra characters. | Open `.env` and make sure the line is `GNANI_API_KEY=vach_...` with no quotes or spaces. |
| `Timbre API returned 401` or `403` | The key is wrong or has expired. | Copy a fresh key from [app.gnani.ai](https://app.gnani.ai). |
| `No module named 'dotenv'`, `'requests'`, `'genanki'` or `'lameenc'` | The add-ons aren't installed, or `(.venv)` isn't active. | Run [Step 1b](#step-1-make-a-private-python-space), then [Step 2](#step-2-install-the-add-ons) again. |
| `Error: File not found: my_words.csv` | The file name is wrong, or the file isn't in this folder. | Check the spelling, and that it isn't saved as `my_words.csv.txt`. |
| `Error: my_words.xlsx is a spreadsheet file. ...` | The program reads CSV, not Excel files. | In Excel, choose **File > Save As > CSV UTF-8 (Comma delimited)**, and use that file. |
| `Error: my_words.csv is not saved as UTF-8 text, ...` | The Hindi letters were lost or scrambled when the file was saved, often as `???`. | Open your original spreadsheet and save it as **CSV UTF-8 (Comma delimited)**. |
| `Error: The letters in my_words.csv are scrambled: 'à¤ªà¤¾...'. ...` | A program, often Excel, opened the file the wrong way and saved it like that. | Go back to your original file, or copy the words again. In Excel, open a CSV file with **Data > From Text/CSV**. |
| `Error: ... is a folder. After --words, give the name of your .csv file.` | You gave a folder. | Write the file name: `--words my_words.csv`. |
| `error: unrecognized arguments: words.csv` | The file name has a space in it. | Put quotes around it: `--words "my words.csv"`. |
| `Error: my_words.csv: the first line must be column names. ...` | A column name is missing, misspelled or repeated. | Use the names in [this table](#write-your-own-word-list). The message shows what was found. |
| `Error: my_words.csv has no words. ...` | The file is empty, or has only column names. | Add your words and save the file. |
| `Error: my_words.csv, line 4: the meaning is empty. Fill it in, or delete the line.` (or `the word is empty`) | Every card needs a word and a meaning. | Fill in the cell, or delete the line. |
| `Error: my_words.csv, line 4: this row has more cells than the heading. ...` | Often a comma inside a cell. | Put double quotes around that cell: `"water, drinking"`. |
| `Error: my_words.csv, line 4: a double quote is missing or in the wrong place ...` | A cell starts with `"` but doesn't end with it. The mistake can be above the line named. | Add the missing quote. Inside a quoted cell, write a double quote twice: `""`. |
| `Error: my_words.csv, line 9: 'कल' is already on line 3. ...` | The word is there twice, with something different in it. | Delete one, or [give the second line an id](#one-word-with-two-meanings). |
| `Error: my_words.csv, line 4: there is nothing to say in '।'. ...` | A spoken cell holds only marks or tags. | Write a word in it, or empty the `example` cell. |
| `Error: my_words.csv, line 4: a cell to be spoken has 412 characters. ...` | The example is too long for a card. | Use a sentence of up to 300 characters. |
| `Error: Unknown audio tag(s) ['wisper'] ...` | A tag is misspelled or not supported. | Fix it using the [list of 13 tags](#add-feelings-with-audio-tags). |
| `Error: There is a < that is not part of a complete tag in ...` (or `>`) | A tag isn't closed, or you used the sign for "less than". | Close the tag, like `<slow>`, or write the words. |
| `Error: 'Shivni' is not a voice this cookbook uses. ...` | The voice name is misspelled. | Use a name from the [voice list](#the-13-voices), exactly as written. |
| `Error: 'hindi' is not a language code. ...` | The language is not written as a code. | Use a code from [this table](#which-languages-does-this-work-with). |
| `Error: The deck name is empty. ...` | There is nothing after `--deck`. | Write a name in quotes: `--deck "Hindi for work"`. |
| `Error: --redo: पनी is not in my_words.csv. ...` | That word isn't in the list you used. | Copy the word from the list, and check you added `--words`. |
| `Error: --out must be a folder, but ... is a file. ...` | There is already a file with that name. | Choose another name after `--out`. |
| `Error: my_words_memory.json in ... is damaged. ...` | The file that remembers when each card changed can't be read. | Delete it and run again. The next import updates every card, and your history stays. |
| `error: argument --speed: invalid choice: 1.1` | Timbre 3 has three speeds. | Use `0.8`, `1.0` or `1.2`. |
| `Error: Timbre sent audio in an unexpected format. ...` | The sound is not 16-bit mono. | Run the same command again. |
| `Note: line 7 is the same as line 3, so it is used once.` | Not an error. | Nothing, or delete one of the lines. |
| `Note: removed web formatting or old sound marks from 2 row(s).` | Not an error. Cells copied from a web page or another deck held codes such as `<b>` or `[sound:old.mp3]`. | Nothing. The card shows clean text. |
| `Note: no longer in the list: ...` | Not an error. You removed these words. | Delete the cards in Anki if you don't want them. |
| `Retrying (1 of 3): the API returned 429` or `sent back empty audio` | Gnani's service is busy, or had a short hiccup. | Nothing. The program tries again by itself. |
| `Error: The API returned 429 on all 4 tries ...` | Too many requests in a short time, for example from another program using the same key. | Wait a minute and run the same command. Finished clips are not sent again. |
| `Error: Could not reach the Timbre API: ...` | The internet connection dropped. | Check the connection and run the same command. Finished clips are not sent again. |
| `.env.txt` instead of `.env` (Windows) | Notepad added `.txt` when saving. | Run `ren .env.txt .env` in the terminal. |
| Anki imports the file but a card you edited in the list doesn't change | You edited that card in Anki after the deck file was made, or changed the card type's fields. | Change the line in the list and run again, or edit the card in Anki. |

## How it works, in one picture

```mermaid
flowchart LR
  A[hindi_words.csv] --> B[Check every row]
  B --> C[Timbre 3 reads<br/>words and examples]
  C --> D[Trim, even out,<br/>save as MP3]
  D --> E[preview.html]
  D --> F[hindi_words.apkg]
  B --> F
  F --> G[Import into Anki]
```

Reading it left to right:

1. **hindi_words.csv** holds the words.
2. **Check every row** stops at the first mistake, before anything is sent.
3. **Timbre 3 reads words and examples**, one clip for each different text.
4. **Trim, even out, save as MP3** cuts the silence and sets the same loudness.
5. **preview.html** lets you listen first.
6. **hindi_words.apkg** holds the cards and the sounds in one file.
7. **Import into Anki** adds new cards and updates the ones you have.

## For developers: how the code works

Everything is in [make_anki_deck.py](make_anki_deck.py) and one page, [preview_template.html](preview_template.html). [genanki](https://github.com/kerrickstaley/genanki) writes the `.apkg` and `lameenc` encodes the MP3s.

- **Settings:** `VOICE`, `RATE`, `BITRATE`, `LEVEL` and the others are just below the `timbre-client` block. `RATE` sets the request, the check of the reply and the MP3 together. Changing one of them makes every clip again.
- **Trimming and loudness:** the limits inside `trim()` and `level()` are not part of a clip's name. After you change them, delete `clips/`.
- **Another input format:** `load_words()` only needs `(line number, {column: text})` for each row from `read_table()`. The tests in `check_rules.py` write CSV, so change them too.
- **Rate limit:** `Clips.make()` waits about a second between requests, because Timbre takes 60 a minute per key.

The main pieces:

| Part of the file | What it does |
|---|---|
| `timbre-client` block (top) | A small client for the Timbre 3 REST API, shared by every cookbook. It retries empty audio and fixes the WAV header. If you change it, change it in the other cookbooks too. |
| [dry_run.py](dry_run.py) (separate file) | Swaps `requests.post` for a fake that returns a beep of 0.08 s per character. Logs every request to `out/dry_run_requests.json`. |
| `read_table()`, `load_words()`, `check_tags()` | Parse and validate the whole CSV before the first request. The delimiter (comma, semicolon or tab) is read from the heading. |
| `clean()` | Strips HTML and `[sound:...]` from a cell, decodes entities and normalises to Unicode NFC. |
| `trim()`, `level()`, `to_mp3()` | Cut silence, set the same loudness, and encode at `BITRATE`. |
| `Clips` | One request per different text, cached under a name made from the text and settings. |
| `fields_of()`, `write_deck()` | Build the notes and the `.apkg`. |
| `read_memory()`, `changed_at()` | Decide each note's modification time. |
| `write_preview()` | Fills the preview page. |

### Stable IDs, so a second import updates

By default genanki makes a note's GUID from all its fields, so editing a meaning would make a new note. In this script it depends only on the deck name and the row's key (its `id`, or else the word):

```python
guid = genanki.guid_for("gnani-94", deck_name, row["key"])  # never from the meaning or the sound: those change
```

- The deck ID is a hash of the deck name. `MODEL_ID` is a constant.
- The [apkg import code](https://github.com/ankitects/anki/tree/main/rslib/src/import_export/package/apkg/import) in Anki matches notes by GUID and never overwrites a card that exists, so its schedule stays.
- Anki skips a known note if its note type ID differs. An incoming note type with other fields or templates gets a new ID, so its notes are skipped too. That is why both templates are always present, and the second one shows only when the `BothWays` field is filled. **If you change `FIELDS` or the number of templates, decks people already imported stop updating.**

### Dates, so an import doesn't undo the learner's edits

By default Anki updates a note only if the incoming one is newer. genanki gives every note the time of the build, which would overwrite all of them each time. `DatedNote` writes the date from `changed_at()` instead:

```python
before = old.get(key)
if before and before["print"] == now_print:
    return before["changed"]
return max(now, before["changed"] + 1) if before else now
```

`print` is a hash of the fields, sound names included. The dates are kept in `<list>_memory.json`. If that file is lost, the next import updates every note, and the history still stays.

### Sounds

- **References.** A field holds `[sound:gnani_a1b2c3d4e5f6_9f8e7d6c.mp3]`, a bare file name. Anki has one flat media folder, and doesn't support `[sound:{{Word}}]` in a template.
- **Names.** The first part is a hash of the text, voice, language, speed, model and audio settings. The second is a hash of the MP3 itself, so two different sounds never share a name in Anki's media folder.
- **Test runs.** Under `dry_run.py` clips start with `test_`, and the deck name ends in "(test)". A real run never reuses a beep, and a test deck never matches a real card.
- **Words said twice.** A one-word request can come back with the word repeated after a gap. For a single word without spaces, hyphens or tags, `trim()` detects it, `make()` asks once more, and otherwise keeps the first.
- **In the deck.** The MP3 files go in through genanki's `package.media_files`.
- **Clean-up.** The memory file lists each deck's clips. `tidy()` deletes those the deck used last time and no deck in the folder uses now, so two lists can share a folder. A test run leaves real clips alone.

### Checking the deck

`check_rules.py` builds small decks with beeps, opens each `.apkg` and tests the awkward cases: repeated words, HTML, commas, empty cells, edits, and a second import. Anki isn't involved: `import_into()` in that file copies the import rules above.

**Windows:**

```powershell
python check_rules.py
```

**Mac:**

```bash
python3 check_rules.py
```

**You should see** `OK` on the last line.

### What a run of make_anki_deck.py saves

In `out/hindi_words`:

- `hindi_words.apkg`: about 270 KB for 22 clips. A zip with an SQLite collection, a `media` list and the MP3s.
- `preview.html`: plays the files in `clips/`, so keep them together
- `clips/`: 24 kHz mono MP3, one per different text
- `hindi_words_memory.json`: per deck name, the hash and date of each note, and the clips it uses

### Command-line options

| Option | Default | Meaning |
|---|---|---|
| `--words` | `hindi_words.csv` | The word list, as a CSV file |
| `--deck` | the file name of the list | The deck's name in Anki. `Hindi::Hospital` makes a deck inside a deck. |
| `--voice` | `Shivani` | One of the 13 voices |
| `--language` | `hi-IN` | The language of the words |
| `--speed` | `1.0` | `0.8`, `1.0` or `1.2` |
| `--both-ways` | off | Also make a card from the meaning to the word |
| `--redo` | none | One or more words whose sounds are made again |
| `--out` | `out/<name of the list>` | The folder to save everything in |

Defaults are found next to the script, so it runs from any folder.

## Before you share or rely on a deck

- **Back up first.** In Anki, choose **File > Export** and the **Anki Collection Package** type with media included. Do this before you import any deck into a collection you care about.
- **Ask a fluent speaker** to check your words, meanings and sounds. A learner can't hear a mistake, and will memorise it.
- **Say that the voice is made by a computer** if you share the deck. Shivani is a Timbre 3 voice, not a real person.
- **Check you may use the text.** A word list from a textbook or another person's deck may be protected.

> **Last tested:** 30 Dec 2026 with `timbre-v3.0`, genanki 0.13.1, Python 3.14 on Windows. The `.apkg` was opened and its cards, sounds and IDs were checked. A second import was tested only against a copy of Anki's import rules, read from its source code that day. **Not tested:** importing into Anki on a computer or a phone, Mac, and languages other than Hindi. The Hindi was not reviewed by a native speaker.

## Next steps

Other Gnani cookbooks that go well with this one:

- **[Pronunciation coach for Hindi, Tamil and Kannada](../055-pronunciation-coach)**, to say a phrase back and see which words came through
- **[Bilingual read-along storybook](../035-bilingual-readalong)**, for whole stories with each word lit up as it is read
- **[Spoken English coach](../030-spoken-english-coach)**, for spoken corrections and a pronunciation drill

## Common questions

- **How do I add text to speech to Anki?** Put your words in a CSV file, run one command, and import the `.apkg` file it makes. Each card then has Timbre 3 audio for the word and its example.
- **Doesn't Anki already have text to speech?** Yes. A card template can use the [voices built into your device](https://docs.ankiweb.net/templates/fields.html), and which voices you get depends on the device. This program puts Timbre 3 audio files inside the deck, so it sounds the same everywhere.
- **Can it add audio to a deck I already have?** Not in place. This program never opens your Anki collection. You can copy your words into a CSV file and make a new deck, but the new cards start with no history.
- **Will I lose my progress if I import again?** You shouldn't, if the deck name and the words stay the same. See [Change the list and keep your progress](#change-the-list-and-keep-your-progress).
- **Do the Anki cards play without the internet?** Yes. The MP3 files are inside the deck. Only making the deck needs the internet.
- **Does it work for Tamil, Marathi or other languages?** You can set `--language ta-IN` or `mr-IN` and write the words in that script, but only Hindi was tested with this cookbook.

<details>
<summary><strong>Full script</strong> (the whole of make_anki_deck.py, for reading on the web)</summary>

```python make_anki_deck.py
"""Turn a word list into an Anki deck that speaks, with Gnani's Timbre 3 text to speech.

Make the sample deck (12 Hindi words with English meanings and example sentences):
    python3 make_anki_deck.py
Make your own from a spreadsheet saved as CSV:
    python3 make_anki_deck.py --words my_words.csv
The .apkg file it saves is what you import into Anki. Run it again after you edit the list and
import the new file: Anki updates the same cards, because every card keeps its hidden ID.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import html
import io
import json
import os
import re
import time
import unicodedata
import wave
from array import array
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

VOICE = "Shivani"  # used when --voice is not given
RATE = 24000  # clear speech; a higher rate only makes the deck bigger to sync
AUDIO = AudioConfig(sample_rate=RATE)
BITRATE = 64  # kbit/s MP3: the Anki manual calls MP3 the most widely supported sound format
EDGE = 0.1  # seconds of quiet kept around the speech, because some phones clip the first moment of a sound
REPEAT_GAP = 0.5  # a single word never has this much silence inside it
LEVEL = 3500  # every clip gets the same loudness, so no card is much louder than the next
MAX_CELL = 300  # characters in one spoken cell

COLUMNS = ("word", "meaning", "roman", "example", "example_meaning", "say", "id")
LANGUAGE_RE = re.compile(r"^[a-z]{2}-[A-Z]{2}$")
SOUND_RE = re.compile(r"\[sound:[^\]]*\]")
BREAK_RE = re.compile(r"</?(?:br|div|p|li|tr|td)(?:\s[^<>]*)?/?>", re.I)
HTML_RE = re.compile(r"</?(?:a|b|i|u|s|em|strong|span|font|small|big|sub|sup|ul|ol|table|tbody|img|ruby|rt|rb|mark|code)"
                     r"(?:\s[^<>]*)?/?>", re.I)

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
    stray = re.search(r"[<>]", TAG_RE.sub("", text))
    if stray:
        raise ValueError(f"There is a {stray[0]} that is not part of a complete tag in {text[:60]!r}. "
                         "Write tags like <slow>, and write 'less than' or 'more than' in words.")


def shown(text: str) -> str:
    """What the card shows: the text without its audio tags."""
    return " ".join(TAG_RE.sub(" ", text).split())


# ---------------------------------------------------------------------------
# The word list: read it and check every row before the first request
# ---------------------------------------------------------------------------

NOT_UTF8 = ("{} is not saved as UTF-8 text, so Hindi and other scripts can't be read. In Excel, choose File > Save As "
            "and the type 'CSV UTF-8 (Comma delimited)'.")
# What Indian scripts turn into when a program reads UTF-8 as an old Windows or Mac alphabet: पानी becomes à¤ªà¤¾à¤¨à¥€
GARBLED_RE = re.compile("à[¤-·]|‡[§•¶ß®©™´¨≠ÆØ∞±≤≥¥µ∂∑]")


def clean(cell: str) -> str:
    """Plain text from a cell. Cells copied from a web page or an old deck can hold HTML and [sound:...] marks."""
    text = HTML_RE.sub("", BREAK_RE.sub(" ", SOUND_RE.sub(" ", cell)))
    # NFC: the same Hindi letter can be stored in two ways; one form keeps card IDs and saved clips stable
    return " ".join(unicodedata.normalize("NFC", html.unescape(text)).split())


def read_table(path: Path) -> list[tuple[int, dict[str, str]]]:
    """The rows of a CSV file as (line number, {column: raw cell})."""
    if path.suffix.lower() in {".xlsx", ".xls", ".ods", ".numbers"}:
        raise ValueError(f"{path.name} is a spreadsheet file. Save it as CSV first: in Excel, File > Save As > "
                         "'CSV UTF-8 (Comma delimited)'.")
    if path.is_dir():
        raise ValueError(f"{path} is a folder. After --words, give the name of your .csv file.")
    try:
        text = path.read_text(encoding="utf-8-sig")
    except UnicodeDecodeError:
        raise ValueError(NOT_UTF8.format(path.name)) from None
    garbled = next((line for line in text.splitlines() if GARBLED_RE.search(line)), None)
    if garbled:
        raise ValueError(f"The letters in {path.name} are scrambled: {garbled[:30]!r}. A program opened it the wrong way and saved it "
                         "like that. Start again from the original file. In Excel, open it with Data > From Text/CSV.")
    first = next((line for line in text.splitlines() if line.strip()), "")
    delimiter = max(",;\t", key=first.count)  # Excel writes ; in some countries
    reader = csv.reader(io.StringIO(text), delimiter=delimiter, skipinitialspace=True, strict=True)
    heading: list[str] = []
    rows = []
    try:
        for cells in reader:
            if not any(c.strip() for c in cells):
                continue  # blank lines, and the empty rows spreadsheets leave at the end
            if not heading:
                heading = [c.strip().lower() for c in cells]
                while heading and not heading[-1]:
                    heading.pop()
                check_heading(path, heading)
                continue
            if any(c.strip() for c in cells[len(heading):]):
                raise ValueError(f"{path.name}, line {reader.line_num}: this row has more cells than the heading. "
                                 'If a cell has a comma in it, put double quotes around the cell: "a, b".')
            rows.append((reader.line_num, dict(zip(heading, cells))))
    except csv.Error as err:
        raise ValueError(f"{path.name}, line {reader.line_num}: a double quote is missing or in the wrong place ({err}). "
                         'Inside a quoted cell, write a double quote twice: "".') from None
    if not rows:
        raise ValueError(f"{path.name} has no words. Put the column names on the first line and one word on each line after it.")
    return rows


def check_heading(path: Path, heading: list[str]) -> None:
    unknown = [c or "(empty)" for c in heading if c not in COLUMNS]
    missing = [c for c in ("word", "meaning") if c not in heading]
    if unknown or missing or len(set(heading)) != len(heading):
        raise ValueError(f"{path.name}: the first line must be column names. Needed: word, meaning. Optional: "
                         f"{', '.join(COLUMNS[2:])}. Found: {', '.join(c or '(empty)' for c in heading)}.")


def load_words(path: Path) -> list[dict[str, str]]:
    """One dict per card, checked. "key" is what the card's hidden ID is made from: the id cell, or else the word."""
    words: list[dict[str, str]] = []
    seen: dict[str, dict] = {}
    cleaned = 0
    for line, raw in read_table(path):
        row = {c: clean(raw.get(c, "")) for c in COLUMNS}
        cleaned += any(row[c] != " ".join(unicodedata.normalize("NFC", raw.get(c, "")).split()) for c in COLUMNS)
        where = f"{path.name}, line {line}"
        for needed in ("word", "meaning"):
            if not row[needed]:
                raise ValueError(f"{where}: the {needed} is empty. Fill it in, or delete the line.")
        if set(row["word"]) <= set("? "):
            raise ValueError(NOT_UTF8.format(path.name))
        row["voice_word"], row["voice_example"] = row["say"] or row["word"], row["example"]
        for text in (row["voice_word"], row["voice_example"]):
            check_tags(text)
            if text and not any(c.isalnum() for c in shown(text)):
                raise ValueError(f"{where}: there is nothing to say in {text!r}. Write a word in that cell.")
            if len(text) > MAX_CELL:
                raise ValueError(f"{where}: a cell to be spoken has {len(text)} characters. The most is {MAX_CELL}. "
                                 "Use a shorter example.")
        check_tags(row["word"])
        row["key"], row["line"] = shown(row["id"] or row["word"]), line
        twin = seen.get(row["key"])
        if twin:
            if all(twin[c] == row[c] for c in COLUMNS):
                print(f"Note: line {line} is the same as line {twin['line']}, so it is used once.")
                continue
            raise ValueError(f"{where}: {row['key']!r} is already on line {twin['line']}. If this is another meaning of the "
                             f"word, write something different in this line's id cell, such as {row['roman'] or 'word'}-2.")
        seen[row["key"]] = row
        words.append(row)
    if cleaned:
        print(f"Note: removed web formatting or old sound marks from {cleaned} row(s).")
    return words


# ---------------------------------------------------------------------------
# Audio: one MP3 per different text, trimmed and at the same loudness
# ---------------------------------------------------------------------------

def read_wav(data: bytes) -> array:
    with wave.open(io.BytesIO(data), "rb") as w:
        if w.getsampwidth() != 2 or w.getnchannels() != 1 or w.getframerate() != RATE:
            raise ValueError(f"Timbre sent audio in an unexpected format. Expected 16-bit mono at {RATE} Hz. Run it again.")
        samples = array("h")
        samples.frombytes(w.readframes(w.getnframes()))
    return samples


def energies(samples: array) -> list[float]:
    win = RATE // 100  # 10 ms windows
    return [sum(s * s for s in samples[i:i + win]) / win for i in range(0, len(samples) - win + 1, win)]


def one_word(text: str) -> bool:
    """True for a single plain word. "कि.मी." or "रु. 25" has a real pause inside, so it must not count as one word."""
    return all(unicodedata.category(c)[0] in "LM" for c in text.rstrip(" ।.,!?"))  # letters and vowel signs only


def trim(samples: array, single: bool) -> tuple[array, bool]:
    """Cut the quiet start and end. Returns (samples, True if a single word was said twice).

    A request with one short word can come back with the word said twice, with a gap between.
    For a single word, sound after REPEAT_GAP of silence is dropped. Other texts keep their pauses.
    """
    energy = energies(samples)
    if not energy or max(energy) == 0:
        return samples, False
    loud = [k for k, e in enumerate(energy) if e > max(energy) * 0.004]  # about 24 dB below the loudest moment
    end = loud[0]
    for k in loud[1:]:
        if single and k - end > REPEAT_GAP * 100:
            break
        end = k
    twice = single and max(energy[end + 1:], default=0) > max(energy) * 0.25  # speech, not a faint breath
    win, keep = RATE // 100, int(EDGE * RATE)
    return samples[max(0, loud[0] * win - keep):(end + 1) * win + keep], twice


def level(samples: array) -> array:
    """Scale to LEVEL, measured on the voiced part only, without clipping."""
    energy = energies(samples)
    if not energy or max(energy) == 0:
        return samples
    voiced = [e for e in energy if e > max(energy) * 0.1]
    gain = min(LEVEL / (sum(voiced) / len(voiced)) ** 0.5, 30000 / max(abs(s) for s in samples))
    return array("h", (int(s * gain) for s in samples))


def to_mp3(samples: array) -> bytes:
    import lameenc

    encoder = lameenc.Encoder()
    encoder.set_bit_rate(BITRATE)
    encoder.set_in_sample_rate(RATE)
    encoder.set_channels(1)
    encoder.set_quality(2)
    encoder.silence()
    return bytes(encoder.encode(samples.tobytes()) + encoder.flush())


class Clips:
    """The saved MP3s. A name holds the settings and the sound: gnani_SETTINGS_SOUND.mp3.

    The first part finds the clip again on the next run. The second changes when the sound does, so Anki never
    has two different sounds with one name. Beeps from dry_run.py start with test_, so a real run can't use them.
    """

    def __init__(self, folder: Path, voice: str, language: str, speed: float):
        self.folder, self.voice, self.language, self.speed = folder, voice, language, speed
        self.prefix = "test" if os.getenv("TIMBRE_DRY_RUN") else "gnani"
        self.client: TimbreClient | None = None
        self.made = self.characters = 0
        self.last = 0.0

    def stem(self, text: str) -> str:
        settings = [text, self.voice, self.language, self.speed, MODEL, AUDIO, BITRATE, EDGE, REPEAT_GAP, LEVEL]
        return f"{self.prefix}_{hashlib.sha256(json.dumps(settings).encode()).hexdigest()[:12]}"

    def saved(self, text: str) -> Path | None:
        return next((p for p in sorted(self.folder.glob(f"{self.stem(text)}_*.mp3")) if p.stat().st_size), None)

    def make(self, text: str) -> Path:
        """Ask Timbre for one clip and save it. An older clip of the same text goes only after the new one is safe."""
        self.client = self.client or TimbreClient()
        old = self.saved(text)
        for attempt in (1, 2):  # a word said twice is made once more before falling back to a cut
            wait = self.last + 1.05 - time.monotonic()  # Timbre takes 60 requests a minute per key
            if wait > 0 and not os.getenv("TIMBRE_DRY_RUN"):
                time.sleep(wait)
            self.last = time.monotonic()
            audio = self.client.synthesize(text, voice=self.voice, language=self.language, model=MODEL,
                                           speed=self.speed, audio_config=AUDIO)
            self.characters += len(text)
            samples, twice = trim(read_wav(audio), one_word(text))
            if not twice:
                break
        mp3 = to_mp3(level(samples))
        path = self.folder / f"{self.stem(text)}_{hashlib.sha256(mp3).hexdigest()[:8]}.mp3"
        self.folder.mkdir(parents=True, exist_ok=True)
        part = path.with_suffix(".part")
        part.write_bytes(mp3)
        part.replace(path)  # a stopped run never leaves half a clip under a real name
        if old and old != path:
            old.unlink()
        self.made += 1
        print(f"  {self.made:>3}  {len(samples) / RATE:>4.1f}s  {text}{'  (said twice; kept the first)' if twice else ''}")
        return path

    def tidy(self, before: list[str], used: set[str]) -> None:
        """Delete clips this deck used last time and nothing uses now. Clips of another list in the same folder stay."""
        for name in set(before) - used:
            (self.folder / name).unlink(missing_ok=True)


def read_memory(path: Path) -> dict:
    """What earlier runs remembered, per deck name: when each card changed, and which clips the deck uses."""
    if not path.exists():
        return {}
    try:
        found = json.loads(path.read_text(encoding="utf-8"))
        if isinstance(found, dict):
            return found
    except ValueError:
        pass
    raise ValueError(f"{path.name} in {path.parent} is damaged. Delete it and run again. The next import into Anki then "
                     "updates every card, and your review history stays.")


# ---------------------------------------------------------------------------
# The Anki deck
# ---------------------------------------------------------------------------

MODEL_ID = 1735528694  # the note type's ID. Never change it, or Anki treats every card as a different kind
FIELDS = ("Word", "WordAudio", "Meaning", "Roman", "Example", "ExampleAudio", "ExampleMeaning", "BothWays")
DETAILS = """{{#Roman}}<div class="soft">{{Roman}}</div>{{/Roman}}
{{#Example}}<div class="example">{{Example}} {{ExampleAudio}}</div>
<div class="soft">{{ExampleMeaning}}</div>{{/Example}}"""
TEMPLATES = [
    {"name": "Word to meaning",
     "qfmt": '<div class="word">{{Word}}</div>{{WordAudio}}',
     "afmt": '{{FrontSide}}<hr id="answer"><div class="meaning">{{Meaning}}</div>\n' + DETAILS},
    # This card exists only when BothWays is filled. Both templates are always there, so turning --both-ways on
    # later adds cards instead of changing the note type, which would stop Anki from updating the old ones.
    {"name": "Meaning to word",
     "qfmt": '{{#BothWays}}<div class="meaning">{{Meaning}}</div>{{/BothWays}}',
     "afmt": '{{FrontSide}}<hr id="answer"><div class="word">{{Word}}</div>{{WordAudio}}\n' + DETAILS},
]
CSS = """.card { font-family: sans-serif; font-size: 22px; text-align: center; }
.word { font-size: 44px; margin: 12px 0; }
.meaning { font-size: 28px; margin: 12px 0; }
.example { font-size: 26px; margin-top: 22px; }
.soft { opacity: .65; }"""


def fingerprint(*parts) -> str:
    return hashlib.sha256(json.dumps(parts, ensure_ascii=False).encode()).hexdigest()[:16]


def changed_at(old: dict, key: str, now_print: str, now: int) -> int:
    """When this item last changed. Anki updates a card only if the file's date is newer than its own.

    An unchanged item keeps its old date, so importing again doesn't undo an edit the learner made in Anki.
    """
    before = old.get(key)
    if before and before["print"] == now_print:
        return before["changed"]
    return max(now, before["changed"] + 1) if before else now


def fields_of(row: dict, clips: dict[str, Path], both_ways: bool) -> list[str]:
    """The note's fields. Anki fields are HTML, so < and & in the word list are escaped to show as typed."""
    text = {c: html.escape(shown(row[c]) if c in ("word", "example") else row[c], quote=False) for c in COLUMNS}
    sound = {t: f"[sound:{p.name}]" for t, p in clips.items()}
    return [text["word"], sound[row["voice_word"]], text["meaning"], text["roman"], text["example"],
            sound.get(row["voice_example"], ""), text["example_meaning"], "yes" if both_ways else ""]


def write_deck(path: Path, deck_name: str, words: list[dict], clips: dict[str, Path], both_ways: bool,
               old: dict, now: int) -> tuple[dict, int, int]:
    """Write the .apkg. Returns (what to remember for next time, new cards, changed cards)."""
    import genanki

    class DatedModel(genanki.Model):
        def to_json(self, timestamp, deck_id):
            return super().to_json(look["changed"], deck_id)

    class DatedNote(genanki.Note):  # genanki stamps every note with the time of the build; this keeps each note's own date
        def write_to_db(self, cursor, timestamp, deck_id, id_gen):
            super().write_to_db(cursor, self.changed, deck_id, id_gen)

    look = {"print": fingerprint(FIELDS, TEMPLATES, CSS)}
    look["changed"] = changed_at(old, "look", look["print"], now)
    memory: dict = {"look": look, "notes": {}, "clips": sorted({p.name for p in clips.values()})}
    model = DatedModel(MODEL_ID, "Gnani word with audio", fields=[{"name": f} for f in FIELDS],
                       templates=[dict(t) for t in TEMPLATES], css=CSS)
    # The deck's ID comes from its name, so the same list always goes to the same deck.
    deck = genanki.Deck((1 << 30) + int(hashlib.sha256(deck_name.encode()).hexdigest()[:8], 16) % (1 << 30), deck_name)
    before = old.get("notes", {})
    for position, row in enumerate(words, start=1):
        guid = genanki.guid_for("gnani-94", deck_name, row["key"])  # never from the meaning or the sound: those change
        fields = fields_of(row, clips, both_ways)
        note = DatedNote(model=model, fields=fields, guid=guid, due=position)
        note.changed = changed_at(before, guid, fingerprint(fields), now)
        memory["notes"][guid] = {"word": row["word"], "print": fingerprint(fields), "changed": note.changed}
        deck.add_note(note)
    package = genanki.Package(deck)
    package.media_files = [str(p) for p in sorted(set(clips.values()))]
    path.parent.mkdir(parents=True, exist_ok=True)
    part = path.with_suffix(".part")
    package.write_to_file(str(part))
    part.replace(path)
    new = sum(g not in before for g in memory["notes"])
    changed = sum(g in before and before[g]["print"] != n["print"] for g, n in memory["notes"].items())
    return memory, new, changed


def write_preview(path: Path, title: str, words: list[dict], clips: dict[str, Path]) -> None:
    def player(text: str) -> str:
        return f'<audio controls preload="none" src="clips/{clips[text].name}"></audio>' if text else ""

    rows = []
    for row in words:
        t = {c: html.escape(shown(row[c]) if c in ("word", "example") else row[c]) for c in COLUMNS}
        rows.append(f'<tr class="row"><td class="word">{t["word"]}{player(row["voice_word"])}</td>'
                    f'<td class="meaning">{t["meaning"]}<div class="soft">{t["roman"]}</div></td>'
                    f'<td class="example">{t["example"]}<div class="soft">{t["example_meaning"]}</div>'
                    f'{player(row["voice_example"])}</td></tr>')
    page = (HERE / "preview_template.html").read_text(encoding="utf-8")
    page = page.replace("__TITLE__", html.escape(title)).replace("__ROWS__", "\n".join(rows))
    path.write_text(page, encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--words", type=Path, default=HERE / "hindi_words.csv", help="your word list, as a CSV file")
    parser.add_argument("--deck", help="the deck's name in Anki (default: the file name of the word list)")
    parser.add_argument("--voice", default=VOICE, help="one of the 13 voices")
    parser.add_argument("--language", default="hi-IN", help="the language of the words, like hi-IN or ta-IN")
    parser.add_argument("--speed", type=float, default=1.0, choices=SPEEDS, help="0.8 is slower, 1.2 is faster")
    parser.add_argument("--both-ways", action="store_true", help="also make a card from the meaning back to the word")
    parser.add_argument("--redo", nargs="+", default=[], metavar="WORD", help="make the sound of these words again")
    parser.add_argument("--out", type=Path, help="where to save (default: out/ and the name of the word list)")
    args = parser.parse_args()

    if args.voice not in VOICES:
        raise ValueError(f"'{args.voice}' is not a voice this cookbook uses. Choose one of: {', '.join(VOICES)}.")
    if not LANGUAGE_RE.match(args.language):
        raise ValueError(f"'{args.language}' is not a language code. Write it like hi-IN or ta-IN.")
    words = load_words(args.words)
    name = args.words.stem
    deck_name = " ".join(unicodedata.normalize("NFC", args.deck if args.deck is not None else name.replace("_", " ").capitalize()).split())
    if not deck_name:
        raise ValueError("The deck name is empty. Write one after --deck, like --deck \"Hindi words\".")
    redo = [clean(w) for w in args.redo]
    unknown = [w for w in redo if not any(w in (row["key"], shown(row["word"])) for row in words)]
    if unknown:
        raise ValueError(f"--redo: {', '.join(unknown)} is not in {args.words.name}. Copy the word from the list.")
    if os.getenv("TIMBRE_DRY_RUN"):  # a deck of beeps gets its own name and IDs, so it can't replace real cards in Anki
        name, deck_name = f"{name}_test", f"{deck_name} (test)"
    out = args.out or HERE / "out" / args.words.stem
    if out.is_file():
        raise ValueError(f"--out must be a folder, but {out} is a file. Choose another name.")
    memory_path = out / f"{name}_memory.json"
    everything = read_memory(memory_path)  # before the first request, so a damaged file doesn't waste one
    old = everything.get(deck_name, {})

    clips = Clips(out / "clips", args.voice, args.language, args.speed)
    again = {t for row in words if row["key"] in redo or shown(row["word"]) in redo
             for t in (row["voice_word"], row["voice_example"]) if t}
    texts = list(dict.fromkeys(t for row in words for t in (row["voice_word"], row["voice_example"]) if t))
    todo = [t for t in texts if t in again or not clips.saved(t)]
    if todo:
        print(f"{len(words)} words. Making {len(todo)} clip(s), {sum(map(len, todo))} characters.")
    files = {t: clips.make(t) if t in todo else clips.saved(t) for t in texts}

    apkg = out / f"{name}.apkg"
    memory, new, changed = write_deck(apkg, deck_name, words, files, args.both_ways, old, int(time.time()))
    memory_path.write_text(json.dumps({**everything, deck_name: memory}, ensure_ascii=False, indent=2), encoding="utf-8")
    preview = out / ("preview_test.html" if clips.prefix == "test" else "preview.html")
    write_preview(preview, deck_name, words, files)
    in_use = {clip for path in out.glob("*_memory.json") for kept in read_memory(path).values() for clip in kept.get("clips", [])}
    clips.tidy(old.get("clips", []), in_use)

    gone = [n["word"] for g, n in old.get("notes", {}).items() if g not in memory["notes"]]
    if gone:
        print(f"Note: no longer in the list: {', '.join(gone)}. Importing never deletes cards, so delete them in Anki yourself.")
    here = Path(os.path.relpath(out)) if out.resolve().is_relative_to(Path.cwd()) else out  # a short path when it can be
    print(f"Saved {apkg.name} and {preview.name} to {here}. Deck: {deck_name}. Words: {len(words)} "
          f"({new} new, {changed} changed, {len(words) - new - changed} the same). Characters: {clips.characters}")


if __name__ == "__main__":
    run(main)
```

</details>
