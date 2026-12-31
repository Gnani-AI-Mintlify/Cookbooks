# Google Sheets text to speech: turn each row into an MP3

> **Reading this in VS Code, Notepad or TextEdit?** You're looking at the raw text, full of symbols like `#`, `**`, `|` and `` ``` ``. In **VS Code**, press **Ctrl + Shift + V** (Mac: **Cmd + Shift + V**) to see the formatted page, with real headings, bold text, tables and clickable links. On GitHub the page is formatted automatically.

Add text to speech to Google Sheets with Gnani Timbre 3: write one line per row, choose a menu item, and each row gets a link to its own MP3 in Google Drive. It speaks Hindi, English and other Indian languages.

> **Hear the result first:** open [sample.mp3](sample.mp3). It is 35 seconds: the seven phone messages of a made-up courier office, in Hindi, English and Marathi, from [sample_sheet.csv](sample_sheet.csv).

| | |
|---|---|
| **Time needed** | About 20 minutes the first time |
| **Difficulty** | Beginner. No coding. You copy two files into Google Sheets, then use a menu. |
| **Language of the sample** | Hindi, English and Marathi. See [Which languages does this work with?](#which-languages-does-this-work-with) |
| **What else you need** | A Google account, and a computer. Python only for an optional test. |

> **Not tested in a real Google Sheet yet.** The script made the sample audio with the real Gnani service, but inside a pretend Google Sheets and Drive on a computer. Google's menus, permission screens and Drive saving follow Google's guides, and were not tried with a real account. Start with a new sheet and the sample rows, not with a sheet you depend on.

## Contents

1. [What this does, in plain words](#what-this-does-in-plain-words)
2. [Which languages does this work with?](#which-languages-does-this-work-with)
3. [What's in this folder](#whats-in-this-folder)
4. [Before you start (one time only)](#before-you-start-one-time-only)
5. [How to copy the commands in this guide](#how-to-copy-the-commands-in-this-guide)
6. [Run it, step by step](#run-it-step-by-step)
7. [Get Python ready (optional)](#get-python-ready-optional)
8. [Make it your own](#make-it-your-own)
9. [What happens when something interrupts it](#what-happens-when-something-interrupts-it)
10. [Who can see your key, and your text](#who-can-see-your-key-and-your-text)
11. [If something goes wrong](#if-something-goes-wrong)
12. [How it works, in one picture](#how-it-works-in-one-picture)
13. [For developers: how the code works](#for-developers-how-the-code-works)
14. [What Google allows](#what-google-allows)
15. [Next steps](#next-steps)
16. [Common questions](#common-questions)

## What this does, in plain words

It is built for someone like Meera, who looks after the phone messages of a made-up courier office in Nagpur. The messages already live in a sheet. When one changes, she needs new audio for that row and nothing else.

**You give it a sheet with a column called `Text`.** Two more columns are optional:

| Column | What's in it | Example |
|---|---|---|
| `Text` | The words to speak, one message per row. **Needed.** | `Our office is open from 9 am to 7 pm.` |
| `Language` | The language of the row. Empty means the program picks it from the script the text is written in. | `Hindi` |
| `Voice` | One of [the 13 voices](#the-13-voices). Empty means `Riyaa`, unless you [change that](#change-the-settings). | `Harshad` |

**You get** three more columns, filled in beside each row, and the audio files:

| You get | What it is |
|---|---|
| `Voice status` | `Done`, `Waiting`, `Skipped` or `Failed`, with the reason |
| `Audio link` | A link that opens the row's MP3 in Google Drive |
| `Audio ID` | A short code for the words, language and voice. It is how the program knows that a row has not changed. **Leave it as it is.** |
| A Drive folder | `Sheet audio - ` and the name of your sheet, with every MP3 in it |

The voice comes from **Timbre 3**, Gnani's text-to-speech service (it turns written text into speech). Your other columns are never changed.

**Every message uses your Gnani credits, so the program is careful:**

- **You always start it.** Editing a cell never sends anything.
- **It counts first.** You see the number of rows and characters, and nothing is sent until you press **OK**.
- **It sends only new and changed rows.** You can sort, move or add rows. Two rows with the same words and voice share one MP3.
- **One run sends at most 20,000 characters.** You can [change that](#change-the-settings).

## Which languages does this work with?

Timbre 3 speaks ten languages, and every voice speaks all of them. Write each one in its own script.

| Under `Language`, write | What to expect |
|---|---|
| `Hindi`, `English` | **Recommended.** Used in the sample and tested. |
| `Marathi` | One sample row, tested. |
| Nothing | Tested with Hindi and English text. The language is picked from the script. |
| `Tamil`, `Telugu`, `Kannada`, `Malayalam`, `Punjabi`, `Bengali`, `Gujarati` | **Not tested** in this cookbook. |

**Write `Marathi` for Marathi rows.** Hindi and Marathi share one script, so an empty cell can't tell them apart. Hindi typed in English letters (`aapka parcel`) is not recommended and not tested.

> **For reviewers:** the Marathi row was written without a native speaker's check.

## What's in this folder

| File | What it is | Do you need to change it? |
|---|---|---|
| [Code.gs](Code.gs) | **The program itself.** You paste it into your sheet's script editor. | No. The settings are at the top ([how](#change-the-settings)) |
| [appsscript.json](appsscript.json) | **The permissions the program may ask for.** You paste this too. | No |
| [sample_sheet.csv](sample_sheet.csv) | **The sample rows.** The office and its messages are made up. | No. Use your own sheet later |
| [sample.mp3](sample.mp3) | What the result sounds like. | No |
| [speak_sheet.py](speak_sheet.py) | Runs `Code.gs` on a CSV file on your computer, without Google. | No |
| [pretend_google.js](pretend_google.js) | The pretend Google Sheets and Drive for that. | No |
| [dry_run.py](dry_run.py) | **The tester.** Uses a pretend Gnani service too, so nothing is sent. | No |
| [check_script.py](check_script.py) | Tests for developers: time limit, two people at once, sorted rows and more. | No |
| [.env.example](.env.example), [requirements.txt](requirements.txt) | The key template and add-ons for the Python files only. | No |

**Everything you need is in this folder.**

## Before you start (one time only)

### 1. A Google account

A free Gmail account or a company account works. Some companies block scripts. If yours does, ask the person who manages Google there.

### 2. A Gnani API key

This is a password that lets the program use Gnani's voices through your account. Sign up at [app.gnani.ai](https://app.gnani.ai) and copy your key. It starts with `vach_`.

### 3. The files of this folder on your computer

You need `sample_sheet.csv` as a file. Open it on GitHub and click the download icon at the top right of the file.

## How to copy the commands in this guide

**You only need this for the optional test on your own computer** ([Step 4b](#step-4-do-a-test-run)). The sheet itself needs no commands.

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

### Step 1: Make a sheet with the sample rows

1. Open [sheets.new](https://sheets.new) in your browser. You get a new, empty sheet.
2. Give it a name at the top left, like `Phone messages`.
3. Choose **File > Import > Upload** and pick `sample_sheet.csv`.
4. Under **Import location**, choose **Replace current sheet**. Then click **Import data**.

**You should see** `Text`, `Language` and `Voice` in row 1, and eight messages below. One row is empty on purpose.

### Step 2: Paste the program into the sheet

1. In the sheet, choose **Extensions > Apps Script**. A new browser tab opens. This is Google's own script editor.
2. Delete everything in the file `Code.gs` there. Then copy all of this folder's [Code.gs](Code.gs) and paste it in. On GitHub, open the file and click the copy icon at its top right. On your computer, open it with Notepad or TextEdit.
3. On the left, click the gear (**Project Settings**) and tick **Show "appsscript.json" manifest file in editor**.
4. Go back to the editor (the `< >` icon). Open `appsscript.json`, delete everything in it, and paste all of this folder's [appsscript.json](appsscript.json).
5. Click the save icon. Close this tab, go back to the sheet, and **reload the page**.

**You should see**, after a few seconds, a new menu called **Gnani voice** at the end of the menu bar.

> **Use a computer.** Google doesn't say whether these menus work in the phone app, so don't count on them there.

### Step 3: Save your key

1. Choose **Gnani voice > Save my Gnani key**.
2. The first time, Google asks for permission. Pick your account, read the list, and allow **all** of it:

   | The program asks to | Why |
   |---|---|
   | Use the sheet it is in | To read your text and write the links. It can't open your other sheets. |
   | Use files it made itself in Drive | To save the MP3 files. It can't see your other files. |
   | Connect to an outside service | To send the text to Gnani. The settings file allows only Gnani's address. |
   | Show boxes inside Google Sheets | For the key box |

3. **Google may warn that the app is not verified.** That is normal for a script you added yourself. Go on only if you pasted the code from this folder. Click the small **Advanced** link on that screen, then the link that starts with **Go to** and ends with **(unsafe)**. Google words it that way for every script it has not checked.
4. If nothing happens afterwards, choose **Save my Gnani key** again.
5. Paste your key into the box and click **Save**.

**You should see** `Saved for you only. You can close this box.`

> **Never type your key into a cell or into the code.** Everyone who can open the sheet could read it there. See [Who can see your key](#who-can-see-your-key-and-your-text).

### Step 4: Do a test run

**4a. In the sheet.** Choose **Gnani voice > Count characters (sends nothing)**. **You should see:**

```text
7 row(s) to send, 415 characters.
1 row(s) repeat the words of another row and will share its audio.
```

**4b. On your own computer (optional).** This runs the same program against a pretend Google and a pretend Gnani. **Nothing is sent.** It needs Python, so do [Get Python ready](#get-python-ready-optional) first, or go straight to Step 5.

**Windows:**

```powershell
python dry_run.py speak_sheet.py speak --out out/test
```

**Mac:**

```bash
python3 dry_run.py speak_sheet.py speak --out out/test
```

It answers its own question with OK. **You should see** the length of each file and its name (`...` marks lines left out here):

```text
[Make audio?]
7 row(s) to send, 415 characters.
...
    4.1s  नमस्ते! नागपुर एक्सप्रेस कूरियर में आपका a8d6f7c.mp3
    5.0s  पार्सल का पता जानने के लिए एक दबाएँ। नई ad0d053.mp3
    ...
Made 7 audio file(s), 415 characters.
Saved out\test\sheet.csv and the audio in out\test\audio
[dry run] 7 request(s), 415 characters
```

These MP3 files are silent. **That's expected.**

### Step 5: Make the audio

1. Choose **Gnani voice > Make audio for new and changed rows**.
2. Read the count, then click **OK**.

This uses credits from your Gnani account. The sample uses 415 characters and takes about 2 seconds a row. **You should see** `Voice status` change from `Waiting` to `Making audio...` to `Done`, one row at a time. At the end a small box says:

```text
Made 7 audio file(s), 415 characters.
```

**Now choose the same menu item again.** It says `Nothing was sent: no new or changed rows.` Then change a word in one row and run it once more. Only that row is sent.

### Step 6: Listen, and share the audio

Click a link under `Audio link` to play the MP3 in Drive. The folder `Sheet audio - Phone messages` in **My Drive** holds all of them. To save one on your computer, open it and click the download icon.

**Only you can open the files at first.** Sharing the sheet does not share the audio. To let others listen, right-click the folder in Drive and choose **Share**.

## Get Python ready (optional)

Skip this if you only use the sheet.

**1. Install Python 3.10 or newer** from [python.org/downloads](https://www.python.org/downloads/). On Windows, **tick "Add python.exe to PATH"** in the installer. Then download this whole folder: on the main GitHub page of these cookbooks, choose **Code > Download ZIP**, and unzip it. Open a **terminal** (a window where you type commands) in the folder of this cookbook:

- **Windows:** open the folder in File Explorer, click the address bar, type `powershell` and press **Enter**.
- **Mac:** right-click the folder in Finder and choose **Services > New Terminal at Folder**.

**2. Make a private Python space.**

This creates a folder called `.venv` that keeps this program's add-ons separate from the rest of your computer.

**2a. Create the space** (only once):

**Windows:**

```powershell
python -m venv .venv
```

**Mac:**

```bash
python3 -m venv .venv
```

**2b. Switch it on:**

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

> **Important:** every time you open a **new** terminal to use this cookbook, run **2b** again (on Windows, with Option A first, unless you chose Option B). You don't need to repeat 2a.
>
> **Windows:** if you still see "running scripts is disabled on this system", see [If something goes wrong](#if-something-goes-wrong).

**3. Install the add-ons:**

**Windows:**

```powershell
python -m pip install -r requirements.txt
```

**Mac:**

```bash
python3 -m pip install -r requirements.txt
```

**You should see** a line starting with `Successfully installed`.

> **Mac with an Intel chip:** one add-on, `quickjs-ng`, has no ready-made version for it and may fail to install. The sheet works without it.

**4. Only to make real audio on your computer:** make a copy of `.env.example` called `.env`, and put your key after the `=` sign:

**Windows:**

```powershell
copy .env.example .env
```

**Mac:**

```bash
cp .env.example .env
```

Nothing is printed. Open the new file with `notepad .env` (Mac: `open -e .env`).

The line should look like `GNANI_API_KEY=vach_abc123yourkeyhere`, with no quotes and no spaces.

## Make it your own

### Use your own sheet

Do [Step 2](#step-2-paste-the-program-into-the-sheet) in your sheet, and make sure row 1 has a column called `Text`. Capital letters don't matter. The program works on **the tab you have open**, and hidden or filtered rows count too.

**The cell is read the way it looks.** `₹1,200` is spoken as you see it, and so is the result of a formula. For example, paste this into a `Text` cell:

```text
="Your parcel will arrive on "&TEXT(TODAY()+1,"dddd")&"."
```

> **A formula that changes by itself makes a changed row.** The one above gives new words every day, so each day's run sends it again. It is still never sent until you choose the menu item.

### Make one row again

Empty its `Audio link` cell and run the menu item. **If other rows have the same words, language and voice, empty theirs too.** Otherwise the row takes their audio again. This is useful after a word came out wrong. The earlier file stays in Drive, and you can delete it by hand.

### The 13 voices

Timbre 3 has 13 voices: 7 female and 6 male. Write the name exactly as shown, with a capital first letter. A row with another name is skipped.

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

### Add a feeling with Timbre 3 audio tags

Put a tag in the text, like `<excited> Good news!` in the sample. **Only these 13 tags work:** `<clears throat>`, `<coughs>`, `<excited>`, `<exhales>`, `<giggle>`, `<laugh>`, `<pauses>`, `<shouting>`, `<sigh>`, `<slow>`, `<sniffles>`, `<whispers>`, `<yawns>`. A row with another tag is skipped. Tags count as characters.

### Change the settings

Open **Extensions > Apps Script**. The settings are the first lines of `Code.gs`. Save after a change.

| Setting | In the file | What it means |
|---|---|---|
| `language` | `'auto'` | Used when `Language` is empty |
| `voice` | `'Riyaa'` | Used when `Voice` is empty |
| `speed` | `1.0` | `0.8`, `1.0` or `1.2`. A new speed makes every row a changed row. |
| `charactersPerRun` | `20000` | The most characters one run sends. More rows wait for the next run. |
| `charactersPerRow` | `6000` | A longer row is skipped, with a note to split it. |
| `folderName` | `'Sheet audio'` | The start of the Drive folder's name |

### Make audio without a Google account

This saves the MP3 files on your computer and uses your Gnani credits. Download any sheet with **File > Download > Comma-separated values (.csv)**, or use the sample. After [Get Python ready](#get-python-ready-optional), run:

**Windows:**

```powershell
python speak_sheet.py speak --sheet sample_sheet.csv --out out
```

**Mac:**

```bash
python3 speak_sheet.py speak --sheet sample_sheet.csv --out out
```

It shows the count, and you type `yes`. The MP3 files are in `out/audio`, and `out/sheet.csv` has the statuses. Run it again and only new or changed rows are sent. A downloaded sheet can already have links to Google Drive. Those files are not on your computer, so the first run here makes those rows again, and the count includes them. **Use a separate `--out` folder for each sheet**, because audio that the new sheet doesn't use is moved to `old_audio`.

## What happens when something interrupts it

| What happens | What the program does |
|---|---|
| **A big sheet.** Google ends every script after 6 minutes. | It stops by itself before that. The remaining rows say `Waiting`. Choose **Make audio** again to go on. Expect roughly 100 short rows in one run (an estimate, not measured in Google). |
| **Google, or a lost connection, cuts it off** | Finished rows keep their links, because each one is saved before the next starts. Only the row being made can be sent twice. |
| **Two people press the button at once** | The second person sees `Someone else is making audio in this sheet right now` and nothing is sent. |
| **You sort or edit the sheet while it runs** | It looks for each row by its words before it writes the link. A row you edited is left for the next run. |
| **You change or empty a row** | At the next run, once the new audio is saved, the old MP3 goes to the Drive bin, unless another cell in the sheet still links to it. |
| **A formula shows `Loading...` or an error** | The row is skipped this time. Its link and MP3 stay. |
| **You delete a whole row** | Its MP3 stays in Drive. Delete it by hand. |
| **Rows were added after you pressed OK** | They are not sent. You didn't see their count. |

## Who can see your key, and your text

The menu saves the key in Google's **user properties**: a small store that belongs to you and this one script. It is not in a cell or in the code.

| Person | Can they see your key? |
|---|---|
| **Someone who can view or comment** | No. They don't get the menu either. |
| **Someone who can edit** | Not directly. **But an editor can change the program**, and a changed program runs as you the next time you use the menu. It could then read your key. Give edit access only to people you would trust with the key. |
| **Someone who makes a copy of the sheet** | No. A copy gets the program, but not your key. |

- **Each person saves their own key** and uses their own credits. The audio is saved in their own Drive.
- **Someone left the team, or edited the program without asking?** Make a new key at [app.gnani.ai](https://app.gnani.ai) and delete the old one.
- **The text of each row you send goes to Gnani**, and the audio to your Drive. Don't send private details, such as customers' phone numbers, unless you are allowed to.
- **Remove my Gnani key** in the menu deletes the key from the sheet.

## If something goes wrong

Look in the `Voice status` column first. A skipped row is never sent.

| You see | What it means | How to fix it |
|---|---|---|
| No **Gnani voice** menu | The page was not reloaded, the program was not saved, or you can only view the sheet. | Reload and wait a few seconds. Then check [Step 2](#step-2-paste-the-program-into-the-sheet). |
| `Drive is not defined` | `appsscript.json` was not replaced. | Do points 3 to 5 of [Step 2](#step-2-paste-the-program-into-the-sheet) again. |
| `You do not have permission to call ...` or `Specified permissions are not sufficient` | A permission was not allowed, or `appsscript.json` was not replaced. | Check `appsscript.json`, choose the menu item again, and allow the whole list. |
| `No key saved yet. Choose Gnani voice > Save my Gnani key first.` | You have not saved a key in this sheet. Each person saves their own. | Do [Step 3](#step-3-save-your-key). |
| `That is not a Gnani key. ...` | The key was not copied whole. | Copy it again from [app.gnani.ai](https://app.gnani.ai). It starts with `vach_`. |
| `No column called "Text" in row 1 of this tab. ...` | The heading is missing, or another tab is open. | Type `Text` in row 1 above your messages, or open the right tab. |
| `Two columns are called "...". Rename one of them.` | The program can't tell which one to use. | Rename one heading. |
| `Someone else is making audio in this sheet right now. ...` | Another run is going on. | Wait until it ends. After a cut-off run this can take a few minutes. |
| `Skipped: the formula shows #REF!` (or another error) | The formula in that cell is broken or still loading. | Repair the formula, or wait for it, and run again. |
| `Skipped: unknown language`, `unknown voice` or `unknown tag` | A name was mistyped. | See [the languages](#which-languages-does-this-work-with), [the voices](#the-13-voices) and [the tags](#add-a-feeling-with-timbre-3-audio-tags). |
| `Skipped: nothing to say in ...` | The cell has only tags or marks, like `...`. | Write some words. |
| `Skipped: too long, ...` | The row has more than 6,000 characters. | Split it into more rows, or [change the setting](#change-the-settings). |
| `Waiting` | The row has not been made yet. | Choose **Make audio** again. |
| `Making audio...` stays after a run | The run was cut off at that row. | Choose **Make audio** again. |
| `Stopped before Google's 6-minute limit.` | The sheet is too big for one run. | Choose **Make audio** again to go on. |
| `Gnani did not accept your key (401)` or `(403)` | The key is wrong or was deleted. | Save a new key from the menu. In a run on your computer, change it in `.env`. |
| `Gnani is busy (429) on all 3 tries` | Another program is using the same key, or the service is busy. | Wait a minute and run again. Use a separate key for each program. |
| `Gnani sent back empty audio on all 3 tries` | A temporary problem. | Run again. If it stays, change the text. |
| `Gnani returned 400. ...` | Gnani could not use that row. The rest of the line says why. | Change the row and run again. |
| `could not reach Gnani. ...` | The connection failed, or a daily Google limit was reached. | Run again later. The row may have used credits. |
| `Google Drive could not save the audio. ...` | Drive is full or not allowed. The run stops, so no more rows are sent. | Free some space, or check the permission, then run again. |
| A word sounds wrong, or Hindi sounds English | The text is in English letters, or the language is wrong. | Write Hindi in Hindi script and fill in `Language`. |

**Only for the Python files:**

| You see | What it means | How to fix it |
|---|---|---|
| `running scripts is disabled on this system` (Windows) | Windows blocks the activate command by default. | Run Option A in [Get Python ready](#get-python-ready-optional), then activate again. |
| `python is not recognized` (Windows) or `command not found: python` (Mac) | Python isn't on the PATH, or a Mac calls it `python3`. | Windows: run the installer again and tick the PATH box. Mac: use the **Mac** boxes. |
| `No module named 'dotenv'` or `'requests'`, or `Error: The JavaScript engine is missing. ...` | The add-ons aren't installed, or `(.venv)` isn't active. | Do points 2 and 3 of [Get Python ready](#get-python-ready-optional) again. |
| `Error: Set GNANI_API_KEY in your environment or in a .env file.` | The program can't find your key. | Do point 4 of [Get Python ready](#get-python-ready-optional). |
| `Error: GNANI_API_KEY should start with vach_ ...` | The key has extra characters. | Paste it again with no quotes or spaces. |
| `Error: Nobody answered the question, so nothing was sent. ...` | The program runs where nobody can type `yes`. | Add `--yes`. |
| `Error: ... is a folder. ...` or `Error: ... is a spreadsheet file. ...` | The program reads one CSV file. | Save the sheet as **CSV UTF-8** and give that file's name after `--sheet`. |
| `Error: --out must be a folder, but ... is a file. ...` | There is already a file with that name. | Choose another name after `--out`. |
| `Note: the audio of 3 row(s) is not on this computer, ...` | Not an error. The links lead to Google Drive, or the files were moved. | Nothing. Those rows are in the count. Type `no` if you don't want them made again. |
| `Error: File not found: ...` or `Error: ... is empty.` | The CSV name is wrong, or there is nothing in it. | Check the name after `--sheet`. |
| `Error: The sheet file is not UTF-8 text. ...` | Excel saved the CSV in an older format. | Download it from Google Sheets, or save it as **CSV UTF-8**. |
| `Google would have ended the script here, after 6 minutes.` | The run on your computer keeps Google's limit. | Run it again to go on. |
| `Error: 1 check(s) failed.` | `check_script.py` found a problem in a changed `Code.gs`. | Read the line that says `FAILED`. |

## How it works, in one picture

```mermaid
flowchart LR
  A[Your sheet] --> B[Compare each row<br/>with its Audio ID]
  B --> C[Show the count<br/>and ask]
  C -->|OK| D[Timbre 3 speaks<br/>one row]
  D --> E[Save the MP3<br/>in Drive]
  E --> F[Write the link<br/>beside the row]
  F -->|next row| D
```

1. **Your sheet** is read the way it looks on screen.
2. **Compare each row** finds the rows whose words, language or voice are new.
3. **Show the count and ask** lets you stop before anything is sent.
4. **Timbre 3 speaks** one row at a time, because a key takes one request at a time.
5. **Save the MP3** puts the file in your Drive folder.
6. **Write the link** happens before the next row starts, so a stopped run loses nothing that is finished.

## For developers: how the code works

`Code.gs` is the only copy of the logic. `speak_sheet.py` loads `pretend_google.js` and then the same `Code.gs` into QuickJS, a small JavaScript engine that installs with pip. So the tests and the CSV runner use the exact text you paste into Google.

- **Default voice, speed and limits:** `SETTINGS`, at the top of `Code.gs`. Timbre's own limits are the constants below it.
- **Another audio format:** change `AUDIO` in `Code.gs`, the type and file ending in `save_()`, and `silent_mp3()` in `dry_run.py`. `mp3_seconds()` in `speak_sheet.py` only prints the length.
- **The API:** `request_()` posts each part to the Timbre 3 REST endpoint in `API_URL`, with the key in the `X-API-Key-ID` header.

### Why a menu script

| Route | Good | Why it is, or isn't, the main route |
|---|---|---|
| **Menu in a sheet-bound script** (used here) | Nothing to install. Runs as the person who clicks. | It can show dialogs, use Drive, and keep a key per user. A run may take 6 minutes. |
| Custom function, `=SPEAK(A2)` | Feels like a formula | It must return within 30 seconds, can't use Drive, and reads only the sheet owner's user properties. Sheets decides when to recalculate, so it also decides when you spend. |
| Python with the Sheets API | Familiar, no 6-minute limit | The reader needs a Google Cloud project, a consent screen and a `credentials.json`. A service account has no Drive storage of its own. |

### The parts

| Part | What it does |
|---|---|
| `readTable_()`, `audioId_()` | Finds columns by heading, reads display values, and gives each row a hash of model, format, speed, voice, language and text. |
| `problem_()` | Why a row is skipped: a broken formula, an unknown name or tag, nothing to say, or too long. |
| `plan_()`, `describe_()` | Sorts rows into send, copy, skip, later, done and empty. No side effects, so counting and sending use the same numbers. |
| `makeAudio()`, `run_()` | Question, lock, second read, then one row at a time. |
| `speak_()`, `split_()`, `request_()` | Splits text over 2,048 characters after a sentence, calls Timbre, joins the MP3 parts. Retries 429, 5xx and empty audio, never a request that got no answer. |
| `place_()`, `finish_()`, `retire_()` | Finds the row again, writes its cells, and bins audio no cell uses. |
| `folder_()`, `save_()` | Drive, through the advanced Drive service with the `drive.file` scope. |
| `PretendGoogle` in `speak_sheet.py` | Requests, files, clock and dialogs for the pretend Google. |
| `add_earlier_results()` in `speak_sheet.py` | Matches a new CSV with the audio already in `--out`, so those rows are not sent again. |
| [dry_run.py](dry_run.py) | Swaps `requests.post` for a fake that returns a silent MP3, and prints the character count. |

Functions that end in `_` are private: Google hides them from the Run list and from `google.script.run`.

### The lock comes after the question

Google drops locks while an alert is open. So `makeAudio()` asks first, then locks, then reads the sheet again. Only rows that were in the question are sent:

```javascript
const plan = plan_(readTable_(sheet)); // read again: the sheet may have changed while the question was open
const queue = plan.send.filter(row => approved[row.id]);
```

If two people press **OK** one after the other, the second finds every row done.

### IDs follow the words, not the row number

A saved `Audio ID` that equals the fresh hash means "done", wherever the row is now. The code starts with a letter, because Sheets would read `12e45678` as a number. `retire_()` checks every tab before it bins a file, so a copied tab keeps its audio.

### Permissions are kept small

`DriveApp.createFile` needs the full `drive` scope, which covers every file the person has. This script uses the advanced service with `drive.file`, which covers only files it made. Google's page for that service names no scope, so this pairing is still to be confirmed with a real account. `spreadsheets.currentonly` covers this sheet only, and `urlFetchWhitelist` limits requests to `api.vachana.ai`.

### Speed and size

The sample's 7 rows took 14 seconds. A row of 2,171 characters was sent as two requests and took 12 seconds for 128 seconds of audio. `timeNeeded_()` allows far more than that before it starts a row. The format is 24 kHz, 64 kbit/s MP3, about 0.5 MB a minute.

### Run the checks

**Windows:**

```powershell
python check_script.py
```

**Mac:**

```bash
python3 check_script.py
```

**You should see** `ok` on each line, then `All checks passed.` To see that a check works, break something in `Code.gs` and run it again.

### Command-line options

These are for `speak_sheet.py`. `count` sends nothing, and `speak` makes the audio.

| Option | Default | Meaning |
|---|---|---|
| `--sheet` | `sample_sheet.csv` | The CSV file, with a `Text` column |
| `--out` | `out` | Where to save `sheet.csv` and the `audio` folder. Use one folder for each sheet. |
| `--yes` | off | Don't ask before sending |

Defaults are found next to the script, so it runs from any folder.

## What Google allows

> **Checked on 30 Dec 2026** in Google's own guides. Google can change these at any time, so open the links before you rely on them.

| Limit or rule | Free account | Company account | Where |
|---|---|---|---|
| Longest run | 6 minutes | 6 minutes | [Quotas](https://developers.google.com/apps-script/guides/services/quotas) |
| Requests to outside services a day | 20,000 | 100,000 | [Quotas](https://developers.google.com/apps-script/guides/services/quotas) |
| User properties belong to one user and one script | Yes | Yes | [Properties](https://developers.google.com/apps-script/reference/properties/properties-service) |
| Editors can change a sheet's script, viewers can't | Yes | Yes | [Bound scripts](https://developers.google.com/apps-script/guides/bound) |
| Locks are lost while an alert is open | Yes | Yes | [Ui](https://developers.google.com/apps-script/reference/base/ui) |
| A custom function must finish in 30 seconds | Yes | Yes | [Custom functions](https://developers.google.com/apps-script/guides/sheets/functions) |

Inside one company, a script made there needs no verification by Google ([rules](https://developers.google.com/apps-script/guides/client-verification)). Gnani's own limits are 2,048 characters and one request a second ([limits](https://docs.gnani.ai/api/TTS/limits)).

> **Last tested:** 30 Dec 2026 with `timbre-v3.0`, Python 3.14. Tested live: `Code.gs` making the sample and one long row through `speak_sheet.py`, with the words checked by Gnani's speech-to-text. Not tested: a real Google Sheet, Google Drive and the permission screens.

## Next steps

Other Gnani cookbooks that build on this one:

- **[Product catalogue audio for online stores](../038-catalogue-audio)**, for translating each product before it is spoken
- **[n8n speech to text: voice notes into a sheet](../069-n8n-voice-notes)**, for the other direction, from sound to rows
- **[Outbound campaign from a CSV](../070-csv-call-campaign)**, for calling a list of people with messages like these

## Common questions

- **Can Google Sheets do text to speech?** Not by itself. This script adds a menu that sends each row to Gnani Timbre 3 and puts a link to the MP3 beside it. The audio uses your Gnani credits.
- **Do I need Python?** No. Everything happens in the sheet. Python is only for an optional test.
- **Will it send the whole sheet every time?** No. Only new and changed rows are sent, and you see the count first.
- **Can I use a formula like `=SPEAK(A2)`?** Not with this script. Sheets decides when formulas run, so you could not control what is sent.
- **Does it work in Excel?** Not inside Excel. Save the file as CSV UTF-8 and use [the Python version](#make-audio-without-a-google-account).
- **Can I make the audio by itself when a cell changes?** Not by design. A run always starts from the menu, so no edit uses your credits by surprise.

<details>
<summary><strong>Full script</strong> (the whole of speak_sheet.py, for reading on the web; the sheet's own program is <a href="Code.gs">Code.gs</a>)</summary>

```python speak_sheet.py
"""Run Code.gs, the Google Sheets text to speech script, on a CSV file on this computer. No Google account needed.

See what would be sent, without sending anything:
    python3 speak_sheet.py count
Make the audio for real (Gnani Timbre 3 speaks, a pretend Google Drive saves the files in out/audio):
    python3 speak_sheet.py speak --sheet sample_sheet.csv --out out

This file has no text to speech logic of its own. It starts a small JavaScript engine, loads pretend_google.js and
then Code.gs exactly as you paste it into Google, so there is one copy of the logic to look after.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import io
import json
import os
import re
import time
from pathlib import Path

# Default files live next to this script, so it works from any folder.
HERE = Path(__file__).resolve().parent
LINK_RE = re.compile(r"https://drive\.google\.com/file/d/(local-\w+)/view")
WRITTEN = ("Voice status", "Audio link", "Audio ID")
RUN_LIMIT = 360  # Google ends a script after 6 minutes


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


# --- keep-edits:start ---
def save_text(path: Path, text: str, newline: str | None = None, encoding: str = "utf-8") -> None:
    """Write a file that people may edit by hand. If someone changed it since this program wrote it, their version is
    first kept under a new name. .written.json, in the same folder, remembers a fingerprint of what was written."""
    import datetime
    import hashlib

    record = path.parent / ".written.json"
    written = json.loads(record.read_text(encoding="utf-8")) if record.exists() else {}
    old = path.read_bytes() if path.exists() else b""
    same = old.replace(b"\r\n", b"\n") == text.encode(encoding).replace(b"\r\n", b"\n")
    if old and not same and hashlib.sha256(old).hexdigest() != written.get(path.name):
        stamp, n = f"{datetime.datetime.now():%Y%m%d-%H%M%S}", 1
        kept = path.with_name(f"{path.stem}_{stamp}{path.suffix}")
        while kept.exists():
            n += 1
            kept = path.with_name(f"{path.stem}_{stamp}_{n}{path.suffix}")
        kept.write_bytes(old)
        print(f"Note: {path.name} was edited after the last run, so that version is kept as {kept.name}.")
    path.write_text(text, encoding=encoding, newline=newline)
    written[path.name] = hashlib.sha256(path.read_bytes()).hexdigest()
    record.write_text(json.dumps(written, indent=2) + "\n", encoding="utf-8")
# --- keep-edits:end ---


def run(main) -> None:
    """Run main(). A failure prints one clear line instead of a traceback."""
    import sys

    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    try:
        main()
    except UnicodeDecodeError:
        sys.exit("Error: The sheet file is not UTF-8 text. Download it again from Google Sheets as a CSV.")
    except FileNotFoundError as err:
        sys.exit(f"Error: File not found: {err.filename}")
    except (ValueError, OSError) as err:
        sys.exit(f"Error: {err}")
    except KeyboardInterrupt:
        sys.exit("Stopped.")


def mp3_seconds(data: bytes) -> float:
    """Length of an MP3 made of plain frames, as Timbre sends it."""
    rates = {0b11: (44100, 48000, 32000), 0b10: (22050, 24000, 16000)}
    kbps = {0b11: (0, 32, 40, 48, 56, 64, 80, 96, 112, 128, 160, 192, 224, 256, 320),
            0b10: (0, 8, 16, 24, 32, 40, 48, 56, 64, 80, 96, 112, 128, 144, 160)}
    at, seconds = 0, 0.0
    while at + 4 <= len(data):
        version, layer = data[at + 1] >> 3 & 3, data[at + 1] >> 1 & 3
        bitrate, rate, pad = data[at + 2] >> 4, data[at + 2] >> 2 & 3, data[at + 2] >> 1 & 1
        if data[at] != 0xFF or data[at + 1] < 0xE0 or version not in rates or layer != 1 or bitrate in (0, 15) or rate == 3:
            at += 1  # not the start of a frame
            continue
        samples = 1152 if version == 3 else 576
        at += samples // 8 * kbps[version][bitrate] * 1000 // rates[version][rate] + pad
        seconds += samples / rates[version][rate]
    return seconds


class PretendGoogle:
    """The Python side of pretend_google.js: requests, files, the clock and the questions the script asks."""

    def __init__(self, cells: list[list[str]], out: Path, name: str = "Sheet", ask=None, quiet: bool = False):
        try:
            import quickjs
        except ImportError:
            raise ValueError("The JavaScript engine is missing. Run: python -m pip install -r requirements.txt") from None

        self.out, self.name, self.ask, self.quiet = out, name, ask, quiet
        self.save_csv = lambda cells: None
        self.notes = out / ".files.json"  # which file has which ID, so a later run knows them
        self.files: dict[str, str] = json.loads(self.notes.read_text(encoding="utf-8")) if self.notes.exists() else {}
        self.files = {i: name for i, name in self.files.items() if (out / name).exists()}
        self.clock_skip = 0.0  # tests move the clock instead of waiting
        self.started = time.time()
        self.interrupted = self.declined = False
        self.js = quickjs.Context()
        self.js.set_max_stack_size(8 * 1024 * 1024)
        self.js.add_callable("host", self.host)
        self.js.eval((HERE / "pretend_google.js").read_text(encoding="utf-8"))
        self.js.eval((HERE / "Code.gs").read_text(encoding="utf-8"))
        self.eval(f"world.files = {json.dumps({i: {'id': i, 'trashed': False} for i in self.files})}")
        cells = [[self.from_local(cell) for cell in row] for row in cells]
        tab = {"cells": cells, "maxColumns": max(26, *(len(row) for row in cells))}
        self.eval(f"world.tabs = [{json.dumps(tab)}]")

    def eval(self, code: str):
        """Run some JavaScript and return its value."""
        value = self.js.eval(f"JSON.stringify(({code}))")
        return None if value is None else json.loads(value)

    def choose(self, function: str) -> None:
        """Pick a menu item. The clock for Google's 6 minutes starts here."""
        self.started = self.now()
        self.js.eval("world.stopped = false")
        try:
            self.js.eval(f"{function}()")
        except Exception:
            if not self.eval("world.stopped"):
                raise
            if self.interrupted:
                raise KeyboardInterrupt from None
            self.on_say("Google would have ended the script here, after 6 minutes. Run it again to go on.")

    def host(self, name: str, args: str) -> str:
        try:
            return json.dumps({"value": getattr(self, "on_" + name)(*json.loads(args))})
        except (RuntimeError, ValueError, OSError) as err:  # handed over as a JavaScript error, so Code.gs can catch it
            return json.dumps({"error": str(err)})
        except KeyboardInterrupt:  # Ctrl+C ends the script at once, like Google's time limit
            self.interrupted = True
            return json.dumps({"error": "stopped"})

    def now(self) -> float:
        return time.time() + self.clock_skip

    def on_now(self) -> int:
        return int(self.now() * 1000)

    def on_outOfTime(self) -> bool:
        return self.interrupted or self.now() - self.started > RUN_LIMIT

    def on_sleep(self, ms: int) -> None:
        if os.getenv("TIMBRE_DRY_RUN"):
            self.clock_skip += ms / 1000
        else:
            time.sleep(ms / 1000)

    def on_digest(self, text: str) -> list[int]:
        # A test run gives other IDs, so its silent files can never pass as finished audio in a real run.
        if os.getenv("TIMBRE_DRY_RUN"):
            text = "test run " + text
        return [b - 256 if b > 127 else b for b in hashlib.sha256(text.encode()).digest()]  # signed, like Google's

    def on_fetch(self, url: str, headers: dict, payload: str, timeout: int) -> dict:
        import requests

        try:
            answer = requests.post(url, headers={**headers, "Content-Type": "application/json"}, json=json.loads(payload),
                                   timeout=timeout)
        except requests.RequestException as err:
            raise RuntimeError(f"No answer: {type(err).__name__}") from None
        ok = answer.status_code == 200
        return {"code": answer.status_code, "text": "" if ok else answer.text,
                "bytes": [b - 256 if b > 127 else b for b in answer.content] if ok else []}

    def on_driveSave(self, name: str, data: list[int] | None) -> str:
        if data is None:
            return "folder"
        content = bytes(b & 255 for b in data)
        file_id = "local-" + hashlib.sha256(name.encode() + content).hexdigest()[:12]
        self.out.mkdir(parents=True, exist_ok=True)
        (self.out / name).write_bytes(content)
        self.files[file_id] = name
        self.notes.write_text(json.dumps(self.files, ensure_ascii=False, indent=2), encoding="utf-8")
        if not self.quiet:
            print(f"  {mp3_seconds(content):5.1f}s  {name}")
        return file_id

    def on_driveTrash(self, file_id: str) -> None:
        old = self.out.parent / "old_audio"
        old.mkdir(exist_ok=True)
        name = self.files.pop(file_id)
        (self.out / name).replace(old / name)
        self.notes.write_text(json.dumps(self.files, ensure_ascii=False, indent=2), encoding="utf-8")

    def on_saveSheet(self, cells: list) -> None:
        self.save_csv(cells)

    def on_bookName(self) -> str:
        return self.name

    def to_local(self, cell: str) -> str:
        """https://drive.google.com/file/d/local-1a2b/view -> audio/name-of-the-file.mp3"""
        found = LINK_RE.fullmatch(cell)
        return f"{self.out.name}/{self.files[found[1]]}" if found and found[1] in self.files else cell

    def from_local(self, cell: str) -> str:
        file_id = next((i for i, name in self.files.items() if cell == f"{self.out.name}/{name}"), None)
        return f"https://drive.google.com/file/d/{file_id}/view" if file_id else cell

    def on_say(self, message: str) -> None:
        if not self.quiet:
            print(message)

    def on_dialog(self, title: str, message: str, buttons: str) -> str:
        self.declined = False
        if not self.quiet and title != "Gnani voice":  # that title is an error, and main() prints those
            print(f"[{title}]\n{message}")
        if buttons != "OK_CANCEL" or self.ask is None:
            return "OK"
        self.declined = not self.ask()
        return "CANCEL" if self.declined else "OK"


def read_csv(path: Path) -> list[list[str]]:
    if path.is_dir():
        raise ValueError(f"{path} is a folder. After --sheet, give the name of a .csv file.")
    if path.suffix.lower() in (".xlsx", ".xls", ".ods", ".numbers"):
        raise ValueError(f"{path.name} is a spreadsheet file. Save it as CSV UTF-8 first.")
    with path.open(encoding="utf-8-sig", newline="") as f:
        first = f.readline()
        f.seek(0)
        cells = list(csv.reader(f, delimiter=max(",;\t", key=first.count)))  # Excel writes ; in some countries
    if not cells:
        raise ValueError(f"{path.name} is empty.")
    return cells


def add_earlier_results(cells: list[list[str]], earlier: list[list[str]], audio: Path) -> list[list[str]]:
    """Give rows the audio an earlier run made for the same words, language and voice, wherever they are now.

    A sheet downloaded from Google has links to Drive. Those files are not on this computer, so such a row
    gets the audio of an earlier run here, or else counts as a new row.
    """
    def named(header: list[str], row: list[str]) -> dict[str, str]:
        return dict(zip([h.strip().lower() for h in header], [cell.strip() for cell in row]))

    def row_key(values: dict[str, str]) -> tuple:
        return tuple(values.get(name, "") for name in ("text", "language", "voice"))

    def result_of(values: dict[str, str]) -> list[str] | None:
        found = [values.get(name.lower(), "") for name in WRITTEN]
        return found if found[1] and (audio.parent / found[1]).is_file() else None

    made = {row_key(values): found for values in (named(earlier[0], row) for row in earlier[1:]) if (found := result_of(values))}
    header = cells[0] + [""] * (max(map(len, cells)) - len(cells[0]))
    header += [name for name in WRITTEN if name.lower() not in [h.strip().lower() for h in header]]
    at = [[h.strip().lower() for h in header].index(name.lower()) for name in WRITTEN]
    rows, elsewhere = [header], 0
    for row in cells[1:]:
        row = row + [""] * (len(header) - len(row))
        values = named(header, row)
        result = result_of(values) or made.get(row_key(values))
        elsewhere += bool(values["audio link"] and not result)
        for i, value in zip(at, result or ("", "", "")):
            row[i] = value
        rows.append(row)
    if elsewhere:
        print(f"Note: the audio of {elsewhere} row(s) is not on this computer, so they count as new rows.")
    return rows


def ask_in_terminal() -> bool:
    try:
        return input("Type yes and press Enter to go on: ").strip().lower() in ("y", "yes")
    except EOFError:
        raise ValueError("Nobody answered the question, so nothing was sent. Add --yes to answer it in advance.") from None


def stop_on_error(google: PretendGoogle) -> None:
    """Code.gs shows its errors in a box titled "Gnani voice". Here they end the program with that message."""
    errors = [d for d in google.eval("world.dialogs") if d.startswith("Gnani voice\n")]
    if errors:
        raise ValueError(errors[-1].split("\n", 1)[1])


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("command", choices=("count", "speak"), help="count sends nothing; speak makes the audio")
    parser.add_argument("--sheet", type=Path, default=HERE / "sample_sheet.csv", help="a CSV with a Text column")
    parser.add_argument("--out", type=Path, default=HERE / "out", help="where to save sheet.csv and the audio folder")
    parser.add_argument("--yes", action="store_true", help="don't ask before sending")
    args = parser.parse_args()
    load_key()

    if args.out.is_file():
        raise ValueError(f"--out must be a folder, but {args.out} is a file. Choose another name.")
    result = args.out / "sheet.csv"
    cells = read_csv(args.sheet)
    own_result = result.exists() and args.sheet.resolve() == result.resolve()
    cells = add_earlier_results(cells, read_csv(result) if result.exists() else [[]], args.out / "audio")
    test = bool(os.getenv("TIMBRE_DRY_RUN"))
    google = PretendGoogle(cells, args.out / "audio", args.sheet.stem, None if args.yes or test else ask_in_terminal)
    if args.command == "count":
        google.choose("countCharacters")
        stop_on_error(google)
        return

    key = os.getenv("GNANI_API_KEY", "").strip().strip("\"'").strip()
    if not key:
        raise ValueError("Set GNANI_API_KEY in your environment or in a .env file.")
    if not re.fullmatch(r"vach_\S+", key):
        raise ValueError("GNANI_API_KEY should start with vach_ and have no spaces or extra characters.")
    google.js.eval(f"saveKey({json.dumps(key)})")

    def save_csv(rows: list[list[str]]) -> None:
        nonlocal own_result
        args.out.mkdir(parents=True, exist_ok=True)
        text = io.StringIO(newline="")
        csv.writer(text).writerows([google.to_local(cell) for cell in row] for row in rows)
        if own_result:  # this file was the input, so there is no edited version to keep
            result.write_text(text.getvalue(), encoding="utf-8-sig", newline="")
        else:
            save_text(result, text.getvalue(), newline="", encoding="utf-8-sig")  # utf-8-sig makes Excel show Hindi correctly

    google.save_csv = save_csv
    google.choose("makeAudio")
    stop_on_error(google)
    if google.declined:
        print("Nothing was sent.")
        return
    if result.exists():
        in_use = result.read_text(encoding="utf-8-sig")
        for file_id, name in list(google.files.items()):
            if name not in in_use:  # audio of an earlier run that no row uses any more
                google.on_driveTrash(file_id)
        print(f"Saved {result} and the audio in {args.out / 'audio'}")


if __name__ == "__main__":
    run(main)
```

</details>
