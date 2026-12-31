# Audio wedding invitation in Hindi and English

> **Reading this in VS Code, Notepad or TextEdit?** You're looking at the raw text, full of symbols like `#`, `**`, `|` and `` ``` ``. In **VS Code**, press **Ctrl + Shift + V** (Mac: **Cmd + Shift + V**) to see the formatted page, with real headings, bold text, tables and clickable links. On GitHub the page is formatted automatically.

Make an audio wedding invitation in Hindi and English from one small file, ready to send on WhatsApp. Timbre 3, Gnani's text-to-speech service, reads it in a warm voice and can greet each guest by name.

> **Hear the result first:** open [sample.mp3](sample.mp3). It is 57 seconds: the full Hindi invitation for the Malhotra family, then the start of the English one for Dr Leela Thomas. All names are made up, and the voice is Vasudha, a Timbre 3 voice.

| | |
|---|---|
| **Time needed** | About 20 minutes the first time |
| **Difficulty** | Beginner, no coding needed |
| **Language of the sample** | Hindi, in Hindi script (देवनागरी), and English. See [Which languages does this work with?](#which-languages-does-this-work-with) |
| **What else you need** | WhatsApp, to send the files yourself |

## Contents

1. [What this does, in plain words](#what-this-does-in-plain-words)
2. [Which languages does this work with?](#which-languages-does-this-work-with)
3. [What's in this folder](#whats-in-this-folder)
4. [Before you start (one time only)](#before-you-start-one-time-only)
5. [How to copy the commands in this guide](#how-to-copy-the-commands-in-this-guide)
6. [Run it, step by step](#run-it-step-by-step)
7. [Make it your own](#make-it-your-own)
8. [Send it on WhatsApp](#send-it-on-whatsapp)
9. [If something goes wrong](#if-something-goes-wrong)
10. [How it works, in one picture](#how-it-works-in-one-picture)
11. [For developers: how the code works](#for-developers-how-the-code-works)
12. [Privacy, wording and music](#privacy-wording-and-music)
13. [Next steps](#next-steps)
14. [Common questions](#common-questions)

## What this does, in plain words

The sample is for two made-up families, the Deshpandes and the Nairs. Meera and Arjun are getting married in Pune.

**You give it one file, and a second one if you want to greet guests by name:**

| File | What's in it | Example from the sample |
|---|---|---|
| [wedding.json](wedding.json) | Your own sentences, and each function with its date, time and place | `"date": "2027-11-21"`, `"time": "11:48"` |
| [sample_guests.csv](sample_guests.csv) (optional) | One guest or family on each line | `Malhotra family,Hindi,मल्होत्रा परिवार` |

**Dates, times and numbers are turned into words by fixed rules.** `2027-11-21` at `11:48` is always said as "Sunday, the twenty-first of November, twenty twenty-seven, at eleven forty-eight in the morning". In Hindi it is "रविवार, इक्कीस नवंबर दो हज़ार सत्ताईस, सुबह ग्यारह बजकर अड़तालीस मिनट पर". The day of the week is worked out from the date.

**You get:**

| You get | What it is |
|---|---|
| `invitation_hindi.mp3`, `invitation_english.mp3` | One invitation in each language, for everyone |
| `guests/` | One file for each guest, which starts with their name |
| `listen.html` | A page with every line and a play button, to check each name before you send |

Only the greeting is made separately for each guest. The rest is shared, so one more guest adds one short clip (a **clip** is a short sound file).

## Which languages does this work with?

| Language | Write it in | What to expect |
|---|---|---|
| Hindi and English | Hindi script for Hindi, English letters for English | **Recommended.** This is what the sample uses and what was tested. |
| Only one of them | The same | Delete the other language's part from the top of the file. The other parts can stay. |
| Any other language | - | **Not supported.** The date and time rules exist only for Hindi and English. |

The program doesn't translate. You write both versions, so you choose the exact words. **Why Hindi script and not English letters?** `Sharma ji ka parivar` typed in English letters can be read in more than one way. The program stops if a Hindi line has English letters in it.

> **Tip: typing in Hindi script without a Hindi keyboard.** Use [Google Input Tools](https://www.google.com/inputtools/try/) or the Hindi keyboard built into Windows, Mac or your phone. You type `parivaar` in English letters and it turns into `परिवार` as you go.

## What's in this folder

| File | What it is | Do you need to change it? |
|---|---|---|
| [make_invitation.py](make_invitation.py) | **The program itself.** You run this. | No |
| [dry_run.py](dry_run.py) | **The tester.** Runs the program against a pretend Gnani service ([Step 4](#step-4-do-a-test-run)). | No |
| [wedding.json](wedding.json) | **The wedding:** the sentences, functions, dates and places. | **Yes**, in your own copy ([how](#write-your-own-invitation)) |
| [sample_guests.csv](sample_guests.csv) | **The guest list:** four made-up guests. | **Yes**, in your own copy ([how](#greet-each-guest-by-name)) |
| [listen_template.html](listen_template.html) | The empty listening page that the program fills in. | No |
| [.env.example](.env.example) | **A template for your private API key.** You copy it to a file called `.env`. | **Yes, once** ([Step 3](#step-3-add-your-api-key)) |
| [requirements.txt](requirements.txt) | The list of Python add-ons this program needs. | No |
| [sample.mp3](sample.mp3) | What the result sounds like. | No |
| `out/` | Appears after your first run. Your invitations are saved here. | No |
| `.venv/` | Appears after [Step 1](#step-1-make-a-private-python-space). Python's private copy of the add-ons. | No |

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

- **Windows:** open this folder (`084-audio-wedding-invitation`) in File Explorer. Click the address bar at the top, type `powershell` and press **Enter**. A blue or black window opens, already inside this folder.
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

This runs the whole program against a pretend version of Gnani's service. **Nothing is sent to Gnani.**

**Windows:**

```powershell
python dry_run.py make_invitation.py --guests sample_guests.csv --out out/test_wedding
```

**Mac:**

```bash
python3 dry_run.py make_invitation.py --guests sample_guests.csv --out out/test_wedding
```

**You should see** the dates, a count, one line per clip, and the files. In this box, `...` stands for lines left out:

```text
  Function 1: Saturday 20 November 2027, 18:30
  Function 2: Sunday 21 November 2027, 11:48
6 file(s) to send. New clips to make: 14, 1151 characters. Already saved: 0.
    1   1.0s  सादर नमस्कार।
   ...
   14   3.8s  Dear Gurpreet Singh and family, warm greetings.
   301 KB  test_invitation_hindi.mp3
   ...
Saved to out\test_wedding. Open test_listen.html and listen before you send anything.
[dry run] 14 request(s), 1151 characters
```

(On a Mac the folder is shown as `out/test_wedding`.) The files beep instead of speaking, and their names start with `test_`. That's expected. If the Hindi shows as boxes, only the terminal's font is missing it.

### Step 5: Run it for real

**Where to type this:** in the same terminal window as Steps 1 to 4. Check the line still starts with `(.venv)`. If you closed the window, open a new terminal in this folder ([how](#3-a-terminal-open-in-this-folder)) and run [Step 1b](#step-1-make-a-private-python-space) first. This step uses the real key you saved in [Step 3](#step-3-add-your-api-key), and credits from your Gnani account.

**Windows:**

```powershell
python make_invitation.py
```

**Mac:**

```bash
python3 make_invitation.py
```

The program shows how many clips it will make, then asks. **Type `y` and press Enter.** Anything else stops it, and nothing is sent. It takes about half a minute. The voice varies a little each time, so your lengths may differ. **You should see:**

```text
  Function 1: Saturday 20 November 2027, 18:30
  Function 2: Sunday 21 November 2027, 11:48
2 file(s) to send. New clips to make: 10, 996 characters. Already saved: 0.
Make them now? This uses your Gnani credits. Type y and press Enter: y
    1   1.3s  सादर नमस्कार।
    2   8.3s  देशपांडे परिवार और नायर परिवार बड़े हर्ष के साथ आपको मीरा और...
   ...
   10   5.0s  Your presence will make our celebration complete. We look fo...
   338 KB  invitation_hindi.mp3
   333 KB  invitation_english.mp3
Saved to out\wedding. Open listen.html and listen before you send anything.
```

**To greet each guest by name,** add the guest list. The 10 clips above are already saved, so this makes only 4 more:

**Windows:**

```powershell
python make_invitation.py --guests sample_guests.csv
```

**Mac:**

```bash
python3 make_invitation.py --guests sample_guests.csv
```

### Step 6: Listen before you send

Open the `out` folder inside this folder, then `wedding`. Double-click `listen.html`. It opens in your browser and shows every line with a play button.

**Listen to every name, date, time and place.** If one sounds wrong, [fix how it is said](#fix-how-a-name-is-said) and run the same command again. Then play one finished file from start to end.

| File | What it is |
|---|---|
| `listen.html` | The listening page |
| `invitation_hindi.mp3`, `invitation_english.mp3` | The invitations for everyone |
| `guests/` | One file for each guest, such as `Malhotra family (hindi).mp3` |
| `clips/` | The separate lines. Keep this folder, so lines that haven't changed are not made again. |

## Make it your own

### Write your own invitation

Make a copy to edit. Files whose names start with `my_` stay out of this project's git history, so keep that start.

**Windows:**

```powershell
copy wedding.json my_wedding.json
```

**Mac:**

```bash
cp wedding.json my_wedding.json
```

Open `my_wedding.json` in Notepad, TextEdit or VS Code, and change the words between the quotes. **In TextEdit (Mac), first choose Format > Make Plain Text.**

| Field | What it means |
|---|---|
| `voice` | Who reads it ([the 13 voices](#the-13-voices)) |
| `opening` | The first words of the invitation for everyone |
| `guest_opening` | The first words for a named guest. Keep `{guest}` where the name goes. |
| `invitation` | Who invites, and whose wedding it is |
| `closing` | The last words |
| `date` | Year-month-day, such as `2027-11-21` |
| `time` | The 24-hour clock, such as `19:30` for 7:30 in the evening. Optional. |
| `name`, `venue` | The function and the place, in each language |
| `note` | One more sentence about that function. Optional. |
| `say` | Corrections to how a word is said ([how](#fix-how-a-name-is-said)) |

- **To add a function,** copy one whole block from `{` to `}`, and put a comma between the two blocks. To remove one, delete its block and the comma beside it.
- **No clock time?** Leave out the `time` line and use `note`. It goes inside the `{ }` of each language, after `venue`: `"english": {"name": "Nikah", "venue": "Noor Hall, Pune", "note": "The nikah is after the Isha prayer"}`.
- **A muhurat just after midnight** belongs to the new date. For 12:40 on Saturday night, write Sunday's date and `00:40`. The voice adds "late on Saturday night", so nobody comes on the wrong day.
- **Numbers in an address** are said as numbers: `12` is "twelve" and `12/4` is "twelve by four". A PIN code is read digit by digit.
- **Never type a date like `25/11` in a sentence.** It is read as a house number. Write "the twenty-fifth of November". A longer one, such as `25/11/2027` or the house number `8-2-293`, stops the program, so write that in words too.

**Check your file first.** This sends nothing to Gnani. It finds mistakes in the file, and `test_listen.html` in `out/my_wedding` shows the exact words that will be spoken:

**Windows:**

```powershell
python dry_run.py make_invitation.py --wedding my_wedding.json
```

**Mac:**

```bash
python3 dry_run.py make_invitation.py --wedding my_wedding.json
```

Then make it for real:

**Windows:**

```powershell
python make_invitation.py --wedding my_wedding.json
```

**Mac:**

```bash
python3 make_invitation.py --wedding my_wedding.json
```

The files are saved in `out/my_wedding`. **Check the dates in the first lines before you type `y`.** If you change one line later, only that line is made again.

### Greet each guest by name

Make the list in Excel or Google Sheets, with these three columns. Save it in this folder as `my_guests.csv`. In **Excel**, choose **File > Save As > CSV UTF-8 (Comma delimited)**. In **Google Sheets**, choose **File > Download > Comma-separated values**, then move the file from your Downloads folder into this one and rename it `my_guests.csv`. You can also type it in Notepad:

```text
name,language,say
Malhotra family,Hindi,मल्होत्रा परिवार
Dr Leela Thomas,English,Doctor Leela Thomas
Gurpreet Singh and family,English,
```

- `name` becomes the file name, which your guest can see.
- `language` is `Hindi` or `English`.
- `say` is what the voice says. **For a Hindi guest, write it in Hindi script.** For an English guest, leave it empty if the name is said as it is written. Write short forms in full, such as "Doctor" for "Dr".

Check the list first, without sending anything:

**Windows:**

```powershell
python dry_run.py make_invitation.py --wedding my_wedding.json --guests my_guests.csv
```

**Mac:**

```bash
python3 dry_run.py make_invitation.py --wedding my_wedding.json --guests my_guests.csv
```

Then make the files:

**Windows:**

```powershell
python make_invitation.py --wedding my_wedding.json --guests my_guests.csv
```

**Mac:**

```bash
python3 make_invitation.py --wedding my_wedding.json --guests my_guests.csv
```

**One run makes at most 60 new clips.** With a longer list the program stops, sends nothing, and tells you the number to add. **Start with two or three guests, listen, and then add the rest.**

### Fix how a name is said

- **A guest's name:** change the `say` cell on that line. Try spelling it the way it sounds.
- **Any other word:** add a pair to `say` at the end of the wedding file. The left side is the word as you wrote it, and the right side is how to say it. The sample has `"Mehendi": "Mehndi"`. Put a comma between two pairs.
- **The words are right but sound odd:** make that line again. Copy one or two words from the listening page:

**Windows:**

```powershell
python make_invitation.py --redo Pune
```

**Mac:**

```bash
python3 make_invitation.py --redo Pune
```

This makes every clip with that word again. Add the same `--wedding` and `--guests` you used before.

### Change the voice

Change `voice` in your wedding file. Every line is then made again.

#### The 13 voices

Write the name exactly as shown, with a capital first letter.

| Voice | | Voice | |
|---|---|---|---|
| Avinash | male | Chetana | female |
| Shivani | female | Vasudha | female |
| Lakshmi | female | Harshad | male |
| Kalpana | female | Riyaa | female |
| Shubham | male | Tarika | female |
| Prakash | male | Devansh | male |
| Yashraj | male | | |

You can listen to the voices in the Gnani docs at [docs.gnani.ai](https://docs.gnani.ai).

### Add feelings with audio tags

**Audio tags** are words in angle brackets that change how a line is spoken, such as `<slow>`. The sample doesn't use any. Put the tag inside the quotes, before the words it changes: `"closing": "<slow> We look forward to seeing you."` **Timbre 3 supports these 13 audio tags, and no others:**

| Kind | Tags |
|---|---|
| Laughter | `<giggle>` `<laugh>` |
| Breath | `<sigh>` `<exhales>` `<sniffles>` `<yawns>` `<coughs>` `<clears throat>` |
| Voice | `<whispers>` `<shouting>` `<excited>` |
| Pace | `<slow>` |
| Silence | `<pauses>` (about half a second) |

## Send it on WhatsApp

You send the files yourself. The program never opens WhatsApp or contacts anyone.

1. **Send one file to yourself first**, and play it on your phone.
2. On your computer, open WhatsApp and the guest's chat. Click the attach button, choose **Document**, and pick that guest's file from `guests`.
3. **Check that the name on the file matches the chat** before you press send.

**Why MP3?** Meta's page for businesses lists MP3 among the [audio types WhatsApp supports](https://developers.facebook.com/documentation/business-messaging/whatsapp/messages/audio-messages), up to 16 MB. OGG, the voice-note type, works there only with one kind of encoding (Opus). MP3 also plays on any computer, so you can check the exact file you will send. The sample files are about 350 KB, far below that limit.

The WhatsApp Help Center allows [documents of up to 2 GB](https://faq.whatsapp.com/453914586839706) in the app. These facts were checked on 31 Dec 2026, so look at the official pages for changes. Neither page says which type plays best. **The files were not tested inside WhatsApp**, which is why step 1 matters.

## If something goes wrong

The program checks both files before it sends anything. Find the message you see:

| You see | What it means | How to fix it |
|---|---|---|
| `running scripts is disabled on this system` (Windows) | Windows blocks the activate command by default. | Run Option A or Option B from [Step 1b](#step-1-make-a-private-python-space), then run `.venv\Scripts\activate` again. If it is still blocked, your company may control this setting: type `cmd`, press **Enter**, and run `.venv\Scripts\activate` there. |
| `python is not recognized` or the Microsoft Store opens (Windows) | Python isn't installed, or "Add python.exe to PATH" wasn't ticked. | Run the Python installer again, choose **Modify**, and tick **Add Python to environment variables**. Then close and reopen the terminal. |
| `command not found: python` (Mac) | A Mac calls it `python3`. | Use the **Mac** boxes in this guide, which all say `python3`. |
| `Error: Set GNANI_API_KEY in your environment or in a .env file.` | The program can't find your key. | Check there is a file named exactly `.env` (not `.env.txt`) in this folder, with your key in it. See [Step 3](#step-3-add-your-api-key). |
| `Error: GNANI_API_KEY should start with vach_...` | The key was pasted with extra characters. | Open `.env` and make sure the line is `GNANI_API_KEY=vach_...` with no quotes or spaces. |
| `Timbre API returned 401` or `403` | The key is wrong or has expired. | Copy a fresh key from [app.gnani.ai](https://app.gnani.ai). |
| `No module named 'dotenv'`, `'requests'` or `'lameenc'` | The add-ons aren't installed, or `(.venv)` isn't active. | Run [Step 1b](#step-1-make-a-private-python-space), then [Step 2](#step-2-install-the-add-ons) again. |
| `Error: File not found: ...` | The file name is wrong, or the file isn't in this folder. | Check the spelling, and that it isn't saved as `my_wedding.json.txt`. |
| `Error: Expecting ...`, `Illegal trailing comma before end of ...`, `Invalid control character at ...`, `Invalid \escape` or `Extra data`, with a line number | The punctuation in the wedding file is wrong, on that line or the one above. | **Expecting:** add the missing comma, quote or bracket. **Trailing comma:** delete the last comma before `}` or `]`. **Control character:** keep each sentence on one line, with a quote at both ends. **Escape:** delete the `\`. **Extra data:** delete what comes after the last `}`. |
| `Error: Missing field 'closing' in an input file. ...` | That line is missing or misspelled in the wedding file. | Copy the line from [wedding.json](wedding.json) and change the words. |
| `Error: ... has lost its { } brackets. ...` | The file, a language or a function isn't inside its own `{ }`. | Compare it with [wedding.json](wedding.json). |
| `Error: Function 1 has 'Time', which doesn't belong there. ...` | A name is misspelled, has a capital letter, or is in the wrong place. | Use the names it lists. `note` goes [inside each language](#write-your-own-invitation). |
| `Error: The wedding file has 'note' twice in the same part. ...` | Only one of them could be used. | Delete one, or join them into one sentence. |
| `Error: ... needs a "hindi" part, an "english" part, or both.` | Both language parts are missing or misspelled. | Write `"hindi"` or `"english"` in small letters. |
| `Error: "functions" needs at least one function.` | The list of functions is empty. | Add at least one. |
| `Error: "guest_opening" in "hindi" must have {guest} where the name goes.` | The place for the name was deleted. | Put `{guest}` back, in English letters. |
| `Error: "say" must be a list of pairs like "written": "spoken".` | One side of a pair is empty, or `say` has the wrong shape. | Fix the pair, or write `"say": {}`. |
| `Error: Function 1: can't read the date ...` | The date doesn't exist, or the date or time is written another way. | Write `"2027-11-21"` and `"19:30"`. Midnight is `"00:00"` with the next day's date. |
| `Error: "closing" in "hindi" is empty. Write what the voice should say.` | There is nothing to say on that line. | Write the words. |
| `Error: "closing" in "english" is 899 characters long. ...` | The line is too long to sound natural. | Keep it under 600 characters. |
| `Error: "venue" (hindi) of function 1 has 'The' in it. Write Hindi lines in Hindi script (देवनागरी), so the voice reads them correctly.` | A Hindi line has English letters, or an English line has Hindi ones. | Write it in the right script. For a guest, fill in the [`say` cell](#greet-each-guest-by-name). |
| `Error: "closing" in "english" has a { or } in it. ...` | `{guest}` or another bracket is on a line that is the same for everyone. | Delete it. Use `{guest}` only in `guest_opening`. |
| `Error: Can't tell how to say '6वां'. Write it in words, like पहली or छठी.` | Hindi has special words for 1st to 4th and 6th. | Write the word, such as `छठा`. |
| `Error: Can't tell how to say the number in ...` | A date, time, price, decimal or a number such as `1,000` is in a sentence. | Write it in words. Use `date` and `time` for functions. |
| `Error: ... is not saved as UTF-8 text, so Hindi can't be read. ...` | The Hindi letters were lost when the file was saved, or it is an Excel file. | Save it as **CSV UTF-8 (Comma delimited)**. |
| `Error: my_guests.csv: the first line must be: name,language,say` | The column names are missing or misspelled, or there is another column. | Fix that line, and delete other columns. |
| `Error: my_guests.csv, line 4 or above: a double quote is missing or in the wrong place. ...` | A cell starts with `"` but doesn't end with it. | Look at that line and the ones above it. Add the missing quote, or delete the extra one. |
| `Error: my_guests.csv has no guests. ...` | There are only column names. | Add your guests and save the file. |
| `Error: my_guests.csv, line 2: the language must be hindi or english, ...` | The cell is empty, misspelled, or a language your wedding file doesn't have. | Fix the cell. |
| `Error: my_guests.csv, line 2 has too many commas. ...` | A name has a comma in it. | Put double quotes around it: `"Meera, Ravi"`. |
| `Error: my_guests.csv, line 3: 'Asha' is already in the list with another "say". ...` | Two different guests would get the same file name. | Make the names different, such as `Asha (Pune)`. |
| `Error: This needs 85 new clips, and the limit is 60. ...` | One run may make only 60 new clips. | If the number is right, add the `--max-clips` it shows. |
| `Error: --redo: no clip has ... in it. ...` | Those words aren't in this invitation. | Copy them from the listening page, and add the same `--wedding` and `--guests`. |
| `Error: 'Vasuda' is not a voice this cookbook uses. ...` | The voice name is misspelled. | Use a name from [the 13 voices](#the-13-voices). |
| `Error: Unknown audio tag(s) ['wisper'] ...` | A tag is misspelled or not supported. | Use the [list of 13 tags](#add-feelings-with-audio-tags). |
| `Error: There is a < or > that is not part of a complete tag in ...` | A tag isn't closed. | Close it, like `<slow>`, or delete the sign. |
| `Error: ... already has other files in it. ...` | The folder after `--out` holds files the program didn't make. | Choose a new folder name. |
| `Error: Can't replace ... Close the app that is playing it, ...` | The old file is open. | Close the player and run the same command. |
| `Error: Timbre sent audio in an unexpected format. ...`, `Timbre sent audio that was cut short. ...` or `Timbre sent a silent clip. ...` | A problem with one reply. | Run the same command again. |
| `Retrying (1 of 3): ...` | Gnani's service is busy, or had a short hiccup. | Nothing. The program tries again by itself. |
| `Error: The API returned 429 on all 4 tries ...` | Too many requests in a short time. | Wait a minute and run the same command. Finished clips are not made again. |
| `Error: Could not reach the Timbre API: ...` | The internet connection dropped. | Check it and run the same command. Finished clips are not made again. |
| `Note: "..." in "say" is not in any line, ...` | Not an error. That correction changes nothing. | Check its spelling, or delete the pair. |
| `Note: 2 older file(s) were not updated by this run. ...` | Invitations from an earlier run are still there, and may have old details. | Delete them, or run again with the full guest list and both languages. |
| `.env.txt` instead of `.env` (Windows) | Notepad added `.txt` when saving. | Run `ren .env.txt .env` in the terminal. |

## How it works, in one picture

```mermaid
flowchart LR
  A[wedding.json] --> C[Check both files,<br/>put dates in words]
  B[Guest list] --> C
  C --> D[Show the count<br/>and ask]
  D --> E[Timbre 3 reads<br/>the new lines]
  E --> F[Join greeting<br/>and shared lines]
  F --> G[listen.html]
  F --> H[MP3 files to send]
```

Reading it left to right:

1. **wedding.json** and the **guest list** hold everything you write.
2. **Check both files, put dates in words** stops at the first mistake.
3. **Show the count and ask** happens before any credits are used.
4. **Timbre 3 reads the new lines** and skips the ones already saved.
5. **Join greeting and shared lines** happens on your computer.
6. **listen.html** is for checking, and the **MP3 files** are for sending.

## For developers: how the code works

Everything is in [make_invitation.py](make_invitation.py). The settings are just below the `timbre-client` block. Changing `LEVEL` or `RATE` makes every clip again, which uses credits. `BITRATE`, `GAP` and `MAX_CLIPS` don't.

| Part of the file | What it does |
|---|---|
| `timbre-client` block | A small client for the Timbre 3 REST API, shared by every cookbook. If you change it, change it in the other cookbooks too. |
| [dry_run.py](dry_run.py) (separate file) | Swaps `requests.post` for a fake that returns a beep of 0.08 s per character. Logs every request to `out/dry_run_requests.json`. |
| `number()`, `ordinal()`, `hindi_ordinal()`, `say_date()`, `say_time()` | Dates and times in words, per language. |
| `numbers_in_words()` | Digits typed inside a sentence. Raises an error when the reading is unclear. |
| `Speaker.words()` | Applies `say`, then the number rules, then checks the script. Its result is the exact text sent. |
| `load_wedding()`, `load_guests()`, `check_keys()` | Validate both files and build the clip texts. An unknown name in the wedding file is an error. |
| `clip_path()` | Names a clip by a hash of its text, voice, language, model and audio settings. `saved()` checks that it is whole. |
| `make_clips()`, `tidy()`, `to_mp3()` | One request per clip, trimmed to one loudness, then joined and encoded. |

### Why a guest adds only one clip

Each file is an opening plus the shared `body` clips. `clips` is keyed by path, and the path comes from the text, so a shared line appears once however many guests there are:

```python
for _, lang, opening in files:
    for text in (opening, *spoken[lang]["body"]):
        clips.setdefault(clip_path(out / "clips", text, voice, lang), (lang, text))
```

- **Test runs:** under `dry_run.py`, clips and results start with `test_`, so a real run can't pick up a beep.
- **Safe writes:** `save()` writes a `.part` file and then swaps it in. All clips are made before any MP3 is replaced.
- **Pace:** requests are 1.05 s apart, because Timbre takes 60 a minute per key.
- **Format:** 24 kHz mono, encoded at 64 kbit/s, is about 480 KB a minute.

### Add another language

Add it to `LANGUAGES`, `DAYS` and `MONTHS`. Then add its rules to `number()`, `say_date()`, `say_time()` and `numbers_in_words()`, its script check to `Speaker.words()`, and its function sentence to `load_wedding()`.

### Command-line options

| Option | Default | Meaning |
|---|---|---|
| `--wedding` | `wedding.json` | The wedding file |
| `--guests` | none | The guest list, as a CSV file |
| `--out` | `out/<name of the wedding file>` | The folder to save everything in |
| `--max-clips` | `60` | The most new clips this run may make |
| `--redo` | none | Make the clips that contain these words again |
| `--yes` | off | Don't ask before making clips |

> **Last tested:** 31 Dec 2026 with `timbre-v3.0`, Python 3.14.

## Privacy, wording and music

- **Your guest list is private.** Names, dates and addresses you type are sent to Gnani to be spoken. Keep your own files named `my_...`, don't upload them, and delete `out/` when you no longer need it. Listed names also appear in file names.
- **Use your own family's words.** The sample wording is neutral. Change the sentences to suit your faith, region and families, and name the couple and hosts in the order you prefer. Ask an elder or a fluent speaker to listen before you send.
- **Tell guests it is a computer voice** if they might take it for a family member.
- **There is no music in the files.** If you add some in another app, use music you made or have permission to share. Buying or streaming a film song doesn't give you that permission.

## Next steps

Other Gnani cookbooks that go well with this one:

- **[Manage brand pronunciation across languages](../016-brand-pronunciation)**, for names that are hard to get right
- **[Audio tour app](../093-audio-tour-app)**, for spoken guides to places
- **[Audiobooks from public-domain Indian literature](../001-audiobook-public-domain)**, for longer stories with several voices

## Common questions

- **How do I make an audio wedding invitation?** Write your sentences, dates and places in one file, run one command, and listen to the MP3 files it makes. Timbre 3 reads them in Hindi and English.
- **Can each guest hear their own name?** Yes. Add a guest list, and each guest gets a file that opens with their name.
- **What happens if the venue changes?** Edit that line and run the same command. Only the changed line is made again, and every guest's file is updated.
- **Does it send the invitations for me?** No. You send each file yourself on WhatsApp.
- **Can I use it for another event?** Yes. Change the sentences and the function names. The dates and times work the same way.

<details>
<summary><strong>Full script</strong> (the whole of make_invitation.py, for reading on the web)</summary>

```python make_invitation.py
"""Make an audio wedding invitation in Hindi and English with Gnani's Timbre 3 text to speech.

Make the sample invitation:
    python3 make_invitation.py
Also greet each guest by name:
    python3 make_invitation.py --guests sample_guests.csv
It shows how many clips it will make and asks before it uses credits. Lines that haven't changed are not made again.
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
import unicodedata
import wave
from array import array
from datetime import date, time, timedelta
from pathlib import Path
from time import sleep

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

VOICE = "Vasudha"  # used when the wedding file has no "voice"
RATE = 24000  # clear speech in a small file
AUDIO = AudioConfig(sample_rate=RATE)
BITRATE = 64  # kbit/s MP3: about 480 KB a minute, quick to send and to download on a phone
LEVEL = 3500  # every clip gets the same loudness, so the greeting matches the rest
GAP = 0.6  # seconds of quiet between two clips
MAX_CLIPS = 60  # the most new clips one run may make, unless --max-clips says otherwise
LANGUAGES = {"hindi": "hi-IN", "english": "en-IN"}
LINES = ("opening", "guest_opening", "invitation", "closing")
GUEST = "\ue000"  # stands in for {guest} while the line around it is checked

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
        raise ValueError(f"Unknown audio tag(s) {unknown} in {text[:60]!r}. "
                         "The API strips unknown tags without an error, so fix them first.")
    if re.search(r"[<>]", TAG_RE.sub("", text)):
        raise ValueError(f"There is a < or > that is not part of a complete tag in {text[:60]!r}. Write tags like <slow>.")


# ---------------------------------------------------------------------------
# Numbers, dates and times in words: fixed rules, so the same date is always said the same way
# ---------------------------------------------------------------------------

HINDI = ("शून्य एक दो तीन चार पांच छह सात आठ नौ दस ग्यारह बारह तेरह चौदह पंद्रह सोलह सत्रह अठारह उन्नीस बीस "
         "इक्कीस बाईस तेईस चौबीस पच्चीस छब्बीस सत्ताईस अट्ठाईस उनतीस तीस इकतीस बत्तीस तैंतीस चौंतीस पैंतीस छत्तीस "
         "सैंतीस अड़तीस उनतालीस चालीस इकतालीस बयालीस तैंतालीस चवालीस पैंतालीस छियालीस सैंतालीस अड़तालीस उनचास पचास "
         "इक्यावन बावन तिरपन चौवन पचपन छप्पन सत्तावन अट्ठावन उनसठ साठ इकसठ बासठ तिरसठ चौंसठ पैंसठ छियासठ सड़सठ "
         "अड़सठ उनहत्तर सत्तर इकहत्तर बहत्तर तिहत्तर चौहत्तर पचहत्तर छिहत्तर सतहत्तर अठहत्तर उन्यासी अस्सी इक्यासी "
         "बयासी तिरासी चौरासी पचासी छियासी सत्तासी अट्ठासी नवासी नब्बे इक्यानवे बानवे तिरानवे चौरानवे पचानवे "
         "छियानवे सत्तानवे अट्ठानवे निन्यानवे").split()
SMALL = ("zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen "
         "seventeen eighteen nineteen").split()
TENS = "_ _ twenty thirty forty fifty sixty seventy eighty ninety".split()
ORDINALS = {"one": "first", "two": "second", "three": "third", "five": "fifth", "eight": "eighth", "nine": "ninth",
            "twelve": "twelfth"}
DAYS = {"hindi": "सोमवार मंगलवार बुधवार गुरुवार शुक्रवार शनिवार रविवार".split(),
        "english": "Monday Tuesday Wednesday Thursday Friday Saturday Sunday".split()}
MONTHS = {"hindi": "जनवरी फ़रवरी मार्च अप्रैल मई जून जुलाई अगस्त सितंबर अक्टूबर नवंबर दिसंबर".split(),
          "english": "January February March April May June July August September October November December".split()}


def number(n: int, lang: str) -> str:
    """0 to 9999 in words."""
    if lang == "english" and n < 100:
        return SMALL[n] if n < 20 else TENS[n // 10] + (f"-{SMALL[n % 10]}" if n % 10 else "")
    if n < 100:
        return HINDI[n]
    size, word = (1000, {"hindi": "हज़ार", "english": "thousand"}) if n >= 1000 else (100, {"hindi": "सौ", "english": "hundred"})
    rest = f" {number(n % size, lang)}" if n % size else ""
    return f"{number(n // size, lang)} {word[lang]}{rest}"


def ordinal(n: int) -> str:
    head, last = re.fullmatch(r"(.*?)([a-z]+)", number(n, "english")).groups()
    return head + ORDINALS.get(last, f"{last[:-1]}ieth" if last.endswith("y") else f"{last}th")


HINDI_ORDINAL_RE = re.compile(r"(\d{1,4})(वां|वाँ|वीं|वें|वा|वी|वे|ला|ली|ले|रा|री|रे|था|थी|थे|ठा|ठी|ठे)(?![\u0900-\u0963])")


def hindi_ordinal(m: re.Match) -> str:
    """12वीं is बारहवीं. 1 to 4 and 6 have their own words (पहला, छठा), so the writer types those."""
    if int(m[1]) in (0, 1, 2, 3, 4, 6) or m[2][0] != "व":
        raise ValueError(f"Can't tell how to say {m[0]!r}. Write it in words, like पहली or छठी.")
    return number(int(m[1]), "hindi") + m[2]


def numbers_in_words(text: str, lang: str) -> str:
    """Digits typed in a name or an address: 12 is a number; 411001, 411 001 and 007 are read digit by digit."""
    # The last part is three numbers joined by / or -, which is nearly always a date
    if re.search(r"\d[:.,]\d|[₹$%]\s*\d|\d\s*%|\d\s*[/-]\s*\d+\s*[/-]\s*\d", text):
        raise ValueError(f"Can't tell how to say the number in {text[:60]!r}. Write it in words. "
                         "Dates and times go in \"date\" and \"time\".")
    if lang == "english":
        text = re.sub(r"\b(\d{1,4})(?:st|nd|rd|th)\b", lambda m: ordinal(int(m[1])), text, flags=re.I)
    else:
        text = HINDI_ORDINAL_RE.sub(hindi_ordinal, text)
    text = re.sub(r"\d{3,}(?:\s\d{3,})+", lambda m: "".join(m[0].split()), text)  # a PIN code or phone number with a space
    text = re.sub(r"(?<=\d)\s*/\s*(?=\d)", {"hindi": " बटा ", "english": " by "}[lang], text)  # house number 12/4

    def words(m: re.Match) -> str:
        n = m[0]
        said = number(int(n), lang) if len(n) < 5 and n[0] not in "0०" else " ".join(number(int(d), lang) for d in n)
        before, after = text[:m.start()][-1:], text[m.end():m.end() + 1]
        glued = before and unicodedata.category(before)[0] in "LM"  # M: a Hindi vowel sign, as in बी12
        return (" " if glued else "") + said + (" " if after.isalpha() else "")  # 14B becomes "fourteen B"

    return re.sub(r"\d+", words, text)


def say_date(day: date, lang: str) -> str:
    weekday, month = DAYS[lang][day.weekday()], MONTHS[lang][day.month - 1]
    if lang == "hindi":
        return f"{weekday}, {number(day.day, lang)} {month} {number(day.year, lang)}"
    year = f"twenty {number(day.year % 100, lang)}" if day.year % 100 > 9 else number(day.year, lang)
    return f"{weekday}, the {ordinal(day.day)} of {month}, {year}"


def say_time(day: date, at: time, lang: str) -> str:
    """The way people say it: 19:30 is शाम साढ़े सात बजे, or "seven thirty in the evening"."""
    h, m = at.hour, at.minute
    hour, following = h % 12 or 12, h % 12 + 1
    if lang == "hindi":
        special = {(1, 30): "डेढ़", (2, 30): "ढाई"}.get((hour, m))
        clock = (f"{HINDI[hour]} बजे" if m == 0 else f"{special} बजे" if special else f"सवा {HINDI[hour]} बजे" if m == 15
                 else f"साढ़े {HINDI[hour]} बजे" if m == 30 else f"पौने {HINDI[following]} बजे" if m == 45
                 else f"{HINDI[hour]} बजकर {HINDI[m]} मिनट पर")
        part = "रात" if h < 4 or h > 19 else "सुबह" if h < 12 else "दोपहर" if h < 16 else "शाम"
        said = f"{part} {clock}"
    else:
        minutes = "o'clock" if m == 0 else f"oh {SMALL[m]}" if m < 10 else number(m, lang)
        part = ("at night" if h < 4 or h > 20 else "in the morning" if h < 12 else "in the afternoon" if h < 17
                else "in the evening")
        said = "twelve noon" if (h, m) == (12, 0) else "twelve midnight" if (h, m) == (0, 0) else (
            f"{number(hour, lang)} {minutes} {part}")
    if h < 4:  # 00:40 on Sunday is Saturday night to most guests, so say both
        before = DAYS[lang][(day - timedelta(days=1)).weekday()]
        said += {"hindi": f", यानी {before} की देर रात", "english": f", that is, late on {before} night"}[lang]
    return said


# ---------------------------------------------------------------------------
# The two input files: every line is checked before the first request
# ---------------------------------------------------------------------------

NOT_UTF8 = ("{} is not saved as UTF-8 text, so Hindi can't be read. In Excel, choose File > Save As and the type "
            "'CSV UTF-8 (Comma delimited)'. In TextEdit, choose Format > Make Plain Text first.")


def read_text(path: Path) -> str:
    try:
        text = path.read_text(encoding="utf-8-sig")
    except UnicodeDecodeError:
        raise ValueError(NOT_UTF8.format(path.name)) from None
    if "???" in text:  # what Excel leaves when it saves Hindi in an old format
        raise ValueError(NOT_UTF8.format(path.name))
    return text


def nfc(text: str) -> str:
    """One stored form for each letter: ज़ can be typed as one character or as two."""
    return unicodedata.normalize("NFC", text)


def check_keys(part, allowed: tuple, where: str) -> None:
    """A misspelled name would lose a detail without a word, so stop on any name the program doesn't use."""
    if not isinstance(part, dict):
        raise ValueError(f"{where} has lost its {{ }} brackets. Compare it with wedding.json.")
    unknown = [k for k in part if k not in allowed]
    if unknown:
        raise ValueError(f"{where} has {unknown[0]!r}, which doesn't belong there. It can have only: {', '.join(allowed)}.")


def no_repeats(pairs: list[tuple]) -> dict:
    """JSON keeps only the last of two equal names, so the first would be lost."""
    names = [k for k, _ in pairs]
    twice = next((k for k in names if names.count(k) > 1), None)
    if twice:
        raise ValueError(f"The wedding file has {twice!r} twice in the same part. Delete one, or join them.")
    return dict(pairs)


class Speaker:
    """Turns written text into the exact words the voice gets."""

    def __init__(self, say: dict[str, str]):
        self.say, self.used = {nfc(k): nfc(v) for k, v in say.items()}, set()

    def words(self, text, lang: str, where: str) -> str:
        text = nfc(text) if isinstance(text, str) else ""
        for written, spoken in self.say.items():
            # Whole words only. \w leaves out Hindi vowel signs, so the Hindi letters are listed too.
            letter = r"[\w\u0900-\u0963\u0966-\u097f]"
            text, found = re.subn(rf"(?<!{letter}){re.escape(written)}(?!{letter})", lambda _: spoken, text)
            if found:
                self.used.add(written)
        check_tags(text)
        if not any(c.isalnum() or c == GUEST for c in TAG_RE.sub("", text)):
            raise ValueError(f"{where} is empty. Write what the voice should say.")
        if "{" in text or "}" in text:
            raise ValueError(f'{where} has a {{ or }} in it. {{guest}} works only in "guest_opening".')
        text = " ".join(numbers_in_words(text, lang).split())
        wrong = re.search(r"[A-Za-z]+" if lang == "hindi" else r"[\u0900-\u097f]+", TAG_RE.sub("", text))
        if wrong:
            raise ValueError(f"{where} has {wrong[0]!r} in it. Write {lang.capitalize()} lines in "
                             f"{'Hindi script (देवनागरी)' if lang == 'hindi' else 'English letters'}, so the voice reads them correctly.")
        if len(text) > 600:
            raise ValueError(f"{where} is {len(text)} characters long. Keep each line under 600.")
        return text


def load_wedding(path: Path) -> tuple[str, dict[str, dict], Speaker]:
    """Returns (voice, {language: {"opening", "guest_opening", "body": [clip texts]}}, speaker)."""
    data = json.loads(read_text(path), object_pairs_hook=no_repeats)
    check_keys(data, ("voice", *LANGUAGES, "functions", "say"), path.name)
    voice, say, functions = data.get("voice", VOICE), data.get("say", {}), data["functions"]
    if voice not in VOICES:
        raise ValueError(f"'{voice}' is not a voice this cookbook uses. Choose one of: {', '.join(VOICES)}.")
    if not isinstance(say, dict) or not all(k.strip() and isinstance(v, str) and v.strip() for k, v in say.items()):
        raise ValueError('"say" must be a list of pairs like "written": "spoken".')
    if not isinstance(functions, list) or not functions:
        raise ValueError('"functions" needs at least one function.')
    languages = [lang for lang in LANGUAGES if lang in data]
    if not languages:
        raise ValueError(f'{path.name} needs a "hindi" part, an "english" part, or both.')
    for lang in languages:
        check_keys(data[lang], LINES, f'"{lang}" in {path.name}')
    for i, f in enumerate(functions, 1):
        check_keys(f, ("date", "time", *LANGUAGES), f"Function {i}")
        for lang in LANGUAGES:
            check_keys(f.get(lang, {}), ("name", "venue", "note"), f'"{lang}" of function {i}')
    speaker, spoken = Speaker(say), {}
    whens = [read_when(f, i) for i, f in enumerate(functions, 1)]
    for lang in languages:
        lines = {k: data[lang][k] for k in LINES}
        if "{guest}" not in str(lines["guest_opening"]):
            raise ValueError(f'"guest_opening" in "{lang}" must have {{guest}} where the name goes.')
        lines["guest_opening"] = lines["guest_opening"].replace("{guest}", GUEST)
        said = {k: speaker.words(v, lang, f'"{k}" in "{lang}"') for k, v in lines.items()}
        body = [said["invitation"]]
        for i, (f, (day, at)) in enumerate(zip(functions, whens), 1):
            part = {k: speaker.words(f[lang][k], lang, f'"{k}" ({lang}) of function {i}').rstrip(" ।.,")
                    for k in ("name", "venue", "note") if k in ("name", "venue") or f[lang].get(k)}
            clock = f", {say_time(day, at, lang)}" if at and lang == "hindi" else f", at {say_time(day, at, lang)}" if at else ""
            stop, venue = ("।", "स्थान है") if lang == "hindi" else (".", "The venue is")
            end = {k: "" if v.endswith(("!", "?")) else stop for k, v in part.items()}
            text = f"{part['name'].rstrip(' !?:')}: {say_date(day, lang)}{clock}{stop} {venue} {part['venue']}{end['venue']}"
            body.append(text + (f" {part['note']}{end['note']}" if "note" in part else ""))
        spoken[lang] = {"opening": said["opening"], "guest_opening": said["guest_opening"], "body": [*body, said["closing"]]}
    for i, (day, at) in enumerate(whens, 1):
        print(f"  Function {i}: {day:%A} {day.day} {day:%B %Y}{f', {at:%H:%M}' if at else ''}{'  (this date has passed)' if day < date.today() else ''}")
    return voice, spoken, speaker


def read_when(function: dict, i: int) -> tuple[date, time | None]:
    day, at = function["date"], function.get("time")
    try:
        if not re.fullmatch(r"\d{4}-\d\d-\d\d", str(day)) or not (at is None or re.fullmatch(r"([01]\d|2[0-3]):[0-5]\d", str(at))):
            raise ValueError
        when = date.fromisoformat(day), time.fromisoformat(at) if at else None
        if not 2000 <= when[0].year <= 2099:
            raise ValueError
        return when
    except ValueError:
        raise ValueError(f"Function {i}: can't read the date {day!r} or the time {at!r}. Write them like "
                         '"2027-11-21" (year-month-day) and "19:30" (24-hour clock, 00:00 to 23:59).') from None


QUOTES = "{}: a double quote is missing or in the wrong place. A quoted name needs one on each side: \"Meera, Ravi\"."


def load_guests(path: Path, spoken: dict, speaker: Speaker) -> list[dict]:
    """One dict per guest: the name for the file, the language, and the greeting to speak."""
    text = read_text(path)
    first = text.lstrip().split("\n")[0]
    reader = csv.reader(io.StringIO(text.lstrip()), delimiter=max(",;\t", key=first.count), skipinitialspace=True, strict=True)
    try:
        lines = [(reader.line_num, cells) for cells in reader]
    except csv.Error:  # a quote that never closes, or text after a closing quote
        raise ValueError(QUOTES.format(f"{path.name}, line {reader.line_num} or above")) from None
    heading = [cell.strip().lower() for cell in lines[0][1]] if lines else []
    names = [h for h in heading if h]
    if not {"name", "language"} <= set(names) <= {"name", "language", "say"} or len(set(names)) != len(names):
        raise ValueError(f"{path.name}: the first line must be: name,language,say")
    guests, seen = [], {}
    for line, cells in lines[1:]:
        where = f"{path.name}, line {line}"
        if any("\n" in cell for cell in cells):  # a missing quote joins this guest to the next ones
            raise ValueError(QUOTES.format(where + " or above"))
        row = dict(zip(heading, cells))
        if len(cells) > len(heading):
            raise ValueError(f'{where} has too many commas. Put double quotes around a name with a comma: "Meera, Ravi".')
        name, lang = " ".join(row.get("name", "").split()), row.get("language", "").strip().lower()
        if not name and not lang:
            continue
        if lang not in spoken:
            raise ValueError(f"{where}: the language must be {' or '.join(spoken)}, not {lang!r}.")
        said = speaker.words(row.get("say", "").strip() or name, lang, f"The guest name on {where}")
        opening = spoken[lang]["guest_opening"].replace(GUEST, said)
        file = re.sub(r'[<>:"/\\|?*\x00-\x1f]', " ", name).strip(" .")[:80] or f"guest {line}"
        if seen.setdefault((file.lower(), lang), opening) != opening:
            raise ValueError(f"{where}: {name!r} is already in the list with another \"say\". Make the names different.")
        if all((g["file"].lower(), g["lang"]) != (file.lower(), lang) for g in guests):  # two same rows need one file
            guests.append({"file": file, "lang": lang, "opening": opening})
    if not guests:
        raise ValueError(f"{path.name} has no guests. Write one on each line under the heading.")
    return guests


# ---------------------------------------------------------------------------
# Audio: one saved clip per different text, joined into MP3s on your computer
# ---------------------------------------------------------------------------

def save(path: Path, data: bytes) -> None:
    """Write next to the file, then swap, so a stopped run never leaves half a file."""
    path.parent.mkdir(parents=True, exist_ok=True)
    part = path.with_name(path.name + ".part")
    part.write_bytes(data)
    try:
        part.replace(path)
    except PermissionError:
        part.unlink()
        raise ValueError(f"Can't replace {path.name}. Close the app that is playing it, then run this again.") from None


def read_wav(data: bytes) -> array:
    with wave.open(io.BytesIO(data), "rb") as w:
        if (w.getsampwidth(), w.getnchannels(), w.getframerate()) != (2, 1, RATE):
            raise ValueError("Timbre sent audio in an unexpected format. Run the same command again.")
        samples = array("h")
        samples.frombytes(w.readframes(w.getnframes()))
        if len(samples) != w.getnframes():
            raise ValueError("Timbre sent audio that was cut short. Run the same command again.")
    return samples


def saved(path: Path) -> bool:
    """True if this clip is there and whole. A damaged one is made again."""
    try:
        return path.exists() and len(read_wav(path.read_bytes())) > 0
    except (ValueError, EOFError, wave.Error):
        return False


def tidy(samples: array) -> array:
    """Cut the quiet ends, then set the loudness, measured on the voiced part only."""
    win = RATE // 100  # 10 ms windows
    energy = [sum(s * s for s in samples[i:i + win]) / win for i in range(0, len(samples) - win + 1, win)]
    if not energy or max(energy) == 0:
        raise ValueError("Timbre sent a silent clip. Run the same command again.")
    loud = [k for k, e in enumerate(energy) if e > max(energy) * 0.002]
    voiced = [e for e in energy if e > max(energy) * 0.1]
    samples = samples[max(0, loud[0] - 8) * win:(loud[-1] + 12) * win]
    gain = min(LEVEL / (sum(voiced) / len(voiced)) ** 0.5, 30000 / max(abs(s) for s in samples))
    return array("h", (int(s * gain) for s in samples))


def to_mp3(clips: list[array]) -> bytes:
    import lameenc

    encoder = lameenc.Encoder()
    encoder.set_bit_rate(BITRATE)
    encoder.set_in_sample_rate(RATE)
    encoder.set_channels(1)
    encoder.set_quality(2)
    encoder.silence()
    quiet = bytes(2 * int(GAP * RATE))
    return bytes(encoder.encode(quiet.join(c.tobytes() for c in clips) + quiet) + encoder.flush())


def clip_path(folder: Path, text: str, voice: str, lang: str) -> Path:
    """The name comes from the words and settings, so an unchanged line is found again and never paid for twice.

    Beeps from dry_run.py start with test_, so a real run can't pick them up.
    """
    key = json.dumps([text, voice, lang, MODEL, AUDIO, LEVEL])
    return folder / f"{prefix()}clip_{hashlib.sha256(key.encode()).hexdigest()[:16]}.wav"


def prefix() -> str:
    return "test_" if os.getenv("TIMBRE_DRY_RUN") else ""


def make_clips(todo: dict[Path, tuple[str, str]], voice: str) -> None:
    client = TimbreClient()
    for i, (path, (lang, text)) in enumerate(todo.items(), 1):
        if i > 1 and not os.getenv("TIMBRE_DRY_RUN"):
            sleep(1.05)  # Timbre takes 60 requests a minute per key
        samples = tidy(read_wav(client.synthesize(text, voice=voice, language=LANGUAGES[lang], audio_config=AUDIO)))
        buffer = io.BytesIO()
        with wave.open(buffer, "wb") as w:
            w.setnchannels(1)
            w.setsampwidth(2)
            w.setframerate(RATE)
            w.writeframes(samples.tobytes())
        save(path, buffer.getvalue())
        print(f"  {i:>3}  {len(samples) / RATE:>4.1f}s  {text[:60]}{'...' if len(text) > 60 else ''}")


def listen_page(rows: list[tuple[str, str, Path]]) -> str:
    """A web page with every clip next to the exact words sent, to check names and dates by ear."""
    items = "\n".join(f'<tr class="clip"><td class="what">{html.escape(what)}</td><td class="words">{html.escape(text)}'
                      f'<audio controls preload="none" src="clips/{path.name}"></audio></td></tr>' for what, text, path in rows)
    return (HERE / "listen_template.html").read_text(encoding="utf-8").replace("__ROWS__", items)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--wedding", type=Path, default=HERE / "wedding.json", help="the couple, families and functions")
    parser.add_argument("--guests", type=Path, help="a guest list (CSV): also make one file for each guest")
    parser.add_argument("--out", type=Path, help="where to save (default: out/ and the name of the wedding file)")
    parser.add_argument("--max-clips", type=int, default=MAX_CLIPS, help="the most new clips this run may make")
    parser.add_argument("--redo", metavar="WORDS", help="make the clips that contain these words again")
    parser.add_argument("--yes", action="store_true", help="don't ask before making clips")
    args = parser.parse_args()

    voice, spoken, speaker = load_wedding(args.wedding)
    guests = load_guests(args.guests, spoken, speaker) if args.guests else []
    for written in speaker.say.keys() - speaker.used:
        print(f'Note: "{written}" in "say" is not in any line, so it changes nothing. Check its spelling.')
    out = args.out or HERE / "out" / args.wedding.stem
    if out.is_file() or (out.is_dir() and any(out.iterdir()) and not (out / "clips").is_dir()):
        raise ValueError(f"{out} already has other files in it. Choose a new folder name after --out.")

    # Every file to send is an opening plus the same shared clips, so one more guest costs one short clip.
    files = [(f"{prefix()}invitation_{lang}.mp3", lang, s["opening"]) for lang, s in spoken.items()]
    files += [(f"guests/{prefix()}{g['file']} ({g['lang']}).mp3", g["lang"], g["opening"]) for g in guests]
    clips = {}  # path: (language, text)
    for _, lang, opening in files:
        for text in (opening, *spoken[lang]["body"]):
            clips.setdefault(clip_path(out / "clips", text, voice, lang), (lang, text))
    redo = unicodedata.normalize("NFC", args.redo) if args.redo else None
    if redo and not any(redo in text for _, text in clips.values()):
        raise ValueError(f"--redo: no clip has {args.redo!r} in it. Copy the words from the listening page.")
    todo = {p: c for p, c in clips.items() if not saved(p) or (redo and redo in c[1])}
    print(f"{len(files)} file(s) to send. New clips to make: {len(todo)}, {sum(len(t) for _, t in todo.values())} characters. "
          f"Already saved: {len(clips) - len(todo)}.")
    if len(todo) > args.max_clips:
        raise ValueError(f"This needs {len(todo)} new clips, and the limit is {args.max_clips}. Nothing was sent. "
                         f"If the number is right, add --max-clips {len(todo)}.")
    if todo and not args.yes and not os.getenv("TIMBRE_DRY_RUN"):
        try:
            answer = input("Make them now? This uses your Gnani credits. Type y and press Enter: ")
        except EOFError:
            answer = ""
        if answer.strip().lower() not in ("y", "yes"):
            print("Nothing was sent.")
            return
    if todo:
        make_clips(todo, voice)

    joined = {}
    for name, lang, opening in files:
        parts = [read_wav(clip_path(out / "clips", t, voice, lang).read_bytes()) for t in (opening, *spoken[lang]["body"])]
        joined[name] = to_mp3(parts)
    for name, mp3 in joined.items():
        save(out / name, mp3)
        print(f"  {len(mp3) / 1024:>4.0f} KB  {name}")
    first = {opening: name for name, _, opening in files}
    page = out / f"{prefix()}listen.html"
    save(page, listen_page([(first.get(text, lang.capitalize()), text, p) for p, (lang, text) in clips.items()]).encode())
    found = [*out.glob(f"{prefix()}invitation_*.mp3"), *(out / "guests").glob("*.mp3")]
    old = sorted(name for p in found if (name := p.relative_to(out).as_posix()) not in joined
                 and p.name.startswith("test_") == bool(prefix()))
    if old:
        print(f"Note: {len(old)} older file(s) were not updated by this run. Delete them if you don't need them: {', '.join(old[:5])}")
    here = Path(os.path.relpath(out)) if out.resolve().is_relative_to(Path.cwd()) else out  # a short path when it can be
    print(f"Saved to {here}. Open {page.name} and listen before you send anything.")


if __name__ == "__main__":
    run(main)
```

</details>
