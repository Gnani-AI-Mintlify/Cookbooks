# Payment soundbox for small shops: online

> **Reading this in VS Code, Notepad or TextEdit?** You're looking at the raw text, full of symbols like `#`, `**`, `|` and `` ``` ``. In **VS Code**, press **Ctrl + Shift + V** (Mac: **Cmd + Shift + V**) to see the formatted page, with real headings, bold text, tables and clickable links. On GitHub the page is formatted automatically.

Have a shop's speaker say each UPI payment out loud, like "यूपीआई से बारह हज़ार पचास रुपये प्राप्त हुए", as one natural sentence made the moment the payment arrives.

> **Hear the result first:** open [sample.mp3](sample.mp3). It is 28 seconds: eight payments, ₹20, ₹1,499, ₹250, ₹500, ₹12,050.50, ₹1, ₹0.75 and ₹1,00,000, each spoken as one whole sentence.

This is the **online** version: it needs the internet at the counter. Not sure that's right for your shop? The [overview](../README.md) compares it with the [offline version](../offline).

| | |
|---|---|
| **Time needed** | About 10 minutes the first time |
| **Cost** | About ₹0.63 to run the sample (348 characters). After that, about ₹0.07 for each new amount, and nothing for an amount said before. The test in [Step 4](#step-4-test-it-for-free) is free. |
| **Difficulty** | Beginner, no coding needed |
| **Language of the sample** | Hindi, written in Hindi script (देवनागरी). See [Which languages does this work with?](#which-languages-does-this-work-with) |
| **What else you need** | An internet connection wherever the program runs. Putting it in a real speaker or app needs a developer ([how](#put-it-in-a-soundbox)). |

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

The sample shop is Gupta Kirana Store in Lucknow (a made-up shop).

**You give it two small files:**

| File | What's in it | Example |
|---|---|---|
| **The shop's settings** ([shop.json](shop.json)) | The voice, the language, the words around the amount, and a short line to say if the internet drops. | `"before": "यूपीआई से"`, `"after": "प्राप्त हुए।"` |
| **Some payments** ([payments.json](payments.json)) | A list of amounts to announce. Only for trying it out: a real soundbox gets the amount from the payment. | `{"id": "p5", "amount": 12050.50}` |

**For each payment, it:**

| Step | What happens |
|---|---|
| 1. **Writes the sentence** | Turns the amount into Hindi words: ₹12,050.50 becomes "यूपीआई से बारह हज़ार पचास रुपये और पचास पैसे प्राप्त हुए।" |
| 2. **Checks if it was said before** | If this exact sentence was made earlier (another ₹20 chai), it plays the saved copy straight away, for free. |
| 3. **Otherwise, makes it now** | Sends the whole sentence to Gnani's text-to-speech service (called **Timbre 3**), which sends back spoken audio in about a second. |
| 4. **If the internet is down** | Plays a saved, general line instead: "यूपीआई से भुगतान प्राप्त हुआ।" (a UPI payment was received), so the shopkeeper still hears something. |

Because Timbre 3 speaks the whole sentence in one go, it sounds like a real person reading it, with no joins between words.

**You get:**

| You get | What it is |
|---|---|
| **One announcement per payment** (`announcements/`) | A sound file for each payment, like `p5.wav`. |
| **A cache** (`cache/`) | Every sentence made so far, so the same amount never costs twice. |

It can announce any amount from 1 paisa to ₹99,99,999.99.

## Which languages does this work with?

The numbers are turned into words by the program, and the words around the amount come from [shop.json](shop.json). The program has Hindi number words built in:

| Set `language` in [shop.json](shop.json) to | Number words | Write the words around the amount in | What to expect |
|---|---|---|---|
| `hi-IN` | Hindi, built in | **Hindi, in Hindi script**, like `प्राप्त हुए।` | **Recommended.** This is what the sample uses and what was tested. |
| Anything else, like `ta-IN` or `en-IN` | None yet | | The program stops with `Add number words for ta-IN to NUMBERS first.` before anything is charged. A developer can add them ([how](#add-another-language)). **Not tested.** |

**Why is the sample in Hindi?** Most small shops in North India hear their payments in Hindi, and Timbre 3 is built for Indian languages.

**Why Hindi script and not English letters?** The voice reads exactly what you write. When Hindi is written in Hindi script (देवनागरी), every letter tells the voice exactly how the word should sound. The same words typed in English letters ("prapt hue") can be read in more than one way, so the voice may guess wrong. **Hindi typed in English letters is not recommended, and not tested.** That is also why "UPI" is written `यूपीआई`.

> **Tip: typing in Hindi script without a Hindi keyboard.** Use [Google Input Tools](https://www.google.com/inputtools/try/) or the Hindi keyboard built into Windows, Mac or your phone. You type `prapt` in English letters and it turns into `प्राप्त` as you go. Paste the result into [shop.json](shop.json).

## What's in this folder

| File | What it is | Do you need to change it? |
|---|---|---|
| [announce_payment.py](announce_payment.py) | **The program itself.** You run this. It also holds the Hindi number words. | No, unless you add a language ([how](#add-another-language)) |
| [dry_run.py](dry_run.py) | **The free tester.** Runs the program against a pretend Gnani service, so nothing is charged ([Step 4](#step-4-test-it-for-free)). | No |
| [shop.json](shop.json) | **The shop's settings:** the voice, the language, the words around the amount and the fallback line. | **Yes**, to change the voice or the words ([how](#change-what-the-soundbox-says)) |
| [payments.json](payments.json) | **Nine sample payments**, from ₹0.75 to ₹1,00,000. The last one repeats the first amount, to show the cache. | **Yes**, to try your own amounts ([how](#announce-your-own-amounts)) |
| [.env.example](.env.example) | **A template for your private API key.** You copy it to a file called `.env`. | **Yes, once** ([Step 3](#step-3-add-your-api-key)) |
| [requirements.txt](requirements.txt) | The list of Python add-ons this program needs. | No |
| [sample.mp3](sample.mp3) | What the announcements sound like, so you know what to expect. | No |
| `out/` | Appears after your first run. Your announcements and the cache are saved here. | No |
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

- **Windows:** open this folder (`online`, inside `31-payment-soundbox`) in File Explorer. Click the address bar at the top, type `powershell` and press **Enter**. A blue or black window opens, already inside this folder.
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

**Windows:**

```powershell
python dry_run.py announce_payment.py --out out/test_online
```

**Mac:**

```bash
python3 dry_run.py announce_payment.py --out out/test_online
```

**You should see** one line per payment: its id, the amount, whether it was made `live` or came from the `cached` copy, how long the speaker waited, how long the announcement is, and the sentence:

```text
  Saved the fallback line: यूपीआई से भुगतान प्राप्त हुआ।
  p1              ₹20.00  live     0.02s wait   2.6s  यूपीआई से बीस रुपये प्राप्त हुए।
  p2           ₹1,499.00  live     0.02s wait   4.3s  यूपीआई से एक हज़ार चार सौ निन्यानवे रुपये प्राप्त हुए।
  ...
  p9              ₹20.00  cached   0.00s wait   2.6s  यूपीआई से बीस रुपये प्राप्त हुए।
Announced 9 payment(s): 8 live, 1 cached, 0 fallback. Average wait for a live one: 0.02 s. Saved to out\test_online\announcements. Billable characters: 348
[dry run] 9 request(s), 348 billable characters
```

(On a Mac the folder is shown as `out/test_online`.) The announcements in `out/test_online` are just beeps, because nothing was really sent, and the waits are near zero because nothing went over the internet. That's expected. The sentences on each line are the real check: they show exactly what the soundbox will say.

### Step 5: Run it for real

**Where to type this:** in the same terminal window as Steps 1 to 4. Check the line still starts with `(.venv)`. If you closed the window, open a new terminal in this folder ([how](#3-a-terminal-open-in-this-folder)) and run [Step 1b](#step-1-make-a-private-python-space) first.

**Windows:**

```powershell
python announce_payment.py
```

**Mac:**

```bash
python3 announce_payment.py
```

This takes about 10 seconds and costs about ₹0.63. **You should see:**

```text
  Saved the fallback line: यूपीआई से भुगतान प्राप्त हुआ।
  p1              ₹20.00  live     1.72s wait   2.4s  यूपीआई से बीस रुपये प्राप्त हुए।
  p2           ₹1,499.00  live     0.95s wait   3.6s  यूपीआई से एक हज़ार चार सौ निन्यानवे रुपये प्राप्त हुए।
  p3             ₹250.00  live     0.96s wait   2.5s  यूपीआई से दो सौ पचास रुपये प्राप्त हुए।
  p4             ₹500.00  live     0.79s wait   2.2s  यूपीआई से पाँच सौ रुपये प्राप्त हुए।
  p5          ₹12,050.50  live     1.11s wait   4.1s  यूपीआई से बारह हज़ार पचास रुपये और पचास पैसे प्राप्त हुए।
  p6               ₹1.00  live     0.84s wait   2.0s  यूपीआई से एक रुपया प्राप्त हुआ।
  p7               ₹0.75  live     1.11s wait   2.4s  यूपीआई से पचहत्तर पैसे प्राप्त हुए।
  p8        ₹1,00,000.00  live     1.00s wait   2.5s  यूपीआई से एक लाख रुपये प्राप्त हुए।
  p9              ₹20.00  cached   0.00s wait   2.4s  यूपीआई से बीस रुपये प्राप्त हुए।
Announced 9 payment(s): 8 live, 1 cached, 0 fallback. Average wait for a live one: 1.06 s. Saved to ...\31-payment-soundbox\online\out\online\announcements. Billable characters: 348
```

**How to read a line:**

| Part | What it means |
|---|---|
| `live` | This sentence was made just now, over the internet. |
| `cached` | This sentence was made before, so the saved copy was played, instantly and for free. |
| `fallback` | The internet was down, so the general line was played instead. |
| `0.95s wait` | How long it took from sending the sentence to having the whole announcement back, ready to play. |

The first payment waited longest (1.72 s), because the program was opening its connection to Gnani. The rest took about a second. Run the same command again and every line says `cached`, with 0 billable characters.

### Step 6: Listen to your result

Open the `out` folder inside this folder, then `online`. You'll find:

| File | What it is | What to do with it |
|---|---|---|
| **announcements** (folder) | One WAV file per payment, like `p5.wav`. | Double-click any of them to play it. They should sound like [sample.mp3](sample.mp3). |
| **cache** (folder) | Every sentence made so far, with names like `d0e90904bf9903c0.wav`, and `index.json`, which says which sentence each file holds. | You don't need to open it. Delete the folder to start fresh. |

## Make it your own

### Announce your own amounts

**One amount:** put it after `--amount`, with no ₹ sign and no commas. Use a full stop for paise.

**Windows:**

```powershell
python announce_payment.py --amount 1250.50
```

**Mac:**

```bash
python3 announce_payment.py --amount 1250.50
```

This saves `out/online/announcements/amount_1250_5.wav`. It costs about ₹0.07 the first time, and nothing after that.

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

To test your file for free first, put `dry_run.py` in front, as in [Step 4](#step-4-test-it-for-free).

### Change what the soundbox says

Open [shop.json](shop.json) and change the settings or the words:

| Setting | What it means | Rules |
|---|---|---|
| `shop` | Your shop's name. | Optional. Not spoken. |
| `voice` | The soundbox's voice. | One of [the 13 voices](#the-13-voices). Spelling and capital letters matter. |
| `language` | The language of the numbers and the words. | `hi-IN`. See [Which languages does this work with?](#which-languages-does-this-work-with) |
| `say` | The words around the amount, and the fallback line, explained below. | All eight are needed. Use `""` (two quote marks with nothing between) to leave out the ones marked optional. |

#### The words in `say`, explained

The left side is exactly what's in [shop.json](shop.json). The right side (after `->`) is an explanation and is **not** part of the file.

```text
"say": {
  "before": "यूपीआई से",                    -> said first. Optional
  "rupee": "रुपया",                         -> after the amount, when it is exactly ₹1
  "rupees": "रुपये",                        -> after any other amount
  "and": "और",                              -> between rupees and paise. Optional
  "paise": "पैसे",                          -> after the paise. Optional
  "after": "प्राप्त हुए।",                    -> said last
  "after_one": "प्राप्त हुआ।",                -> said last when the amount is exactly ₹1
  "fallback": "यूपीआई से भुगतान प्राप्त हुआ।"   -> said instead when the internet is down
}
```

So ₹250 is said as one sentence: `before` + दो सौ पचास + `rupees` + `after`, "यूपीआई से दो सौ पचास रुपये प्राप्त हुए।"

Changes take effect on the next payment. A changed sentence is made fresh (about ₹0.07); sentences made with the old words stay in the cache but are no longer used.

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

You can listen to the voices in the Gnani docs at [docs.gnani.ai](https://docs.gnani.ai). A shop is noisy, so pick a clear voice, and listen to a few announcements before you decide.

### Add feelings with audio tags

You can put tags in angle brackets in the `say` words, for example `"after": "प्राप्त हुए। <excited> धन्यवाद!"`. The effect lasts until the next tag or the end of the sentence.

**Only these 13 tags work:**

| Kind | Tags |
|---|---|
| Laughter | `<giggle>` `<laugh>` |
| Breath | `<sigh>` `<exhales>` `<sniffles>` `<yawns>` `<coughs>` `<clears throat>` |
| Voice | `<whispers>` `<shouting>` `<excited>` |
| Pace | `<slow>` |
| Silence | `<pauses>` (about half a second) |

If you make a typo like `<exited>`, the program stops and tells you **before anything is charged**. Tags count as characters you pay for, angle brackets included, on every new sentence.

### Add another language

This needs a developer. In [announce_payment.py](announce_payment.py), `NUMBERS` holds the Hindi words for 1 to 99, plus `hundred`, `thousand` and `lakh`. Add a new entry, such as `"mr-IN"`, with the same shape, then set `language` and the `say` words in [shop.json](shop.json) to that language. **Make a copy of the file first.** **Not tested.**

### Tips for an online soundbox

- **A whole sentence sounds like a person.** Timbre 3 reads the amount with the rhythm and tone of a real sentence. Sentences built from separate word clips, as in the [offline version](../offline), always have small joins you can hear.
- **Expect about a second before the speaker can talk.** At 16 kHz the whole announcement came back in 0.8 to 1.1 seconds, and the first request of a session took 1.7 seconds while the connection opened. Make the fallback line (or any request) when the device starts, so the first real payment doesn't pay that cost.
- **Keep everything you make.** At a kirana counter the same amounts come up again and again (₹10, ₹20, a pack of milk). From the cache they play instantly and cost nothing.
- **Always have something to say.** If the internet drops, saying "यूपीआई से भुगतान प्राप्त हुआ।" still tells the shopkeeper the payment arrived. Silence makes them check their phone.

## Put it in a soundbox

This part is for whoever builds the device or app. When your payment provider confirms a payment:

1. Turn the amount into the sentence, like `sentence()` in [announce_payment.py](announce_payment.py).
2. If the cache has it, play it.
3. Otherwise send it to Timbre 3, play it, and save it.
4. If that fails because of the network, play the stored fallback line.

```python
text = sentence(paise, shop)
path = speaker.cached(text)
if path is None:
    try:
        path = speaker.live(text)            # one Timbre 3 request, about a second
    except TimbreError as err:
        if not is_outage(err):
            raise                            # a wrong key or bad request: fix it, don't hide it
        path = speaker.cached(fallback_text)
play(path)
```

- The shared client retries empty audio and a busy service up to 3 times, waiting 2, 4 and 6 seconds. At a counter that's too long: in your device code, allow one retry at most and pass a short timeout (`TimbreClient(timeout=5)`), so the fallback plays quickly.
- To start speaking even sooner, stream the audio instead of waiting for the whole file. See [Low-latency narration server](../../14-narration-server).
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
| `(Could not reach the Timbre API: ...)` and a line marked `fallback` | The internet was down for that payment, so the general line was played. | Check the connection. The next payment tries again by itself. |
| `Error: Missing field 'X' in an input file. Check that file for a missing or misspelled name.` | A name the program needs is missing from [payments.json](payments.json), such as `payments`, `id` or `amount`, or is misspelled. | Compare your file with [the blank payments file](#a-blank-payments-file). |
| `Error: shop.json needs a 'voice' field.` | A setting is missing from [shop.json](shop.json). Nothing was charged. | Add the setting it names. Every shop file needs `voice`, `language` and `say`. |
| `Error: shop.json has no 'and' line in "say". Use "" to leave it out.` | One of the eight `say` lines is missing. | Add it back. To leave an optional one out, write it as `"and": ""`. See [The words in say](#the-words-in-say-explained). |
| `Error: The 'fallback' line in shop.json can't be empty.` | `rupee`, `rupees`, `after`, `after_one` or `fallback` is empty. | Write the words for it. These five are always needed. |
| `Error: 'Shivni' is not a voice this cookbook uses. Choose one of: ...` | The voice in [shop.json](shop.json) is misspelled. Nothing was charged. | Use a name from [the 13 voices](#the-13-voices), exactly as written. |
| `Error: Add number words for ta-IN to NUMBERS first.` | The `language` in [shop.json](shop.json) has no number words yet. | Use `hi-IN`, or [add another language](#add-another-language). |
| `Error: Unknown audio tag(s) ['cheers'] ...` | A tag in [shop.json](shop.json) is misspelled or not supported. | Use only the [13 tags](#add-feelings-with-audio-tags). |
| `Error: Payment p1: "amount" must be a number without quotes or commas, like 1250 or 99.50.` | An amount is written like `"1,250"` or `"₹250"`. Nothing was charged. | Write it as a plain number: `1250`. |
| `Error: Payment p1: 10.505 has more than two digits after the decimal point.` | An amount has more than two digits for paise. | Round it to two digits, like `10.51`. |
| `Error: Payment amount_20000000: the amount must be between 0.01 and 9999999.99 rupees.` | The amount is zero, negative, or ₹1 crore or more. | Use an amount from ₹0.01 to ₹99,99,999.99. |
| `Error: Two payments have the id 'p1'. Give every payment a different id.` | Two payments share an `id`. | Give every payment a different `id`. |
| `Error: Expecting ',' delimiter: line 4 column 3 ...` (or another `Expecting ...` message) | [shop.json](shop.json) or [payments.json](payments.json) has a missing or extra comma, or a missing quote, near that line. | Compare that line with the examples in [Make it your own](#make-it-your-own). |
| `Error: 'utf-8' codec can't decode byte` | The file was saved in a format other than plain text UTF-8. | Save it again as plain text, UTF-8 (in TextEdit, choose **Format > Make Plain Text** first). |
| `Error: File not found: my_payments.json` | The program can't find your file. | Check the file is in this folder and the name after `--payments` or `--shop` matches it exactly. |
| `Retrying (1 of 3): the API sent back empty audio` | A temporary hiccup at Gnani's end. | Nothing. The program tries again by itself. |
| `.env.txt` instead of `.env` (Windows) | Notepad added `.txt` when saving. | Run `ren .env.txt .env` in the terminal. |
| A word sounds wrong or is read like English | The word is Hindi typed in English letters. | Write Hindi in Hindi script. See [Which languages does this work with?](#which-languages-does-this-work-with) |

## How it works, in one picture

```mermaid
flowchart LR
  P[payment amount] --> S[Write the sentence<br/>in Hindi words]
  S --> C{Said before?}
  C -- yes --> K[Play the<br/>cached copy]
  C -- no --> T[Timbre 3,<br/>whole sentence]
  T --> M[Trim, set loudness,<br/>save to cache]
  M --> A[announcements/*.wav]
  K --> A
  T -. internet down .-> F[Play the<br/>fallback line]
  F --> A
```

Reading it left to right:

1. **Payment amount.** An amount comes in: from [payments.json](payments.json), from `--amount`, or, in a real soundbox, from the payment.
2. **Write the sentence in Hindi words.** ₹12,050.50 becomes "यूपीआई से बारह हज़ार पचास रुपये और पचास पैसे प्राप्त हुए।"
3. **Said before?** The program looks for that exact sentence in the cache.
4. **Play the cached copy** if it's there: instant and free.
5. **Timbre 3, whole sentence.** Otherwise the sentence goes to Gnani's service in one request.
6. **Trim, set loudness, save to cache.** The quiet start and end are cut, every announcement is set to the same loudness, and the result is saved for next time.
7. **announcements/*.wav** One file per payment.
8. **Play the fallback line** if the request fails because the internet is down.

## For developers: how the code works

Everything is in one file, [announce_payment.py](announce_payment.py). The main pieces:

| Part of the file | What it does |
|---|---|
| `timbre-client` block (top) | A small client for the Timbre 3 REST API, shared by every cookbook. It retries empty audio and fixes the WAV header. The same block is used in the other Timbre cookbooks, so if you change it, change it there too. |
| [dry_run.py](dry_run.py) (separate file) | Swaps `requests.post` for a fake that returns a beep as long as the text, runs `announce_payment.py` unchanged, logs every request to `out/dry_run_requests.json` and prints the billable character count. |
| `RATE`, `AUDIO` | The output format: 16 kHz mono WAV, for a small speaker and a quick download. |
| `ALLOWED_TAGS`, `check_tags()`, `check_voice()` | The 13 supported tags and the 13 voices, checked before any paid request. |
| `NUMBERS`, `number_words()`, `sentence()` | Hindi words for 1 to 99, and an amount turned into one sentence, Indian style (lakh, thousand, hundred). |
| `load_shop()`, `to_paise()` | Read and check `shop.json` and each amount. |
| `tidy()` | Cut the quiet start and end, and anything after a long silence; set every announcement to the same loudness. |
| `Speaker` | The cache (`cached()`), one live request (`live()`, timed), and the cache index. |
| `is_outage()`, `main()` | Play the fallback on a network failure, but stop on a wrong key or bad request. |

### Write the sentence

Amounts are handled in paise, so `12050.50` becomes `1205050` with no floating-point surprises. Rupees are split the Indian way, lakh, then thousand, then hundred, then the rest:

```python
lakh, thousand, hundred, rest = n // 100000, n // 1000 % 100, n // 100 % 10, n % 100
```

`rupee` and `after_one` exist because Hindi agrees with the number: "एक रुपया प्राप्त हुआ" but "दो रुपये प्राप्त हुए".

### One request per new sentence

The cache key is the voice, the language and the exact sentence, so changing any of them makes a new announcement instead of playing an old one:

```python
key = f"{self.shop['voice']}|{self.shop['language']}|{text}"
return self.dir / (hashlib.sha1(key.encode("utf-8")).hexdigest()[:16] + ".wav")
```

`live()` times the request from sending to having the whole file, which is how long a speaker has to wait. The result is trimmed and levelled by `tidy()` before it's cached:

- Quiet is measured relative to the clip's own loudest moment (about 24 dB below it), so a soft breath at the end is cut.
- Anything after 0.8 s of silence is cut: a short request can come back with its words said twice, or with a faint noise long after the sentence ends.
- Every announcement is set to the same loudness, so a ₹20 and a ₹1,00,000 sound equally loud.

### Fall back only on a network failure

```python
def is_outage(err: TimbreError) -> bool:
    return not str(err).startswith("Timbre API returned 4")
```

A dropped connection or a busy service plays the fallback line. A `401`, `403` or other `4xx` stops the program, because a wrong key would otherwise hide behind the fallback for every payment.

You get:

- `out/online/announcements/`: one WAV per payment.
- `out/online/cache/`: every sentence made so far, plus `index.json`.

### Command-line options

| Option | Default | Meaning |
|---|---|---|
| `--shop` | `shop.json` | The shop's settings |
| `--payments` | `payments.json` | The payments to announce |
| `--amount` | none | Announce this one amount instead of the payments file |
| `--out` | `out/online` | Where to save `announcements/` and `cache/` |

Defaults are found next to the script, so it runs from any folder.

## Cost

Gnani charges ₹18 per 10,000 characters, and tags count as characters (angle brackets included). You pay for each **new** sentence:

- **The sample:** 348 characters, about ₹0.63: eight sentences averaging 40 characters, plus the 29-character fallback line, made once.
- **Each new amount:** about 40 characters, about ₹0.07.
- **An amount said before:** nothing. It comes from the cache.

For example, a shop taking 100 payments a day at 100 different amounts pays about ₹7 a day, about ₹216 a month. In practice many amounts repeat (₹10, ₹20, ₹50), so it pays less, and it pays less every week as the cache fills. If that's more than you want to pay, the [offline version](../offline) pays about ₹15 once and nothing per payment. [Step 4](#step-4-test-it-for-free) tells you the exact count before you spend anything.

Rates are from [app.gnani.ai](https://app.gnani.ai) as of 25 Nov 2026 and can change, so check there before you plan a budget.

> **Last tested:** 30 Nov 2026 with `timbre-v3.0`, Python 3.14.

## Next steps

Other Timbre cookbooks that build on this one:

- **Payment soundbox for small shops: offline**, for a soundbox that needs no internet and costs nothing per payment
- **Low-latency narration server**, to stream the audio so the speaker starts talking before the whole sentence arrives
- **Smart-home announcements**, for another speaker that caches what it says

<details>
<summary><strong>Full script</strong> (the whole of announce_payment.py, for reading on the web)</summary>

```python announce_payment.py
"""Online payment soundbox: speak each UPI payment as one whole sentence with Timbre 3, the moment it arrives.

Announce the sample payments (about 340 billable characters):
    python3 announce_payment.py --payments payments.json --out out/online
Announce one amount:
    python3 announce_payment.py --amount 1250.50
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import shutil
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
# and a smaller file comes back faster over a shop's mobile connection.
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
SAY_KEYS = ("before", "rupee", "rupees", "and", "paise", "after", "after_one", "fallback")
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
    for key in ("voice", "language", "say"):
        if key not in shop:
            raise ValueError(f"{path.name} needs a '{key}' field.")
    check_voice(shop["voice"])
    if shop["language"] not in NUMBERS:
        raise ValueError(f"Add number words for {shop['language']} to NUMBERS first.")
    for key in SAY_KEYS:
        if not isinstance(shop["say"].get(key), str):
            raise ValueError(f"{path.name} has no '{key}' line in \"say\". Use \"\" to leave it out.")
    for key in ("rupee", "rupees", "after", "after_one", "fallback"):
        if not shop["say"][key].strip():
            raise ValueError(f"The '{key}' line in {path.name} can't be empty.")
    for text in shop["say"].values():
        check_tags(text)
    return shop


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
    return " ".join(x.strip() for x in parts if x.strip())


def rupees_label(paise: int) -> str:
    """₹12,050.50 in the Indian grouping, for the console."""
    rupees, p = divmod(paise, 100)
    s = str(rupees)
    head, tail = s[:-3], s[-3:]
    head = ",".join([head[max(0, i - 2):i] for i in range(len(head), 0, -2)][::-1]) if head else ""
    return f"₹{head + ',' if head else ''}{tail}.{p:02d}"


# ---------------------------------------------------------------------------
# Audio: trim and level each sentence, so every announcement sounds the same size
# ---------------------------------------------------------------------------
EDGE = 0.03  # silence kept at each end, so word endings aren't clipped
LEVEL = 3500  # every announcement is set to the same loudness
REPEAT_GAP = 0.8  # a short sentence never has this much silence inside it


def read_wav(path: Path) -> array:
    with wave.open(str(path), "rb") as w:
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


def tidy(samples: array) -> array:
    """Cut the quiet start and end (relative to the loudest moment), then set the loudness.

    Anything after REPEAT_GAP of silence is cut too: a request can come back with its words
    said twice, or with a faint noise long after the sentence ends.
    """
    win = RATE // 100
    energy = [sum(s * s for s in samples[i:i + win]) / win for i in range(0, len(samples) - win + 1, win)]
    if not energy or max(energy) == 0:
        return samples
    loud = [k for k, e in enumerate(energy) if e > max(energy) * 0.004]  # about 24 dB below the peak
    end = loud[0]
    for k in loud[1:]:
        if k - end > REPEAT_GAP * 100:
            break
        end = k
    keep = int(EDGE * RATE)
    samples = samples[max(0, loud[0] * win - keep):min(len(samples), (end + 1) * win + keep)]
    voiced = [e for e in energy if e > max(energy) * 0.1]
    gain = min(LEVEL / (sum(voiced) / len(voiced)) ** 0.5, 30000 / (max(abs(s) for s in samples) or 1))
    return array("h", (max(-32767, min(32767, int(s * gain))) for s in samples))


# ---------------------------------------------------------------------------
# Speak: from the cache if this sentence was said before, otherwise live
# ---------------------------------------------------------------------------
class Speaker:
    def __init__(self, shop: dict, out: Path):
        self.shop, self.dir = shop, out / "cache"
        self.index_path = self.dir / "index.json"
        self.index = json.loads(self.index_path.read_text(encoding="utf-8")) if self.index_path.exists() else {}
        self.client = TimbreClient()
        self.billable, self.waits = 0, []

    def path_for(self, text: str) -> Path:
        key = f"{self.shop['voice']}|{self.shop['language']}|{text}"
        return self.dir / (hashlib.sha1(key.encode("utf-8")).hexdigest()[:16] + ".wav")

    def cached(self, text: str) -> Path | None:
        path = self.path_for(text)
        return path if self.index.get(path.name) == text and path.exists() else None

    def live(self, text: str) -> Path:
        path = self.path_for(text)
        start = time.monotonic()
        self.client.synthesize(text, voice=self.shop["voice"], language=self.shop["language"],
                               model=MODEL, audio_config=AUDIO, output_file=path)
        self.waits.append(time.monotonic() - start)  # how long the shop waits before the speaker can talk
        self.billable += len(text)
        write_wav(path, tidy(read_wav(path)))
        self.index[path.name] = text
        self.save()
        return path

    def save(self) -> None:
        self.dir.mkdir(parents=True, exist_ok=True)
        self.index_path.write_text(json.dumps(self.index, ensure_ascii=False, indent=2), encoding="utf-8")


def is_outage(err: TimbreError) -> bool:
    """Network trouble or a busy service: play the fallback. A wrong key or bad request: stop."""
    return not str(err).startswith("Timbre API returned 4")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--shop", type=Path, default=HERE / "shop.json")
    parser.add_argument("--payments", type=Path, default=HERE / "payments.json")
    parser.add_argument("--amount", type=float, help="announce one amount instead of the payments file")
    parser.add_argument("--out", type=Path, default=HERE / "out/online")
    args = parser.parse_args()

    shop = load_shop(args.shop)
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

    speaker = Speaker(shop, args.out)
    fallback_text = shop["say"]["fallback"].strip()
    if not speaker.cached(fallback_text):  # made once, so there's always something to say if the network drops
        speaker.live(fallback_text)
        speaker.waits.pop()
        print(f"  Saved the fallback line: {fallback_text}")

    counts = {"live": 0, "cached": 0, "fallback": 0}
    for p in payments:
        text = sentence(p["paise"], shop)
        path, wait = speaker.cached(text), 0.0
        how = "cached"
        if path is None:
            try:
                path = speaker.live(text)
                how, wait = "live", speaker.waits[-1]
            except TimbreError as err:
                if not is_outage(err):
                    raise
                how, path, text = "fallback", speaker.cached(fallback_text), fallback_text
                print(f"  ({err})")
        counts[how] += 1
        dest = args.out / "announcements" / f"{p['id']}.wav"
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(path, dest)
        with wave.open(str(dest)) as w:
            seconds = w.getnframes() / w.getframerate()
        print(f"  {p['id']:<6} {rupees_label(p['paise']):>15}  {how:<8} {wait:>4.2f}s wait  {seconds:>4.1f}s  {text}")

    average = sum(speaker.waits) / len(speaker.waits) if speaker.waits else 0.0
    print(f"Announced {len(payments)} payment(s): {counts['live']} live, {counts['cached']} cached, "
          f"{counts['fallback']} fallback. Average wait for a live one: {average:.2f} s. "
          f"Saved to {args.out / 'announcements'}. Billable characters: {speaker.billable}")


if __name__ == "__main__":
    run(main)
```

</details>
