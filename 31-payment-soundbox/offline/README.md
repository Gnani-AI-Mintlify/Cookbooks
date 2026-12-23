# Payment soundbox for small shops: offline

> **Reading this in VS Code, Notepad or TextEdit?** You're looking at the raw text, full of symbols like `#`, `**`, `|` and `` ``` ``. In **VS Code**, press **Ctrl + Shift + V** (Mac: **Cmd + Shift + V**) to see the formatted page, with real headings, bold text, tables and clickable links. On GitHub the page is formatted automatically.

Have a shop's speaker say each UPI payment out loud, like "यूपीआई से बारह हज़ार पचास रुपये प्राप्त हुए", with no internet at the counter and no cost per payment.

> **Hear the result first:** open [sample.mp3](sample.mp3). It is 29 seconds: eight payments, ₹20, ₹1,499, ₹250, ₹500, ₹12,050.50, ₹1, ₹0.75 and ₹1,00,000. ₹20 and ₹500 are stored as whole sentences; the other six are joined from stored phrases.

This is the **offline** version: it makes everything once, then never needs the internet again. Not sure that's right for your shop? The [overview](../README.md) compares it with the [online version](../online).

| | |
|---|---|
| **Time needed** | About 20 minutes the first time, most of it waiting for the clips to be made |
| **Cost** | About ₹15.70, once, to make the clips (8,716 characters). After that, every announcement is free. The test in [Step 4](#step-4-test-it-for-free) is free too. |
| **Difficulty** | Beginner, no coding needed |
| **Language of the sample** | Hindi, written in Hindi script (देवनागरी). See [Which languages does this work with?](#which-languages-does-this-work-with) |
| **What else you need** | Internet only once, to make the clips. Putting them in a real speaker or app needs a developer ([how](#put-it-in-a-soundbox)). |

## Contents

1. [What this does, in plain words](#what-this-does-in-plain-words)
2. [Which languages does this work with?](#which-languages-does-this-work-with)
3. [What's in this folder](#whats-in-this-folder)
4. [Before you start (one time only)](#before-you-start-one-time-only)
5. [How to copy the commands in this guide](#how-to-copy-the-commands-in-this-guide)
6. [Run it, step by step](#run-it-step-by-step)
7. [Make it your own](#make-it-your-own)
8. [Put it in a soundbox](#put-it-in-a-soundbox)
9. [If something goes wrong](#if-something-goes-wrong)
10. [How it works, in one picture](#how-it-works-in-one-picture)
11. [For developers: how the code works](#for-developers-how-the-code-works)
12. [Cost](#cost)
13. [Next steps](#next-steps)

## What this does, in plain words

A **soundbox** is the small speaker next to a shop's QR code that says out loud how much a customer just paid by UPI. The shopkeeper hears the amount without looking at a phone, and knows the payment really went through.

The sample shop is Gupta Kirana Store in Lucknow (a made-up shop). Its soundbox can't count on the internet: the connection drops, and the speaker has to talk at once. So this version **makes everything the soundbox could ever say, once**, and then builds each announcement from what it already has.

**You give it two small files:**

| File | What's in it | Example |
|---|---|---|
| **The shop's settings** ([shop.json](shop.json)) | The voice, the language, the words around the amount, and the shop's most common amounts. | `"common": [10, 20, 50, 100, 200, 500]` |
| **Some payments** ([payments.json](payments.json)) | A list of amounts to announce. Only for trying it out: a real soundbox gets the amount from the payment. | `{"id": "p5", "amount": 12050.50}` |

**It works in two parts:**

| Part | What happens | Costs |
|---|---|---|
| 1. **Make the clips** (`prerender`) | Sends every short **phrase** the soundbox could need to Gnani's text-to-speech service (called **Timbre 3**), once: "बारह हज़ार", "दो सौ", "पचास रुपये प्राप्त हुए।" and so on, 509 in all. It also makes a **whole sentence** for each of the shop's common amounts. Each result is saved as a short audio file, called a **clip**. | About ₹15.70, once |
| 2. **Announce a payment** (`announce`) | For a common amount, plays its whole sentence. For any other amount, joins the right phrases. It never contacts Gnani. | Free |

**Why phrases, not single words?** A word recorded on its own is spoken like a whole sentence, so a string of them sounds choppy. A phrase like "पचास रुपये प्राप्त हुए।" is spoken the way it sounds at the end of a real announcement. ₹12,050.50 is joined from just four clips, at the places a person would pause anyway:

यूपीआई से · बारह हज़ार · पचास रुपये और · पचास पैसे प्राप्त हुए।

**Why whole sentences for common amounts?** A whole sentence sounds best of all, and at a kirana counter a few amounts (₹10, ₹20, ₹50) come up all day.

**You get:**

| You get | What it is |
|---|---|
| **515 clips** (`clips/`) | Every phrase, plus the common amounts' sentences, trimmed and set to the same loudness. 18.7 MB in all. |
| **A manifest** (`manifest.json`) | A list of every clip, the words in it and how long it is. |
| **One announcement per payment** (`announcements/`) | A sound file for each payment, like `p5.wav`. |

It can announce any amount from 1 paisa to ₹99,99,999.99.

## Which languages does this work with?

The phrases are built by the program from Hindi number words, and the words around the amount come from [shop.json](shop.json):

| Set `language` in [shop.json](shop.json) to | Number words | Write the words around the amount in | What to expect |
|---|---|---|---|
| `hi-IN` | Hindi, built in | **Hindi, in Hindi script**, like `प्राप्त हुए।` | **Recommended.** This is what the sample uses and what was tested. |
| Anything else, like `ta-IN` or `en-IN` | None yet | | The program stops with `Add number words for ta-IN to NUMBERS first.` before anything is charged. A developer can add them ([how](#add-another-language)). **Not tested.** |

**Why is the sample in Hindi?** Most small shops in North India hear their payments in Hindi, and Timbre 3 is built for Indian languages. Hindi also has its own word for every number from 1 to 99 (पच्चीस is not "twenty-five" built from parts), so the program needs a phrase for each of them.

**Why Hindi script and not English letters?** The voice reads exactly what you write. When Hindi is written in Hindi script (देवनागरी), every letter tells the voice exactly how the word should sound. The same words typed in English letters ("prapt hue") can be read in more than one way, so the voice may guess wrong. **Hindi typed in English letters is not recommended, and not tested.** That is also why "UPI" is written `यूपीआई`.

> **Tip: typing in Hindi script without a Hindi keyboard.** Use [Google Input Tools](https://www.google.com/inputtools/try/) or the Hindi keyboard built into Windows, Mac or your phone. You type `prapt` in English letters and it turns into `प्राप्त` as you go. Paste the result into [shop.json](shop.json).

## What's in this folder

| File | What it is | Do you need to change it? |
|---|---|---|
| [make_soundbox.py](make_soundbox.py) | **The program itself.** You run this. It also holds the Hindi number words. | No, unless you add a language ([how](#add-another-language)) |
| [dry_run.py](dry_run.py) | **The free tester.** Runs the program against a pretend Gnani service, so nothing is charged ([Step 4](#step-4-test-it-for-free)). | No |
| [shop.json](shop.json) | **The shop's settings:** the voice, the language, the words around the amount and the common amounts. | **Yes**, to change the voice, the words or the common amounts ([how](#change-what-the-soundbox-says)) |
| [payments.json](payments.json) | **Eight sample payments**, from ₹0.75 to ₹1,00,000. | **Yes**, to try your own amounts ([how](#announce-your-own-amounts)) |
| [.env.example](.env.example) | **A template for your private API key.** You copy it to a file called `.env`. | **Yes, once** ([Step 3](#step-3-add-your-api-key)) |
| [requirements.txt](requirements.txt) | The list of Python add-ons this program needs. | No |
| [sample.mp3](sample.mp3) | What the announcements sound like, so you know what to expect. | No |
| `out/` | Appears after your first run. Your clips, manifest and announcements are saved here. | No |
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

- **Windows:** open this folder (`offline`, inside `31-payment-soundbox`) in File Explorer. Click the address bar at the top, type `powershell` and press **Enter**. A blue or black window opens, already inside this folder.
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

This runs the whole program against a pretend version of Gnani's service. **Nothing is sent and nothing is charged.** It tells you how many characters a real run would bill.

**Where to type this:** in the same terminal, with the line starting `(.venv)`. If you closed the window, open a new terminal in this folder ([how](#3-a-terminal-open-in-this-folder)) and run [Step 1b](#step-1-make-a-private-python-space) first.

**4a. Test making the clips:**

**Windows:**

```powershell
python dry_run.py make_soundbox.py prerender --out out/test_soundbox
```

**Mac:**

```bash
python3 dry_run.py make_soundbox.py prerender --out out/test_soundbox
```

**You should see** how many clips it will make, then one line per clip with its length and its words, then a summary:

```text
Making 515 clip(s), about 8566 characters. This takes about 9 minute(s).
  before       0.72s  यूपीआई से
  L1           0.48s  एक लाख
  T1           0.64s  एक हज़ार
  ...
  whole_50000  2.88s  यूपीआई से पाँच सौ रुपये प्राप्त हुए।
Saved 515 clips (20.9 MB) and manifest.json to out\test_soundbox. Made 515, kept 0 unchanged, made 0 again. Billable characters: 8566
[dry run] 515 request(s), 8566 billable characters
```

(On a Mac the folder is shown as `out/test_soundbox`.) The test is quick, because nothing goes over the internet; it only says "9 minutes" for the real run.

**4b. Test the announcements** from those test clips:

**Windows:**

```powershell
python dry_run.py make_soundbox.py announce --out out/test_soundbox
```

**Mac:**

```bash
python3 dry_run.py make_soundbox.py announce --out out/test_soundbox
```

**You should see** one line per payment: its id, the amount, whether it was a stored `whole` sentence or `stitched` from phrases, how long it is, and what it says:

```text
  p1              ₹20.00  whole      2.6s  यूपीआई से बीस रुपये प्राप्त हुए।
  p2           ₹1,499.00  stitched   4.3s  यूपीआई से एक हज़ार चार सौ निन्यानवे रुपये प्राप्त हुए।
  ...
  p8        ₹1,00,000.00  stitched   2.9s  यूपीआई से एक लाख रुपये प्राप्त हुए।
Saved 8 announcement(s) to out\test_soundbox\announcements: 2 whole, 6 stitched. No requests sent, nothing billed.
[dry run] 0 request(s), 0 billable characters
```

The clips and announcements in `out/test_soundbox` are just beeps, because nothing was really sent. That's expected. The words on each line are the real check: they show exactly what the soundbox will say.

### Step 5: Make the clips for real

**Where to type this:** in the same terminal window as Steps 1 to 4. Check the line still starts with `(.venv)`. If you closed the window, open a new terminal in this folder ([how](#3-a-terminal-open-in-this-folder)) and run [Step 1b](#step-1-make-a-private-python-space) first.

**Windows:**

```powershell
python make_soundbox.py prerender
```

**Mac:**

```bash
python3 make_soundbox.py prerender
```

This takes about 10 minutes and costs about ₹15.70. It sends about one clip a second, because Gnani takes up to 60 requests a minute. **You should see:**

```text
Making 515 clip(s), about 8566 characters. This takes about 9 minute(s).
  before       0.85s  यूपीआई से
  L1           0.88s  एक लाख
  T1           0.77s  एक हज़ार
  H1           0.54s  एक सौ
  R1           1.17s  एक रुपये प्राप्त हुए।
  ...
  T15          0.89s  पंद्रह हज़ार   (said twice; made again)
  ...
  T24          0.92s  चौबीस हज़ार   (said twice again; kept the first)
  ...
  whole_20000  2.18s  यूपीआई से दो सौ रुपये प्राप्त हुए।
  whole_50000  2.46s  यूपीआई से पाँच सौ रुपये प्राप्त हुए।
Saved 515 clips (18.7 MB) and manifest.json to ...\31-payment-soundbox\offline\out\soundbox. Made 515, kept 0 unchanged, made 14 again. Billable characters: 8716
```

**`(said twice; made again)` is normal.** A short request sometimes comes back with its words said twice. The program notices, makes that clip once more, and keeps the clean one. In the run above it happened to 14 of the 515 clips, on different ones each run. If a clip comes back said twice a second time, the program keeps the first copy and says `kept the first`: listen to those clips once.

**If it stops part-way** (for example `Could not reach the Timbre API`, after a few tries), just run the same command again. Every finished clip is saved as it's made, so it carries on where it stopped and doesn't pay twice.

**You only do this once.** If you run `prerender` again, clips whose words haven't changed are kept, and only new or changed ones are paid for.

### Step 6: Announce the sample payments

This is free, needs no internet, and takes a second:

**Windows:**

```powershell
python make_soundbox.py announce
```

**Mac:**

```bash
python3 make_soundbox.py announce
```

**You should see:**

```text
p1              ₹20.00  whole      1.9s  यूपीआई से बीस रुपये प्राप्त हुए।
  p2           ₹1,499.00  stitched   4.0s  यूपीआई से एक हज़ार चार सौ निन्यानवे रुपये प्राप्त हुए।
  p3             ₹250.00  stitched   2.8s  यूपीआई से दो सौ पचास रुपये प्राप्त हुए।
  p4             ₹500.00  whole      2.5s  यूपीआई से पाँच सौ रुपये प्राप्त हुए।
  p5          ₹12,050.50  stitched   4.1s  यूपीआई से बारह हज़ार पचास रुपये और पचास पैसे प्राप्त हुए।
  p6               ₹1.00  stitched   2.5s  यूपीआई से एक रुपया प्राप्त हुआ।
  p7               ₹0.75  stitched   2.4s  यूपीआई से पचहत्तर पैसे प्राप्त हुए।
  p8        ₹1,00,000.00  stitched   3.0s  यूपीआई से एक लाख रुपये प्राप्त हुए।
Saved 8 announcement(s) to ...\31-payment-soundbox\offline\out\soundbox\announcements: 2 whole, 6 stitched. No requests sent, nothing billed.
```

### Step 7: Listen to your result

Open the `out` folder inside this folder, then the `soundbox` folder. You'll find:

| File | What it is | What to do with it |
|---|---|---|
| **announcements** (folder) | One WAV file per payment, like `p5.wav`. | Double-click any of them to play it. They should sound like [sample.mp3](sample.mp3). |
| **clips** (folder) | The 515 clips, like `T12.wav` (बारह हज़ार), `R50.wav` (पचास रुपये प्राप्त हुए।) and `whole_2000.wav` (the ₹20 sentence). | Double-click any clip to hear it. Give the folder to whoever builds the soundbox. |
| **manifest.json** | The list of clips, the words in each, and their lengths. | Open it in Notepad or TextEdit to look at it. It goes with the `clips` folder. |

**Listen to a few stitched announcements before you use them.** The joins are where you'd hear a problem: a phrase that sounds too fast, too slow or oddly cut. If one clip sounds wrong, see [Make one clip again](#make-one-clip-again).

> If the Hindi text looks like strange symbols in Notepad, open the file in VS Code instead. The file itself is fine.

## Make it your own

### Announce your own amounts

**One amount:** put it after `--amount`, with no ₹ sign and no commas. Use a full stop for paise.

**Windows:**

```powershell
python make_soundbox.py announce --amount 1250.50
```

**Mac:**

```bash
python3 make_soundbox.py announce --amount 1250.50
```

This saves `out/soundbox/announcements/amount_1250_5.wav`. It's free, because it only uses the clips you already made.

**A list of amounts:** open [payments.json](payments.json) in any text editor (Notepad, TextEdit, VS Code) and change the amounts.

> **Save it as plain text, UTF-8.** Notepad and VS Code do this by default. **In TextEdit (Mac), first choose Format > Make Plain Text**, or the program can't read the file.

Each payment has these fields:

| Field | What it means | Rules |
|---|---|---|
| `id` | A short name for the payment, like `p1`. | Used as the file name, so give **each payment a different one**, with no spaces. |
| `amount` | The amount in rupees. | A plain number with **no quotes, no commas and no ₹ sign**, like `1250` or `99.50`. At most two digits after the full stop. From `0.01` to `9999999.99`. |
| `note` | A note to yourself, like what was bought. | Optional. Not spoken. |

#### A blank payments file

Copy this into [payments.json](payments.json) (replacing everything), then change the amounts:

```json
{
  "payments": [
    {"id": "p1", "amount": 40},
    {"id": "p2", "amount": 365.75},
    {"id": "p3", "amount": 2000}
  ]
}
```

To add a payment, copy one `{ ... }` line, put a comma after the previous one, and change the values. **A missing comma is the most common mistake.** There is no comma after the last payment.

Then run [Step 6](#step-6-announce-the-sample-payments) again.

### Change what the soundbox says

Open [shop.json](shop.json) and change the settings:

| Setting | What it means | Rules |
|---|---|---|
| `shop` | Your shop's name. | Optional. Not spoken. |
| `voice` | The soundbox's voice. | One of [the 13 voices](#the-13-voices). Spelling and capital letters matter. |
| `language` | The language of the numbers and the words. | `hi-IN`. See [Which languages does this work with?](#which-languages-does-this-work-with) |
| `say` | The words around the amount, explained below. | All seven are needed. Use `""` (two quote marks with nothing between) to leave out the ones marked optional. |
| `common` | Amounts to store as whole sentences, so they sound their best. | Plain numbers, like `[10, 20, 50, 100, 200, 500]`. Use `[]` for none. Each costs about ₹0.07. |

#### The words in `say`, explained

The left side is exactly what's in [shop.json](shop.json). The right side (after `->`) is an explanation and is **not** part of the file.

```text
"say": {
  "before": "यूपीआई से",       -> said first. Optional
  "rupee": "रुपया",            -> after the amount, when it is exactly ₹1
  "rupees": "रुपये",           -> after any other amount
  "and": "और",                 -> between rupees and paise. Optional
  "paise": "पैसे",             -> after the paise. Optional
  "after": "प्राप्त हुए।",       -> said last
  "after_one": "प्राप्त हुआ।"    -> said last when the amount is exactly ₹1
}
```

These words are built into the phrases. For example, the clip for 50 at the end of an amount is `पचास` + `rupees` + `after`: "पचास रुपये प्राप्त हुए।".

**After any change to [shop.json](shop.json), run [Step 5](#step-5-make-the-clips-for-real) again.** Only the clips that changed are made and paid for. Adding one common amount costs about ₹0.07. Changing `after` or `rupees` changes about 205 clips (about ₹8 to ₹9); changing the voice makes everything again (about ₹15.70). Until you do, `announce` stops with `shop.json has changed since the clips were made`, so the soundbox never mixes old and new words.

#### Make one clip again

If one clip sounds wrong, delete its file from `out/soundbox/clips/` (for example `R67.wav` for "सड़सठ रुपये प्राप्त हुए।") and run [Step 5](#step-5-make-the-clips-for-real) again. Only that clip is made again, for a few paise. The clip names are explained in [Phrase clips](#phrase-clips).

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

You can listen to the voices in the Gnani docs at [docs.gnani.ai](https://docs.gnani.ai). A shop is noisy, so pick a clear voice. Try it with the [online version](../online) first: one announcement there costs about ₹0.07, while changing the voice here makes all 515 clips again.

### Add feelings with audio tags

You can put tags in angle brackets in the `say` words, for example `"after": "प्राप्त हुए। <excited> धन्यवाद!"`. The effect lasts until the next tag or the end of the clip. A tag in `after` or `rupees` is built into about 205 clips, so it costs about 3 to 10 characters more on each.

**Only these 13 tags work:**

| Kind | Tags |
|---|---|
| Laughter | `<giggle>` `<laugh>` |
| Breath | `<sigh>` `<exhales>` `<sniffles>` `<yawns>` `<coughs>` `<clears throat>` |
| Voice | `<whispers>` `<shouting>` `<excited>` |
| Pace | `<slow>` |
| Silence | `<pauses>` (about half a second) |

If you make a typo like `<exited>`, the program stops and tells you **before anything is charged**. Tags count as characters you pay for, angle brackets included.

### Add another language

This needs a developer. In [make_soundbox.py](make_soundbox.py), `NUMBERS` holds the Hindi words for 1 to 99, plus `hundred`, `thousand` and `lakh`. Add a new entry, such as `"mr-IN"`, with the same shape, then set `language` and the `say` words in [shop.json](shop.json) to that language. **Make a copy of the file first.** A new language costs about the same as Hindi to make. **Not tested.**

### Tips for an offline soundbox

- **Record phrases, not single words.** A single word is spoken like a sentence of its own, with its own falling tone, so a row of them sounds choppy. A phrase spoken in its place ("पचास रुपये प्राप्त हुए।" at the end, "बारह हज़ार" in the middle) cuts ₹12,050.50 from 8 joins to 3, all at natural pauses.
- **Store your most common amounts whole.** A whole sentence still sounds better than the best stitching. List the amounts you hear most in `common`.
- **Make every clip the same loudness, and blend the joins.** Clips made separately come back at slightly different volumes. Setting each to the same level and overlapping the joins by 15 milliseconds hides most of the seams.
- **Short phrases can come back said twice.** 14 of the 515 clips came back with the words repeated about 1.5 seconds later, mostly the "हज़ार" and "लाख" ones. The program cuts anything after 0.8 seconds of silence and makes that clip once more.
- **A long render needs to survive a dropped connection.** The program saves every clip as it's made and retries a dropped connection, so a re-run never pays twice.

## Put it in a soundbox

This part is for whoever builds the device or app. Copy the `clips` folder and `manifest.json` onto it. When a payment arrives:

1. If there's a clip called `whole_<paise>` (for example `whole_2000` for ₹20), play it.
2. Otherwise pick the phrases with the same rule as `stitched()` in [make_soundbox.py](make_soundbox.py), and play them in order: 250 ms of silence after `before`, then the rest overlapped by 15 ms.

```python
def stitched(paise, has):  # 1205050 -> ["before", "T12", "RA50", "P50"]
    rupees, p = divmod(paise, 100)
    ids = ["before"] if "before" in has else []
    if rupees:
        lakh, thousand, hundred, rest = rupees // 100000, rupees // 1000 % 100, rupees // 100 % 10, rupees % 100
        ids += [f"L{lakh}"] * bool(lakh) + [f"T{thousand}"] * bool(thousand) + [f"H{hundred}"] * bool(hundred)
        if rupees == 1:
            ids.append("one_and" if p else "one_end")
        elif rest:
            ids.append(f"RA{rest}" if p else f"R{rest}")
        else:
            ids.append("rupees_and" if p else "rupees_end")
    if p:
        ids.append(f"P{p}")
    return ids
```

- The clips are already trimmed and levelled, so the device only has to play and overlap them.
- Nothing is sent to Gnani when a payment is announced, so the soundbox works offline and costs nothing per payment.
- 18.7 MB of WAV is fine for a phone or a Raspberry Pi. For a very small device, convert the clips to a compressed format such as Opus.
- Only announce a payment after your payment provider confirms it. The soundbox should never be the proof of payment by itself.

## If something goes wrong

The program checks your files before it sends anything, so most mistakes cost nothing. Find the message you see:

| You see | What it means | How to fix it |
|---|---|---|
| `running scripts is disabled on this system` (Windows) | Windows blocks the activate command by default. | Run `Set-ExecutionPolicy -Scope Process Bypass`, answer `Y`, then run `.venv\Scripts\activate` again. This only affects the window you have open. |
| `python is not recognized` or the Microsoft Store opens (Windows) | Python isn't installed, or "Add python.exe to PATH" wasn't ticked. | Run the Python installer again, choose **Modify**, and tick **Add Python to environment variables**. Then close and reopen the terminal. |
| `command not found: python` (Mac) | A Mac calls it `python3`. | Use the **Mac** boxes in this guide, which all say `python3`. |
| `No module named 'dotenv'` or `No module named 'requests'` | The add-ons aren't installed, or `(.venv)` isn't active. | Run [Step 1b](#step-1-make-a-private-python-space), then [Step 2](#step-2-install-the-add-ons) again. |
| `Error: Set GNANI_API_KEY in your environment or in a .env file.` | The program can't find your key. | Check there is a file named exactly `.env` (not `.env.txt`) in this folder, with your key in it. See [Step 3](#step-3-add-your-api-key). |
| `Error: GNANI_API_KEY should start with vach_...` | The key was pasted with extra characters. | Open `.env` and make sure the line is `GNANI_API_KEY=vach_...` with no quotes or spaces. |
| `Timbre API returned 401` or `403` | The key is wrong or has expired. | Copy a fresh key from [app.gnani.ai](https://app.gnani.ai). |
| `Retrying (1 of 3): the connection dropped.` | The internet dropped during `prerender`. | Nothing. The program waits and tries that clip again. |
| `Error: Could not reach the Timbre API: ...` | The internet was down for several tries in a row. | Check the connection, then run [Step 5](#step-5-make-the-clips-for-real) again. It carries on where it stopped. |
| `Error: Missing field 'X' in an input file. Check that file for a missing or misspelled name.` | A name the program needs is missing from [payments.json](payments.json), such as `payments`, `id` or `amount`, or is misspelled. | Compare your file with [the blank payments file](#a-blank-payments-file). |
| `Error: shop.json needs a 'common' field.` | A setting is missing from [shop.json](shop.json). Nothing was charged. | Add the setting it names. Every shop file needs `voice`, `language`, `say` and `common` (use `"common": []` for none). |
| `Error: shop.json has no 'and' line in "say". Use "" to leave it out.` | One of the seven `say` lines is missing. | Add it back. To leave an optional one out, write it as `"and": ""`. See [The words in say](#the-words-in-say-explained). |
| `Error: The 'after' line in shop.json can't be empty.` | `rupee`, `rupees`, `after` or `after_one` is empty. | Write the words for it. These four are always needed. |
| `Error: "common" in shop.json must be a list of amounts, like [10, 20, 50].` | `common` isn't in square brackets. | Write it as a list: `"common": [20]`. |
| `Error: shop.json "common": "amount" must be a number without quotes or commas, ...` | An amount in `common` has quotes, like `"20"`. | Remove the quotes: `20`. |
| `Error: 'Shivni' is not a voice this cookbook uses. Choose one of: ...` | The voice in [shop.json](shop.json) is misspelled. Nothing was charged. | Use a name from [the 13 voices](#the-13-voices), exactly as written. |
| `Error: Add number words for ta-IN to NUMBERS first.` | The `language` in [shop.json](shop.json) has no number words yet. | Use `hi-IN`, or [add another language](#add-another-language). |
| `Error: Unknown audio tag(s) ['cheers'] ...` | A tag in [shop.json](shop.json) is misspelled or not supported. | Use only the [13 tags](#add-feelings-with-audio-tags). |
| `Error: No clips in ...\out\soundbox. Run prerender first.` | You ran `announce` before the clips were made, or with a different `--out`. | Run [Step 5](#step-5-make-the-clips-for-real) first, with the same `--out` if you used one. |
| `Error: shop.json has changed since the clips were made (whole_30000). Run prerender again.` | You changed the words, the voice or `common` in [shop.json](shop.json) after making the clips. | Run [Step 5](#step-5-make-the-clips-for-real) again. Only the changed clips are paid for. |
| `Error: Payment p1: "amount" must be a number without quotes or commas, like 1250 or 99.50.` | An amount is written like `"1,250"` or `"₹250"`. Nothing was charged. | Write it as a plain number: `1250`. |
| `Error: Payment p1: 10.505 has more than two digits after the decimal point.` | An amount has more than two digits for paise. | Round it to two digits, like `10.51`. |
| `Error: Payment amount_20000000: the amount must be between 0.01 and 9999999.99 rupees.` | The amount is zero, negative, or ₹1 crore or more. | Use an amount from ₹0.01 to ₹99,99,999.99. |
| `Error: Two payments have the id 'p1'. Give every payment a different id.` | Two payments share an `id`. | Give every payment a different `id`. |
| `Error: Expecting ',' delimiter: line 4 column 3 ...` (or another `Expecting ...` message) | [shop.json](shop.json) or [payments.json](payments.json) has a missing or extra comma, or a missing quote, near that line. | Compare that line with the examples in [Make it your own](#make-it-your-own). |
| `Error: 'utf-8' codec can't decode byte` | The file was saved in a format other than plain text UTF-8. | Save it again as plain text, UTF-8 (in TextEdit, choose **Format > Make Plain Text** first). |
| `Error: File not found: my_payments.json` | The program can't find your file. | Check the file is in this folder and the name after `--payments` or `--shop` matches it exactly. |
| `Retrying (1 of 3): the API sent back empty audio` | A temporary hiccup at Gnani's end. | Nothing. The program tries again by itself. |
| `(said twice; made again)` after a clip | Timbre 3 said that phrase twice. | Nothing. The program made it again and kept the clean one. |
| `.env.txt` instead of `.env` (Windows) | Notepad added `.txt` when saving. | Run `ren .env.txt .env` in the terminal. |
| A word sounds wrong or is read like English | The word is Hindi typed in English letters, or that one clip came out oddly. | Write Hindi in Hindi script, or [make that clip again](#make-one-clip-again). |

## How it works, in one picture

```mermaid
flowchart LR
  A[shop.json] --> B[List every phrase,<br/>plus the common<br/>amounts' sentences]
  B --> C[Timbre 3,<br/>one clip each,<br/>once]
  C --> D[Trim, set loudness,<br/>remake any repeat]
  D --> E[clips/*.wav<br/>manifest.json]
  P[payment amount] --> W{Common<br/>amount?}
  E --> W
  W -- yes --> S[Play its<br/>whole sentence]
  W -- no --> F[Pick the phrases,<br/>overlap the joins]
  S --> H[announcements/*.wav]
  F --> H
```

Reading it left to right:

1. **shop.json** is the file you give it.
2. **List every phrase, plus the common amounts' sentences.** 509 phrases cover every amount up to ₹99,99,999.99, and each common amount gets one whole sentence. The program checks the voice, every tag and every amount before spending anything.
3. **Timbre 3, one clip each, once.** Each phrase is sent to Gnani's service on its own and comes back as a short clip. This is the only part that costs money.
4. **Trim, set loudness, remake any repeat.** The quiet start and end of each clip are cut, every clip is set to the same loudness, and a clip that came back said twice is made again.
5. **clips/*.wav and manifest.json** are saved. This is everything a soundbox needs.
6. **Payment amount.** An amount comes in: from [payments.json](payments.json), from `--amount`, or, in a real soundbox, from the payment.
7. **Common amount?** The program looks for a stored whole sentence for it.
8. **Play its whole sentence** if there is one.
9. **Pick the phrases, overlap the joins** otherwise: ₹12,050.50 becomes यूपीआई से, बारह हज़ार, पचास रुपये और, पचास पैसे प्राप्त हुए।
10. **announcements/*.wav** One file per payment. No request was sent to make it.

## For developers: how the code works

Everything is in one file, [make_soundbox.py](make_soundbox.py). The main pieces:

| Part of the file | What it does |
|---|---|
| `timbre-client` block (top) | A small client for the Timbre 3 REST API, shared by every cookbook. It retries empty audio and fixes the WAV header. The same block is used in the other Timbre cookbooks, so if you change it, change it there too. |
| [dry_run.py](dry_run.py) (separate file) | Swaps `requests.post` for a fake that returns a beep as long as the text, runs `make_soundbox.py` unchanged, logs every request to `out/dry_run_requests.json` and prints the billable character count. |
| `RATE`, `AUDIO` | The output format: 16 kHz mono WAV, for a small speaker and a small device. |
| `ALLOWED_TAGS`, `check_tags()`, `check_voice()` | The 13 supported tags and the 13 voices, checked before any paid request. |
| `NUMBERS`, `number_words()`, `sentence()` | Hindi words for 1 to 99, and an amount as one whole sentence. |
| `load_shop()`, `to_paise()` | Read and check `shop.json` and each amount. |
| `clip_texts()`, `stitched()` | Every phrase clip the soundbox needs, and the clips for one amount. |
| `trim()`, `level()`, `crossfade()` | Cut the quiet and any repeat, set every clip to one loudness, and overlap the joins. |
| `synthesize_patiently()`, `prerender()` | Make each new or changed clip, retrying a dropped connection, and save progress after every clip. |
| `announce()` | A stored whole sentence, or joined phrases, for each payment, offline. |

### Phrase clips

A number is never recorded alone. It carries the word that follows it, so each clip is spoken the way it sounds in its place:

| Clip id | Text | Used |
|---|---|---|
| `before` | यूपीआई से | First |
| `L1` to `L99` | एक लाख ... निन्यानवे लाख | Lakhs |
| `T1` to `T99` | एक हज़ार ... निन्यानवे हज़ार | Thousands |
| `H1` to `H9` | एक सौ ... नौ सौ | Hundreds |
| `R1` to `R99` | एक रुपये प्राप्त हुए। ... | The last rupee part, when there are no paise |
| `RA1` to `RA99` | एक रुपये और ... | The last rupee part, before paise |
| `P1` to `P99` | एक पैसे प्राप्त हुए। ... | Paise, always last |
| `one_end`, `one_and` | एक रुपया प्राप्त हुआ।, एक रुपया और | Exactly ₹1 (Hindi uses the singular) |
| `rupees_end`, `rupees_and` | रुपये प्राप्त हुए।, रुपये और | After an amount that ends in सौ, हज़ार or लाख, like ₹200 |
| `whole_<paise>` | यूपीआई से बीस रुपये प्राप्त हुए। | Common amounts, whole |

That's 509 phrases for every amount up to ₹99,99,999.99, and the most joins any amount needs is five (₹99,99,999.99: before, lakh, thousand, hundred, rupees-and, paise).

### Trim, level and remake

Each clip is trimmed and levelled when it's made, and saved that way:

```python
floor = max(energy) * 0.004  # about 24 dB below the peak
loud = [k for k, e in enumerate(energy) if e > floor]
end, gap_limit = loud[0], int(REPEAT_GAP * 100)
for k in loud[1:]:
    if k - end > gap_limit:
        break
    end = k
```

- Energy is measured in 10 ms windows, relative to the clip's own peak, so a soft breath after the phrase is cut too.
- Speech after `REPEAT_GAP` (0.8 s) of silence means the phrase came back said twice. The clip is made once more; if it repeats again, the first copy is kept.
- `level()` sets every clip to the same loudness on its voiced part, so phrases from different requests match when joined.

### Join offline

`announce` checks that `shop.json` still matches `manifest.json`. A common amount plays `whole_<paise>`. Anything else is joined with `PAUSE` (250 ms) after `before` and a 15 ms crossfade between the other phrases, so the joins neither click nor leave a gap. It sends no requests and doesn't need the key.

You get:

- `out/soundbox/clips/`: 515 trimmed, levelled 16 kHz WAV clips.
- `out/soundbox/manifest.json`: every clip's file, text and length.
- `out/soundbox/announcements/`: one WAV per payment.

### Commands and options

The program has two commands. Type the command name right after `make_soundbox.py`.

`prerender`: render every clip once with Timbre 3 (paid).

| Option | Default | Meaning |
|---|---|---|
| `--shop` | `shop.json` | The shop's settings |
| `--out` | `out/soundbox` | Where to save `clips/` and `manifest.json` |

`announce`: build announcements from the clips (offline, free).

| Option | Default | Meaning |
|---|---|---|
| `--shop` | `shop.json` | The shop's settings, checked against the clips |
| `--payments` | `payments.json` | The payments to announce |
| `--amount` | none | Announce this one amount instead of the payments file |
| `--out` | `out/soundbox` | Where the clips are, and where `announcements/` is saved |

Defaults are found next to the script, so it runs from any folder.

## Cost

Gnani charges ₹18 per 10,000 characters, and tags count as characters (angle brackets included). Making the 515 clips is 8,716 characters, so it costs about ₹15.70, **once**. Every announcement after that is free, however many payments the shop takes.

| What you change | What is made again | About |
|---|---|---|
| Add one common amount | One sentence | ₹0.07 |
| Change `after` or `rupees` | About 205 clips | ₹8 to ₹9 |
| Change the voice | Everything | ₹15.70 |

[Step 4](#step-4-test-it-for-free) tells you the exact count before you spend anything. If a one-off ₹15.70 is more than the shop will ever spend, the [online version](../online) pays about ₹0.07 per new amount instead.

Rates are from [app.gnani.ai](https://app.gnani.ai) as of 25 Nov 2026 and can change, so check there before you plan a budget.

> **Last tested:** 30 Nov 2026 with `timbre-v3.0`, Python 3.14.

## Next steps

Other Timbre cookbooks that build on this one:

- **Payment soundbox for small shops: online**, for whole sentences every time, when the counter has internet
- **Talking toy on Raspberry Pi**, to play pre-made clips from a cheap device at the press of a button
- **Smart-home announcements**, for announcements that are rendered once, cached and played offline

<details>
<summary><strong>Full script</strong> (the whole of make_soundbox.py, for reading on the web)</summary>

```python make_soundbox.py
"""Offline payment soundbox: render phrase clips and common sentences once, then announce any UPI amount with no internet.

Render everything once (Timbre 3, about 7,700 billable characters, about 9 minutes):
    python3 make_soundbox.py prerender --shop shop.json --out out/soundbox
Announce payments from those clips, with no network and no cost:
    python3 make_soundbox.py announce --payments payments.json --out out/soundbox
    python3 make_soundbox.py announce --amount 1250.50
"""

from __future__ import annotations

import argparse
import json
import os
import re
import time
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

# A shop speaker is small and the shop is noisy: 16 kHz speech is clear on it,
# and the clip set stays small enough for a cheap device's memory.
RATE = 16000
AUDIO = AudioConfig(sample_rate=RATE)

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


def check_voice(voice: str) -> None:
    if voice not in VOICES:
        raise ValueError(f"'{voice}' is not a voice this cookbook uses. Choose one of: {', '.join(VOICES)}.")


# ---------------------------------------------------------------------------
# Number words. Hindi has its own word for every number from 1 to 99.
# ---------------------------------------------------------------------------
NUMBERS = {
    "hi-IN": {
        "words": [
            "", "एक", "दो", "तीन", "चार", "पाँच", "छह", "सात", "आठ", "नौ",
            "दस", "ग्यारह", "बारह", "तेरह", "चौदह", "पंद्रह", "सोलह", "सत्रह", "अठारह", "उन्नीस",
            "बीस", "इक्कीस", "बाईस", "तेईस", "चौबीस", "पच्चीस", "छब्बीस", "सत्ताईस", "अट्ठाईस", "उनतीस",
            "तीस", "इकतीस", "बत्तीस", "तैंतीस", "चौंतीस", "पैंतीस", "छत्तीस", "सैंतीस", "अड़तीस", "उनतालीस",
            "चालीस", "इकतालीस", "बयालीस", "तैंतालीस", "चवालीस", "पैंतालीस", "छियालीस", "सैंतालीस", "अड़तालीस", "उनचास",
            "पचास", "इक्यावन", "बावन", "तिरपन", "चौवन", "पचपन", "छप्पन", "सत्तावन", "अट्ठावन", "उनसठ",
            "साठ", "इकसठ", "बासठ", "तिरसठ", "चौंसठ", "पैंसठ", "छियासठ", "सड़सठ", "अड़सठ", "उनहत्तर",
            "सत्तर", "इकहत्तर", "बहत्तर", "तिहत्तर", "चौहत्तर", "पचहत्तर", "छिहत्तर", "सतहत्तर", "अठहत्तर", "उनासी",
            "अस्सी", "इक्यासी", "बयासी", "तिरासी", "चौरासी", "पचासी", "छियासी", "सत्तासी", "अट्ठासी", "नवासी",
            "नब्बे", "इक्यानवे", "बानवे", "तिरानवे", "चौरानवे", "पचानवे", "छियानवे", "सत्तानवे", "अट्ठानवे", "निन्यानवे",
        ],
        "hundred": "सौ",
        "thousand": "हज़ार",
        "lakh": "लाख",
    },
}
SAY_KEYS = ("before", "rupee", "rupees", "and", "paise", "after", "after_one")
MAX_PAISE = 99_99_999_99  # ₹99,99,999.99, the largest amount without "crore"


def to_paise(amount, where: str) -> int:
    if isinstance(amount, bool) or not isinstance(amount, (int, float)):
        raise ValueError(f"{where}: \"amount\" must be a number without quotes or commas, like 1250 or 99.50.")
    paise = round(amount * 100)
    if abs(amount * 100 - paise) > 1e-6:
        raise ValueError(f"{where}: {amount} has more than two digits after the decimal point.")
    if not 1 <= paise <= MAX_PAISE:
        raise ValueError(f"{where}: the amount must be between 0.01 and 9999999.99 rupees.")
    return paise


def load_shop(path: Path) -> dict:
    shop = json.loads(path.read_text(encoding="utf-8"))
    for key in ("voice", "language", "say", "common"):
        if key not in shop:
            raise ValueError(f"{path.name} needs a '{key}' field.")
    check_voice(shop["voice"])
    if shop["language"] not in NUMBERS:
        raise ValueError(f"Add number words for {shop['language']} to NUMBERS first.")
    for key in SAY_KEYS:
        if not isinstance(shop["say"].get(key), str):
            raise ValueError(f"{path.name} has no '{key}' line in \"say\". Use \"\" to leave it out.")
    for key in ("rupee", "rupees", "after", "after_one"):
        if not shop["say"][key].strip():
            raise ValueError(f"The '{key}' line in {path.name} can't be empty.")
    if not isinstance(shop["common"], list):
        raise ValueError(f"\"common\" in {path.name} must be a list of amounts, like [10, 20, 50].")
    shop["common_paise"] = sorted({to_paise(a, f"{path.name} \"common\"") for a in shop["common"]})
    return shop


def phrase(*parts: str) -> str:
    return " ".join(p.strip() for p in parts if p.strip())


def sentence(paise: int, shop: dict) -> str:
    """The whole announcement as one sentence: 'यूपीआई से बारह हज़ार पचास रुपये और पचास पैसे प्राप्त हुए।'"""
    nums, say = NUMBERS[shop["language"]], shop["say"]
    rupees, p = divmod(paise, 100)
    parts = [say["before"]]
    if rupees:
        parts += number_words(rupees, nums) + [say["rupee"] if rupees == 1 else say["rupees"]]
        if p:
            parts.append(say["and"])
    if p:
        parts += [nums["words"][p], say["paise"]]
    parts.append(say["after_one"] if paise == 100 else say["after"])
    return phrase(*parts)


def number_words(n: int, nums: dict) -> list[str]:
    """1,25,050 -> ['एक', 'लाख', 'पच्चीस', 'हज़ार', 'पचास'], Indian style: lakh, thousand, hundred, rest."""
    w = nums["words"]
    lakh, thousand, hundred, rest = n // 100000, n // 1000 % 100, n // 100 % 10, n % 100
    out = []
    for count, scale in ((lakh, "lakh"), (thousand, "thousand"), (hundred, "hundred")):
        if count:
            out += [w[count], nums[scale]]
    if rest:
        out.append(w[rest])
    return out


# ---------------------------------------------------------------------------
# Phrase clips. A number is never recorded alone: it carries its scale word
# ("बारह हज़ार"), or the words that follow it to the end ("पचास रुपये प्राप्त हुए।"),
# so each clip is spoken in the position it is played in.
# ---------------------------------------------------------------------------
def clip_texts(shop: dict) -> dict[str, str]:
    """Every clip the soundbox needs: {clip_id: text}."""
    nums, say = NUMBERS[shop["language"]], shop["say"]
    w = nums["words"]
    texts = {"before": say["before"].strip()} if say["before"].strip() else {}
    for n in range(1, 100):
        texts[f"L{n}"] = phrase(w[n], nums["lakh"])
        texts[f"T{n}"] = phrase(w[n], nums["thousand"])
        if n < 10:
            texts[f"H{n}"] = phrase(w[n], nums["hundred"])
        texts[f"R{n}"] = phrase(w[n], say["rupees"], say["after"])  # the amount ends here
        texts[f"RA{n}"] = phrase(w[n], say["rupees"], say["and"])  # paise follow
        texts[f"P{n}"] = phrase(w[n], say["paise"], say["after"])
    texts["one_end"] = phrase(w[1], say["rupee"], say["after_one"])  # exactly ₹1
    texts["one_and"] = phrase(w[1], say["rupee"], say["and"])  # ₹1 and some paise
    texts["rupees_end"] = phrase(say["rupees"], say["after"])  # after "दो सौ", "एक लाख" ...
    texts["rupees_and"] = phrase(say["rupees"], say["and"])
    for paise in shop["common_paise"]:
        texts[f"whole_{paise}"] = sentence(paise, shop)
    for text in texts.values():
        check_tags(text)
    return texts


def stitched(paise: int, has: set[str]) -> list[str]:
    """Clip ids for one announcement built from phrases, in order."""
    rupees, p = divmod(paise, 100)
    ids = ["before"] if "before" in has else []
    if rupees:
        lakh, thousand, hundred, rest = rupees // 100000, rupees // 1000 % 100, rupees // 100 % 10, rupees % 100
        ids += [f"L{lakh}"] * bool(lakh) + [f"T{thousand}"] * bool(thousand) + [f"H{hundred}"] * bool(hundred)
        if rupees == 1:
            ids.append("one_and" if p else "one_end")
        elif rest:
            ids.append(f"RA{rest}" if p else f"R{rest}")
        else:
            ids.append("rupees_and" if p else "rupees_end")
    if p:
        ids.append(f"P{p}")
    return ids


def rupees_label(paise: int) -> str:
    """₹12,050.50 in the Indian grouping, for the console."""
    rupees, p = divmod(paise, 100)
    s = str(rupees)
    head, tail = s[:-3], s[-3:]
    head = ",".join([head[max(0, i - 2):i] for i in range(len(head), 0, -2)][::-1]) if head else ""
    return f"₹{head + ',' if head else ''}{tail}.{p:02d}"


# ---------------------------------------------------------------------------
# Audio: trim, level and join
# ---------------------------------------------------------------------------
PAUSE = 0.25  # after "यूपीआई से", so the amount stands out
XFADE = 0.015  # crossfade between phrases inside the amount, so the joins don't click or gap
EDGE = 0.03  # silence kept at each end of a trimmed clip, so word endings aren't clipped
REPEAT_GAP = 0.8  # a phrase never has this much silence inside it
LEVEL = 3500  # every clip is set to the same loudness, so phrases match when joined


def read_wav(path: Path) -> array:
    with wave.open(str(path), "rb") as w:
        if w.getsampwidth() != 2 or w.getnchannels() != 1 or w.getframerate() != RATE:
            raise ValueError(f"{path.name} is not 16-bit mono {RATE} Hz. Run prerender again.")
        samples = array("h")
        samples.frombytes(w.readframes(w.getnframes()))
    return samples


def write_wav(path: Path, samples: array) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(path), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(RATE)
        w.writeframes(samples.tobytes())


def energies(samples: array) -> list[float]:
    win = RATE // 100  # 10 ms windows
    return [sum(s * s for s in samples[i:i + win]) / win for i in range(0, len(samples) - win + 1, win)]


def trim(samples: array) -> tuple[array, bool]:
    """Keep just the speech: cut the quiet start and end, and anything after a long gap.

    A short request can come back with its words said twice, about 1.5 s apart, so speech
    after REPEAT_GAP of silence is dropped. Returns (samples, True if loud speech was dropped).
    "Quiet" is relative to the clip's own loudest moment, so soft breath at the end goes too.
    """
    energy = energies(samples)
    if not energy or max(energy) == 0:
        return samples, False
    floor = max(energy) * 0.004  # about 24 dB below the peak
    loud = [k for k, e in enumerate(energy) if e > floor]
    end, gap_limit = loud[0], int(REPEAT_GAP * 100)
    for k in loud[1:]:
        if k - end > gap_limit:
            break
        end = k
    win, keep = RATE // 100, int(EDGE * RATE)
    dropped = energy[end + 1:]
    repeated = bool(dropped) and max(dropped) > max(energy) * 0.25  # speech, not a faint breath
    return samples[max(0, loud[0] * win - keep):min(len(samples), (end + 1) * win + keep)], repeated


def level(samples: array) -> array:
    """Scale to LEVEL, measured on the voiced part only, without clipping."""
    energy = energies(samples)
    if not energy or max(energy) == 0:
        return samples
    voiced = [e for e in energy if e > max(energy) * 0.1]
    gain = LEVEL / (sum(voiced) / len(voiced)) ** 0.5
    gain = min(gain, 30000 / (max(abs(s) for s in samples) or 1))
    return array("h", (max(-32767, min(32767, int(s * gain))) for s in samples))


def crossfade(a: array, b: array) -> array:
    n = min(int(XFADE * RATE), len(a), len(b))
    mid = array("h", (int(a[len(a) - n + i] * (1 - i / n) + b[i] * (i / n)) for i in range(n)))
    return a[:len(a) - n] + mid + b[n:]


def silence(seconds: float) -> array:
    return array("h", bytes(2 * int(seconds * RATE)))


# ---------------------------------------------------------------------------
# prerender: one Timbre request per clip, skipping clips that haven't changed
# ---------------------------------------------------------------------------
NET_TRIES = 4  # a 9-minute run can meet a dropped connection; wait and send the same clip again


def synthesize_patiently(client: TimbreClient, text: str, shop: dict, path: Path) -> None:
    for attempt in range(1, NET_TRIES + 1):
        try:
            client.synthesize(text, voice=shop["voice"], language=shop["language"], model=MODEL,
                              audio_config=AUDIO, output_file=path)
            return
        except TimbreError as err:
            if not str(err).startswith("Could not reach") or attempt == NET_TRIES:
                raise
            print(f"  Retrying ({attempt} of {NET_TRIES - 1}): the connection dropped. "
                  f"Sending the same clip again in {5 * attempt}s.")
            time.sleep(5 * attempt)
def prerender(args) -> None:
    shop = load_shop(args.shop)
    texts = clip_texts(shop)
    clips_dir = args.out / "clips"
    manifest_path = args.out / "manifest.json"
    old = json.loads(manifest_path.read_text(encoding="utf-8")) if manifest_path.exists() else {}
    same_voice = old.get("voice") == shop["voice"] and old.get("language") == shop["language"]
    manifest = {"voice": shop["voice"], "language": shop["language"], "sample_rate": RATE, "clips": {}}
    todo = [c for c, t in texts.items()
            if not (same_voice and old.get("clips", {}).get(c, {}).get("text") == t and (clips_dir / f"{c}.wav").exists())]
    if todo:
        minutes = len(todo) * 1.05 / 60
        print(f"Making {len(todo)} clip(s), about {sum(len(texts[c]) for c in todo)} characters. "
              f"This takes about {max(1, round(minutes))} minute(s).")

    for clip_id in texts:
        if clip_id not in todo:
            manifest["clips"][clip_id] = old["clips"][clip_id]  # unchanged: keep it, pay nothing

    client = TimbreClient()
    billable, repeats, last = 0, 0, 0.0
    for clip_id in todo:
        text, path = texts[clip_id], clips_dir / f"{clip_id}.wav"
        for attempt in (1, 2):  # a clip said twice is made once more before falling back to a cut
            wait = last + 1.05 - time.monotonic()  # Timbre takes 60 requests a minute per key
            if wait > 0 and not os.getenv("TIMBRE_DRY_RUN"):
                time.sleep(wait)
            last = time.monotonic()
            synthesize_patiently(client, text, shop, path)
            billable += len(text)
            samples, repeated = trim(read_wav(path))
            if not repeated:
                break
        note = ("   (said twice; made again)" if attempt == 2 and not repeated
                else "   (said twice again; kept the first)" if repeated else "")
        repeats += attempt == 2
        samples = level(samples)
        write_wav(path, samples)  # saved trimmed and levelled, so a device can play the clips as they are
        seconds = len(samples) / RATE
        manifest["clips"][clip_id] = {"file": f"clips/{path.name}", "text": text, "seconds": round(seconds, 2)}
        # Saved after every clip, so if the run stops, running it again picks up where it left off.
        manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
        print(f"  {clip_id:<12} {seconds:>4.2f}s  {text}{note}")

    manifest_path.parent.mkdir(parents=True, exist_ok=True)
    manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    mb = sum((clips_dir / f"{c}.wav").stat().st_size for c in manifest["clips"]) / 1024 / 1024
    print(f"Saved {len(manifest['clips'])} clips ({mb:.1f} MB) and manifest.json to {args.out}. "
          f"Made {len(todo)}, kept {len(texts) - len(todo)} unchanged, made {repeats} again. "
          f"Billable characters: {billable}")


# ---------------------------------------------------------------------------
# announce: offline, from the clips only
# ---------------------------------------------------------------------------
def announce(args) -> None:
    manifest_path = args.out / "manifest.json"
    if not manifest_path.exists():
        raise ValueError(f"No clips in {args.out}. Run prerender first.")
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    shop = load_shop(args.shop)
    stale = [c for c, t in clip_texts(shop).items() if manifest["clips"].get(c, {}).get("text") != t]
    if stale or manifest.get("voice") != shop["voice"]:
        raise ValueError(f"{args.shop.name} has changed since the clips were made "
                         f"({', '.join(stale[:5]) or 'voice'}). Run prerender again.")

    if args.amount is not None:
        label = f"{args.amount:.2f}".rstrip("0").rstrip(".")
        payments = [{"id": "amount_" + label.replace(".", "_"), "amount": args.amount}]
    else:
        payments = json.loads(args.payments.read_text(encoding="utf-8"))["payments"]
    seen = set()
    for p in payments:
        if p["id"] in seen:
            raise ValueError(f"Two payments have the id {p['id']!r}. Give every payment a different id.")
        seen.add(p["id"])
        p["paise"] = to_paise(p["amount"], f"Payment {p['id']}")

    has = set(manifest["clips"])
    out_dir = args.out / "announcements"
    counts = {"whole": 0, "stitched": 0}
    for p in payments:
        whole = f"whole_{p['paise']}"
        if whole in has:
            how, audio = "whole", read_wav(args.out / manifest["clips"][whole]["file"])
        else:
            how, ids = "stitched", stitched(p["paise"], has)
            audio = read_wav(args.out / manifest["clips"][ids[0]]["file"])
            for i, clip_id in enumerate(ids[1:], start=1):
                clip = read_wav(args.out / manifest["clips"][clip_id]["file"])
                audio = audio + silence(PAUSE) + clip if ids[i - 1] == "before" else crossfade(audio, clip)
        counts[how] += 1
        write_wav(out_dir / f"{p['id']}.wav", audio)
        print(f"  {p['id']:<6} {rupees_label(p['paise']):>15}  {how:<8}  {len(audio) / RATE:>4.1f}s  "
              f"{sentence(p['paise'], shop)}")
    print(f"Saved {len(payments)} announcement(s) to {out_dir}: {counts['whole']} whole, {counts['stitched']} stitched. "
          "No requests sent, nothing billed.")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = parser.add_subparsers(dest="command", required=True)
    r = sub.add_parser("prerender", help="render every clip once with Timbre 3 (paid)")
    r.add_argument("--shop", type=Path, default=HERE / "shop.json")
    r.add_argument("--out", type=Path, default=HERE / "out/soundbox")
    a = sub.add_parser("announce", help="build announcements from the clips (offline, free)")
    a.add_argument("--shop", type=Path, default=HERE / "shop.json")
    a.add_argument("--payments", type=Path, default=HERE / "payments.json")
    a.add_argument("--amount", type=float, help="announce one amount instead of the payments file")
    a.add_argument("--out", type=Path, default=HERE / "out/soundbox")
    args = parser.parse_args()
    if args.command == "prerender":
        prerender(args)
    else:
        announce(args)


if __name__ == "__main__":
    run(main)
```

</details>
