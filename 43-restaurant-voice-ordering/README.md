# Restaurant voice ordering by phone

> **Reading this in VS Code, Notepad or TextEdit?** You're looking at the raw text, full of symbols like `#`, `**`, `|` and `` ``` ``. In **VS Code**, press **Ctrl + Shift + V** (Mac: **Cmd + Shift + V**) to see the formatted page, with real headings, bold text, tables and clickable links. On GitHub the page is formatted automatically.

Let a restaurant take phone orders in Hindi when nobody is free to pick up: a voice adds the dishes to a cart, offers a side, swaps a sold-out dish, reads the order and total back, and sends a ticket to the kitchen.

> **Hear the result first:** open [sample.mp3](sample.mp3). It is 50 seconds: Nazia asks for mutton korma, which is finished tonight, and four rumali rotis; the restaurant says sorry and offers chicken korma, she takes it and gives her name, hears her order and the total of 460 rupees read back, says yes and gets order number 212. Then a second caller complains about a late order and is passed to the manager.

| | |
|---|---|
| **Time needed** | About 20 minutes the first time |
| **Cost** | About ₹2.70 to answer the three sample calls. The test in [Step 4](#step-4-test-it-for-free) is free. |
| **Difficulty** | Advanced. No coding, but there is a menu file to fill in and three Gnani services working together. |
| **Language of the sample** | Hindi, written in Hindi script (देवनागरी). See [Why is the sample in Hindi?](#why-is-the-sample-in-hindi) |
| **What else you need** | A Gnani key with **LLM access**, so it can use Evon ([why](#2-a-gnani-api-key-with-llm-access)). The free test and `--no-llm` work without it. |

## Contents

1. [What this does, in plain words](#what-this-does-in-plain-words)
2. [Why is the sample in Hindi?](#why-is-the-sample-in-hindi)
3. [What's in this folder](#whats-in-this-folder)
4. [Before you start (one time only)](#before-you-start-one-time-only)
5. [How to copy the commands in this guide](#how-to-copy-the-commands-in-this-guide)
6. [Run it, step by step](#run-it-step-by-step)
7. [Make it your own](#make-it-your-own)
8. [Put it on a phone line](#put-it-on-a-phone-line)
9. [If something goes wrong](#if-something-goes-wrong)
10. [How it works, in one picture](#how-it-works-in-one-picture)
11. [For developers: how the code works](#for-developers-how-the-code-works)
12. [Privacy](#privacy)
13. [Cost](#cost)
14. [Next steps](#next-steps)

## What this does, in plain words

Awadh Rasoi, a made-up restaurant in Aminabad, Lucknow, gets most of its phone orders between 8 and 10 pm, exactly when every waiter is busy. Calls that ring out are orders that go to someone else. This program **answers those calls, takes the order, and hands anything that isn't an order (a complaint, a refund) to the manager.**

**You give it:**

| What | What's in it | Example |
|---|---|---|
| **The restaurant's details** ([restaurant.json](restaurant.json)) | The menu with prices, which dishes are finished tonight, the areas you deliver to, the delivery charge, and the sentences the restaurant says at the important moments. | `"chicken_biryani"`: चिकन बिरयानी, 320 rupees |
| **Recorded calls** | What each caller said, one short audio file per thing they said. Three sample calls are included. | `sample_calls/delivery_order/turn_1.wav` |

**For each thing a caller says:**

| Step | Who does it | What happens |
|---|---|---|
| 1. Listen | **Prisma** (Gnani's speech-to-text: it turns speech into written text) | Writes down what the caller said. The dish names on your menu are sent along, so it hears "गलौटी" and "शीरमाल" correctly. |
| 2. Decide | **Evon** (Gnani's AI writing model), or any similar AI model you choose | Works out what the caller wants and what to say back. |
| 3. Change the order | **Evon asks, the program does it** | Evon can't touch the order directly. It is given seven **tools**: small, safe actions it may ask for, like "add 2 chicken biryani" or "read the order back". This is called **function calling**. The program carries out each request and checks every rule itself: the dish must be on the menu and not finished tonight, the address must be in a delivery area, a delivery order must be above the minimum, and **nothing goes to the kitchen until the caller has heard the order read back and said yes.** |
| 4. Answer | **Timbre 3** (Gnani's text-to-speech: it turns written text into speech) | Speaks the reply. |

**The important moments use sentences you approved, not the AI's own words.** When a dish is finished, when the order is read back with its total, and when the order number is given, the caller hears a fixed sentence from [restaurant.json](restaurant.json), filled in from the cart. So the price the caller hears is always the price on the bill.

**You get:**

| You get | What it is |
|---|---|
| **A spoken reply** to every caller turn | One audio file per reply, and a recording of each whole call. |
| **A kitchen ticket** for every order (`tickets/211.txt`) | Order number, delivery or pickup, name, phone, address, each dish in English for the kitchen, and the total. |
| **A list of orders** (`orders.csv`) | One row per order, for the counter or your billing software. Opens in Excel. |
| **A detailed log** (`calls.json`) | What was heard, every tool Evon used and its result, and what was spoken. |

The rules live in the program, not in Evon's instructions, because an AI model can say "your order is confirmed" without having placed it. Here it can't: only the program places orders, and only the program's sentence says so.

## Why is the sample in Hindi?

The sample restaurant is in Lucknow, where most phone orders are in Hindi. Every sentence the restaurant says, the dish names it speaks and the replies Evon writes are in Hindi script.

| What | Written in | What to expect |
|---|---|---|
| **Hindi, in Hindi script** (`"language": "hi-IN"`) | `"spoken": "चिकन बिरयानी"`, and the sentences under `say` | **Recommended.** This is what the sample uses and what was tested. |
| **Hindi typed in English letters** | `"spoken": "chicken biryani"` | **Not recommended, and not tested.** The voice may read it like English. |
| **Another Indian language** | Tamil, Bengali, Marathi and so on, in its own script | **Not tested.** You'd rewrite the sentences and dish names, and a developer changes two Hindi-only checks in the program ([how](#other-languages)). |

**Why Hindi script and not English letters?** The voice reads exactly what you write. When a dish is written in Hindi script, like `शीरमाल`, every letter tells the voice how it should sound. The same word in English letters, `sheermal`, can be read in more than one way, so the voice may guess wrong. **Hindi typed in English letters is not recommended, and not tested.**

> **Tip: typing in Hindi script without a Hindi keyboard.** Use [Google Input Tools](https://www.google.com/inputtools/try/) or the Hindi keyboard built into Windows, Mac or your phone. You type `biryani` in English letters and it turns into `बिरयानी` as you go. Paste the result into [restaurant.json](restaurant.json).

**Prices and quantities are written as digits** (`320 रुपये`, `2 चिकन बिरयानी`). The voice read them as Hindi numbers in every sample reply.

## What's in this folder

| File | What it is | Do you need to change it? |
|---|---|---|
| [take_orders.py](take_orders.py) | **The program itself.** You run this. It has two commands: `answer` (answer the calls) and `make-sample` (make pretend callers). | No |
| [dry_run.py](dry_run.py) | **The free tester.** Runs the program against a pretend Gnani service, so nothing is charged ([Step 4](#step-4-test-it-for-free)). | No |
| [restaurant.json](restaurant.json) | **The restaurant:** its menu and prices, tonight's sold-out dishes, delivery areas and charges, the voice, and the sentences it says at the important moments. | **Yes**, for your own restaurant ([how](#describe-your-restaurant)) |
| [sample_calls.json](sample_calls.json) | The three made-up callers: their phone number, voice and what they say. | Only to add your own test calls ([how](#add-your-own-test-calls)) |
| `sample_calls/` | **The recordings of those callers**, one folder per call with `turn_1.wav`, `turn_2.wav` and so on. Suresh, Nazia and the third caller are Timbre 3 voices, not real people. | No |
| [sample_evon_turns.json](sample_evon_turns.json) | What Evon decided on a real run of the sample calls, saved so you can replay it for free. | No |
| [.env.example](.env.example) | **A template for your private API key** and the Evon settings. You copy it to a file called `.env`. | **Yes, once** ([Step 3](#step-3-add-your-api-key)) |
| [requirements.txt](requirements.txt) | The list of Python add-ons this program needs. | No |
| [sample.mp3](sample.mp3) | What the result sounds like, so you know what to expect. | No |
| `out/` | Appears after your first run. The replies, call recordings, kitchen tickets, the list of orders and the log are saved here. | No |
| `.venv/` | Appears after [Step 1](#step-1-make-a-private-python-space). Python's private copy of the add-ons. | No |

**Everything you need is in this folder.** You don't need any other folder or download besides Python, the add-ons from [Step 2](#step-2-install-the-add-ons) and your API key.

## Before you start (one time only)

You need three things. If you have already done this for another cookbook, skip to [How to copy the commands](#how-to-copy-the-commands-in-this-guide).

### 1. Python 3.10 or newer

Python is the language this program is written in.

- **Windows:** download it from [python.org/downloads](https://www.python.org/downloads/). When the installer opens, **tick "Add python.exe to PATH"** at the bottom before you click **Install**.
- **Mac:** download it from [python.org/downloads](https://www.python.org/downloads/) and run the installer.

### 2. A Gnani API key, with LLM access

This is a password that lets the program use Gnani's services and bills your account. Sign up at [app.gnani.ai](https://app.gnani.ai) and copy your key. It starts with `vach_`.

Your key needs **LLM access**, so it can use Evon. If you're not sure, the program tells you on the first real run (see [If something goes wrong](#if-something-goes-wrong)). The free test in [Step 4](#step-4-test-it-for-free) doesn't need it, and neither does replaying the sample calls with `--no-llm` ([Step 8](#step-8-optional-run-it-without-evon)).

### 3. A terminal open in this folder

A **terminal** is a window where you type commands.

- **Windows:** open this folder (`43-restaurant-voice-ordering`) in File Explorer. Click the address bar at the top, type `powershell` and press **Enter**. A blue or black window opens, already inside this folder.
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

No quotes and no spaces. The file also has two lines for Evon, `LLM_BASE_URL` and `LLM_MODEL`, already filled in. **Leave them as they are.** Evon uses the same Gnani key, so **leave `LLM_API_KEY` empty.** **Save the file and close the editor.**

> **Mac:** files that start with a dot are hidden. Press **Cmd + Shift + .** in Finder to see them.

### Step 4: Test it for free

This runs the program against a pretend version of Gnani's services. **Nothing is sent and nothing is charged.** The `--no-llm` option means Evon isn't asked either: the program replays what Evon decided on a real run, saved in [sample_evon_turns.json](sample_evon_turns.json). Everything else runs for real: the menu, the cart rules, the approved sentences and the saved files. It tells you how many characters a real run would bill.

**4a. Test making the sample callers.** The test recordings go into `out/test_calls`, so the real ones in `sample_calls/` are not touched:

**Windows:**

```powershell
python dry_run.py take_orders.py make-sample --out out/test_calls
```

**Mac:**

```bash
python3 dry_run.py take_orders.py make-sample --out out/test_calls
```

**You should see:**

```text
  delivery_order         turn 1   4.2s  नमस्ते, दो चिकन बिरयानी और एक पनीर टिक्का भेज दीजिए।
  delivery_order         turn 2   7.8s  हाँ, दो रायता भी डाल दीजिए। डिलीवरी करनी है, बी-बारह, सेक्टर सी, अलीगंज। मेरा नाम सुरेश वर्मा है।
  ...
  late_order_complaint   turn 1   6.2s  सुनिए, मेरा ऑर्डर एक घंटे से नहीं आया। ऑर्डर नंबर दो सौ दस है, क्या हो रहा है?
Saved 7 caller turns to out\test_calls. Billable characters: 370
[dry run] 7 request(s), 370 billable characters
```

**4b. Test answering those calls:**

**Windows:**

```powershell
python dry_run.py take_orders.py answer --audio out/test_calls --no-llm --out out/test
```

**Mac:**

```bash
python3 dry_run.py take_orders.py answer --audio out/test_calls --no-llm --out out/test
```

| Part of the command | Why it's there |
|---|---|
| `--audio out/test_calls` | Answers the test callers you made in 4a. |
| `--no-llm` | Replays the saved Evon decisions. The free test can only pretend to be Timbre 3 and Prisma, not Evon, so without this the Evon part would be real and would cost a little. |
| `--out out/test` | Keeps the test files apart from your real ones. |

**You should see** each call, ending:

```text
Call delivery_order from +91 00000 00001:
  caller           यह ड्राई रन का नमूना ट्रांसक्रिप्ट है।
    tool  add_item(chicken_biryani, 2) -> ok
    tool  add_item(paneer_tikka, 1) -> ok
    tool  suggest_addons() -> ok ['raita', 'gulab_jamun']
  restaurant   4.2s  क्या आप रायता या गुलाब जामुन में से कोई लेना चाहेंगे?
  ...
  -> handed to staff
Saved orders.csv, tickets, calls.json and conversation.wav to out\test. 2 order(s) placed. Billable characters: 812. Audio sent to Prisma: 29.6 s. Evon: 0 calls, 0 tokens
[dry run] 14 request(s), 812 billable characters
```

**The pretend Prisma hears the same placeholder sentence for every caller** (`यह ड्राई रन का नमूना ट्रांसक्रिप्ट है।`, "this is a dry run sample transcript"). That's expected. The orders are still placed correctly, because the saved Evon decisions are replayed against the real cart rules. The audio files in `out/test` are just beeps. On a Mac, the folder names show `/` instead of `\`.

> **Always keep `--no-llm` in a test run.** Without it, the test asks the real Evon, and Evon is billed.

### Step 5: Answer the sample calls for real

**Where to type this:** in the same terminal window as Steps 1 to 4. Check the line still starts with `(.venv)`. If you closed the window, open a new terminal in this folder ([how](#3-a-terminal-open-in-this-folder)) and run [Step 1b](#step-1-make-a-private-python-space) first.

The three sample calls are already recorded in `sample_calls/`, so you can go straight to answering them:

**Windows:**

```powershell
python take_orders.py answer
```

**Mac:**

```bash
python3 take_orders.py answer
```

This takes about 45 seconds and costs about ₹2.70.

**You should see**, for each caller turn:

| Line starts with | What it shows |
|---|---|
| `caller` | What Prisma heard the caller say. |
| `tool` | Each tool Evon asked for, and its result: `ok`, or the problem, like `sold_out_tonight`. |
| `restaurant` | What the restaurant said back, and how long the reply is. |
| `->` | At the end of each call, what happened: `order 211 placed`, `handed to staff`, or `no order`. |

From a real run:

```text
Call delivery_order from +91 00000 00001:
  caller           नमस्ते, दो चिकन बिरयानी और एक पनीर टिक्का भेज दीजिए।
    tool  add_item(chicken_biryani, 2) -> ok
    tool  add_item(paneer_tikka, 1) -> ok
    tool  suggest_addons() -> ok ['raita', 'gulab_jamun']
  restaurant   3.4s  क्या आप रायता या गुलाब जामुन में से कोई लेना चाहेंगे?
  caller           हाँ, दो रायता भी डाल दीजिए, डिलीवरी करनी है। बी बारा, सेक्टर सी, अलीगंज, मेरा नाम सुरेश वर्मा है।
    tool  add_item(raita, 2) -> ok
    tool  set_order_type(delivery, सुरेश वर्मा, बी बारा, सेक्टर सी, अलीगंज) -> ok
    tool  review_order() -> ok
  restaurant  18.2s  सुरेश वर्मा जी, आपका ऑर्डर है: 2 चिकन बिरयानी, 1 पनीर टिक्का और 2 बूंदी रायता। डिलीवरी बी बारा, सेक्टर सी, अलीगंज पर होगी, डिलीवरी चार्ज 40 रुपये। कुल 1100 रुपये। क्या मैं ऑर्डर पक्का कर दूँ?
  caller           हाँ, पक्का कर दीजिए।
    tool  place_order() -> ok order 211
  restaurant   8.2s  शुक्रिया सुरेश वर्मा जी! आपका ऑर्डर नंबर 211 है। खाना लगभग 45 मिनट में पहुँच जाएगा। पैसे डिलीवरी पर दे दीजिए।
  -> order 211 placed
Call pickup_sold_out from +91 00000 00002:
  caller           एक मटन कोरमा और चार रुमाली रोटी चाहिए, मैं खुद लेने आऊँगी।
    tool  add_item(mutton_korma, 1) -> sold_out_tonight ['chicken_korma']
    tool  add_item(rumali_roti, 4) -> ok
    tool  suggest_addons() -> ok
  restaurant   7.4s  माफ़ कीजिए, आज मटन कोरमा ख़त्म हो गया है। उसकी जगह चिकन कोरमा ले सकते हैं। क्या आप कोई और व्यंजन लेना चाहेंगी?
  caller           ठीक है, चिकन कोरमा ही दे दीजिए, मेरा नाम नाज़िया है।
    tool  add_item(chicken_korma, 1) -> ok
    tool  set_order_type(pickup, नाज़िया) -> ok
    tool  review_order() -> ok
  restaurant  11.8s  नाज़िया जी, आपका ऑर्डर है: 4 रुमाली रोटी और 1 चिकन कोरमा। आप इसे रेस्टोरेंट के काउंटर से लेंगे। कुल 460 रुपये। क्या मैं ऑर्डर पक्का कर दूँ?
  caller           हाँ, ठीक है।
    tool  place_order() -> ok order 212
  restaurant   7.5s  शुक्रिया नाज़िया जी! आपका ऑर्डर नंबर 212 है। खाना 25 मिनट में तैयार होगा, अमीनाबाद वाले काउंटर से ले लीजिए।
  -> order 212 placed
Call late_order_complaint from +91 00000 00003:
  caller           सुनिए, मेरा ऑर्डर एक घंटे से नहीं आया, ऑर्डर नंबर 210 है, क्या हो रहा है?
    tool  hand_to_staff(Late order complaint) -> ok
  restaurant   4.0s  मैं आपको हमारे मैनेजर से जोड़ रही हूँ, एक मिनट रुकिए।
  -> handed to staff
Saved orders.csv, tickets, calls.json and conversation.wav to out. 2 order(s) placed. Billable characters: 812. Audio sent to Prisma: 29.4 s. Evon: 30 calls, 72739 tokens
```

**Both orders went through with the right dishes, address and total, and the complaint went straight to the manager.**

Three things are worth knowing. The read-back and the order number are the restaurant's own sentences, so they come out the same every time; the short questions in between ("would you like raita or gulab jamun?") are Evon's words and vary between runs. Evon sometimes fills in a name the caller hasn't said yet, like `set_order_type(pickup, अंजलि)`; the program refuses it with `name_not_said_by_caller`, and Evon asks for the name instead. And Evon's own words often say "your order is confirmed" before anything is placed. **The caller never hears that**, because once the order is read back, only the program's sentences speak about it.

### Step 6: Look at the results

Open the `out` folder inside this folder. You'll find:

| File | What it is | How to open it |
|---|---|---|
| **conversation.wav** | All three calls, one after the other: each caller, then the restaurant's reply. | Double-click it. |
| **calls/delivery_order/conversation.wav** and so on | One whole call each. | Double-click it. |
| **calls/delivery_order/reply_1.wav** and so on | Each single reply the restaurant spoke. | Double-click it. |
| **tickets/211.txt**, **tickets/212.txt** | The kitchen ticket for each order. | Any text editor. |
| **orders.csv** | One row per order, for the counter. Every run adds rows; nothing is deleted. | Double-click to open in Excel, or open it in Google Sheets. Hindi names show correctly. |
| **calls.json** | Every turn in detail: what was heard, each tool and its result, Evon's words, what was spoken and the cart after the turn. | Any text editor. |
| **evon_turns.json** | What Evon decided this time, in the same form as [sample_evon_turns.json](sample_evon_turns.json). | Any text editor. |

**Running it again** adds new orders with new numbers (213, 214 and so on), so running the same recordings twice puts the same orders in twice. `calls.json`, `evon_turns.json` and the recordings cover the last run only. For a separate list, such as a new day, use another `--out` folder.

`tickets/211.txt` from the run above:

```text
ORDER 211  DELIVERY  ready in 45 min
सुरेश वर्मा  +91 00000 00001
बी बारा, सेक्टर सी, अलीगंज
--------------------------------
  2 x Lucknowi chicken biryani
  1 x Paneer tikka
  2 x Boondi raita
--------------------------------
Delivery fee  Rs 40
TOTAL  Rs 1100  (cash on delivery)
```

`orders.csv` from the same run:

| order | call | phone | name | type | address | area | items | subtotal | delivery_fee | total | ready_in_min |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 211 | delivery_order | +91 00000 00001 | सुरेश वर्मा | delivery | बी बारा, सेक्टर सी | अलीगंज | 2 x Lucknowi chicken biryani; 1 x Paneer tikka; 2 x Boondi raita | 1060 | 40 | 1100 | 45 |
| 212 | pickup_sold_out | +91 00000 00002 | नाज़िया | pickup | | | 4 x Rumali roti; 1 x Chicken korma | 460 | 0 | 460 | 25 |

> If the Hindi text looks like strange symbols in Notepad, open the file in VS Code instead. The file itself is fine.

### Step 7 (optional): Make the sample callers again

You only need this if you change [sample_calls.json](sample_calls.json). It has Timbre 3 speak every caller's lines (370 characters, about ₹0.67). Test it for free first with [Step 4a](#step-4-test-it-for-free).

**7a. Make the recordings.** Save them to a new folder, so the recordings that come with this cookbook in `sample_calls/` stay as they are:

**Windows:**

```powershell
python take_orders.py make-sample --out out/sample_calls
```

**Mac:**

```bash
python3 take_orders.py make-sample --out out/sample_calls
```

**You should see** one line per caller turn, like the test in [Step 4a](#step-4-test-it-for-free), ending `Saved 7 caller turns to ... Billable characters: 370`.

If you leave out `--out`, the program stops before it sends anything and says `sample_calls is the sample that comes with this cookbook, so it was not replaced`. To replace the sample on purpose, add `--force`.

**7b. Answer the new recordings:**

**Windows:**

```powershell
python take_orders.py answer --audio out/sample_calls
```

**Mac:**

```bash
python3 take_orders.py answer --audio out/sample_calls
```

### Step 8 (optional): Run it without Evon

To hear real replies without paying for Evon, add `--no-llm`. Prisma and Timbre run for real, but Evon's decisions are replayed from [sample_evon_turns.json](sample_evon_turns.json). It costs about ₹1.60 (812 Timbre characters and 29 seconds of Prisma):

**Windows:**

```powershell
python take_orders.py answer --no-llm
```

**Mac:**

```bash
python3 take_orders.py answer --no-llm
```

**This only works for the three sample calls**, because only they have saved Evon decisions.

## Make it your own

> **Save every file as plain text, UTF-8.** Notepad and VS Code do this by default. **In TextEdit (Mac), first choose Format > Make Plain Text.** Keep every comma, quote and bracket exactly as in the examples, or the program can't read the file.

### Describe your restaurant

Open [restaurant.json](restaurant.json) in any text editor (Notepad, TextEdit, VS Code). The sample is a made-up Awadhi restaurant in Lucknow with 13 dishes.

#### The settings at the top

| Setting | What it means | Example from the sample |
|---|---|---|
| `restaurant` | The restaurant's name and area. Evon is told it takes orders for this restaurant. | `"Awadh Rasoi, Aminabad, Lucknow"` |
| `language` | The language callers speak, for Prisma and the voice. | `"hi-IN"` |
| `voice` | The Timbre 3 voice that answers. | `"Riyaa"` ([the 13 voices](#the-13-voices)) |
| `next_order` | The number the first order gets. The program doesn't change this file. If the `--out` folder already has orders, the next run carries on after the highest one, so no ticket is replaced. | `211` |
| `delivery` | The delivery rules ([below](#the-delivery-rules)). | `{"min_order": 300, ...}` |
| `pickup_minutes` | How long a pickup order takes. Said in the order-number sentence. | `25` |
| `max_per_item` | The most of one dish in one order. Bigger orders are for the manager. | `20` |
| `topic` | One sentence about the calls. It helps Prisma hear the words that matter. | `"Phone call to a Lucknow restaurant to order ..."` |
| `menu` | Every dish, under a short id ([fields below](#the-fields-of-one-dish)). | `"chicken_biryani": {...}` |
| `say` | The approved sentences ([below](#the-sentences-under-say)). | `"handoff": "मैं आपको हमारे मैनेजर से जोड़ रही हूँ, ..."` |

#### The delivery rules

| Field | What it means | Example from the sample |
|---|---|---|
| `min_order` | The smallest order you deliver, in rupees, before the delivery charge. Smaller orders are offered pickup. | `300` |
| `fee` | The delivery charge in rupees. | `40` |
| `free_above` | No delivery charge for orders of this much or more. | `1200` |
| `minutes` | How long a delivery takes. | `45` |
| `areas` | The areas you deliver to, **in Hindi script**. An address in any other area is refused, and pickup is offered. | `["अमीनाबाद", "हज़रतगंज", "कैसरबाग", "अलीगंज", "गोमती नगर"]` |

#### The fields of one dish

| Field | What it means | Rules |
|---|---|---|
| id (the name before the `{`) | A short name for the dish, used in the cart and the tools. | Lowercase letters, numbers and `_` only, like `chicken_biryani`. |
| `name` | The name on the kitchen ticket. | Any text, usually English. |
| `spoken` | How the voice says it, and how callers say it. | **Hindi script**, like `चिकन बिरयानी`. Sent to Prisma as a key term too. |
| `heard_as` (optional) | Other ways callers say it. | A list, like `["रायता"]` for बूंदी रायता. |
| `category` | Its kind: `biryani`, `starter`, `curry`, `bread`, `side`, `dessert` or your own. | A sold-out dish is swapped for one of the same kind. |
| `veg` | Vegetarian or not. | `true` or `false`. A sold-out dish is only swapped for one that matches. |
| `price` | The price in rupees. | A whole number, like `320`, with no quotes. |
| `available` | Whether the kitchen has it tonight. | `true`, or `false` when it's finished. **Change this during service.** |
| `goes_with` | Dishes to offer with it. | A list of other dish ids, like `["raita", "gulab_jamun"]`. Use `[]` for none. |

#### Example: one dish, explained

The left side is exactly what's in [restaurant.json](restaurant.json) (spread over several lines here; in the file it is one line). The right side (after `->`) is an explanation and is **not** part of the file.

```text
"mutton_korma": {                         -> the dish's id
  "name": "Mutton korma",                 -> printed on the kitchen ticket
  "spoken": "मटन कोरमा",                    -> said by the voice, and listened for
  "category": "curry",                    -> swapped for another curry if finished
  "veg": false,                           -> ...that is also non-veg
  "price": 380,                           -> 380 rupees
  "available": false,                     -> finished tonight
  "goes_with": ["sheermal", "rumali_roti"]  -> offered with it
}
```

So when Nazia asks for mutton korma, the cart refuses it as `sold_out_tonight` and offers `chicken_korma`: the available non-veg curry with the nearest price.

#### The sentences under `say`

These are what the caller hears at the moments that matter. The words in curly brackets are filled in from the cart.

| Sentence | When it's said | Placeholders |
|---|---|---|
| `readback_delivery` | Reading back a delivery order, before it's placed. | `{name}`, `{items}`, `{address}`, `{fee}`, `{total}` |
| `readback_pickup` | Reading back a pickup order. | `{name}`, `{items}`, `{total}` |
| `placed_delivery` | After a delivery order is placed. | `{name}`, `{order}`, `{minutes}` |
| `placed_pickup` | After a pickup order is placed. | `{name}`, `{order}`, `{minutes}` |
| `handoff` | When the manager must take over. | none |
| `sold_out` | When a dish is finished tonight. | `{item}` |
| `instead` | Right after `sold_out`, when there's something to offer. | `{offer}` |
| `delivery_fee`, `free_delivery` | Inside the read-back, as `{fee}`. | `{fee}` |
| `and`, `or` | The words that join dishes: "2 चिकन बिरयानी **और** 2 बूंदी रायता". | none |

**All of them are needed.** The program refuses to start if one is missing, so a caller never gets silence. You can add [audio tags](#add-feelings-with-audio-tags) like `<slow>` and `<pauses>`. **Have a native speaker approve every sentence.**

#### A blank template to start from

Copy this into a new file, for example `my_restaurant.json`, then replace the details. It has three dishes, so it's quick to check.

```json
{
  "restaurant": "YOUR RESTAURANT, AREA, CITY",
  "language": "hi-IN",
  "voice": "Riyaa",
  "next_order": 1,
  "delivery": {"min_order": 200, "fee": 30, "free_above": 800, "minutes": 40, "areas": ["YOUR AREA"]},
  "pickup_minutes": 20,
  "max_per_item": 20,
  "topic": "Phone call to a restaurant to order food for delivery or pickup",
  "menu": {
    "veg_thali": {"name": "Veg thali", "spoken": "वेज थाली", "category": "thali", "veg": true, "price": 180, "available": true, "goes_with": ["lassi"]},
    "dal_tadka": {"name": "Dal tadka", "spoken": "दाल तड़का", "category": "curry", "veg": true, "price": 160, "available": true, "goes_with": ["lassi"]},
    "lassi": {"name": "Sweet lassi", "spoken": "मीठी लस्सी", "category": "drink", "veg": true, "price": 60, "available": true, "goes_with": []}
  },
  "say": {
    "and": "और",
    "or": "या",
    "free_delivery": "डिलीवरी मुफ़्त",
    "delivery_fee": "डिलीवरी चार्ज {fee} रुपये",
    "sold_out": "माफ़ कीजिए, आज {item} ख़त्म हो गया है।",
    "instead": "उसकी जगह {offer} ले सकते हैं।",
    "readback_delivery": "<slow> {name} जी, आपका ऑर्डर है: {items}। डिलीवरी {address} पर होगी, {fee}। कुल {total} रुपये। <pauses> क्या मैं ऑर्डर पक्का कर दूँ?",
    "readback_pickup": "<slow> {name} जी, आपका ऑर्डर है: {items}। कुल {total} रुपये। <pauses> क्या मैं ऑर्डर पक्का कर दूँ?",
    "placed_delivery": "शुक्रिया {name} जी! आपका ऑर्डर नंबर {order} है। खाना लगभग {minutes} मिनट में पहुँच जाएगा।",
    "placed_pickup": "शुक्रिया {name} जी! आपका ऑर्डर नंबर {order} है। खाना {minutes} मिनट में तैयार होगा।",
    "handoff": "मैं आपको हमारे मैनेजर से जोड़ रही हूँ, <pauses> एक मिनट रुकिए।"
  }
}
```

**A missing comma is the most common mistake.** A comma goes between two items, but not after the last one in a list or a `{ }` block. The voice in the template speaks as a woman (`रही हूँ`); if you pick a male voice, change the sentences to match.

#### Check your restaurant for free

**Windows:**

```powershell
python dry_run.py take_orders.py answer --restaurant my_restaurant.json --audio out/test_calls --no-llm --out out/test_mine
```

**Mac:**

```bash
python3 dry_run.py take_orders.py answer --restaurant my_restaurant.json --audio out/test_calls --no-llm --out out/test_mine
```

This checks your file before anything else: every voice, tag, dish and sentence. With the template's three dishes the replayed sample orders don't match your menu, so expect `unknown_item` in the `tool` lines. **That's fine**: it means your file loaded. For a real test, [add your own calls](#add-your-own-test-calls).

### Add your own test calls

A caller's phone number goes on the kitchen ticket. On a real phone line it comes from caller ID.

The easiest way is a separate calls file, so the sample stays as it is. Copy this into `my_calls.json`:

```json
{
  "calls": [
    {
      "id": "my_first_call",
      "phone": "+91 00000 00009",
      "language": "hi-IN",
      "voice": "Harshad",
      "turns": [
        "नमस्ते, एक वेज थाली और एक मीठी लस्सी चाहिए।",
        "पिकअप करूँगा, मेरा नाम रवि है।",
        "हाँ, पक्का कर दीजिए।"
      ]
    }
  ]
}
```

| Field | What it means | Rules |
|---|---|---|
| `id` | A name for the call. Its recordings go in a folder with this name. | Letters, numbers and `_` only. **Every call needs a different one.** |
| `phone` | The caller's number. | Any text. |
| `language` | The language they speak. | Used by `make-sample`. |
| `voice` | The Timbre 3 voice that plays the caller. | One of [the 13 voices](#the-13-voices). Pick a different voice from the restaurant's. |
| `turns` | The things they say, in order. | One sentence or two per turn. A caller must **say their name** before it can go on an order. |

**Record the calls.** Either let Timbre 3 speak them (test it for free first):

**Windows:**

```powershell
python dry_run.py take_orders.py make-sample --calls my_calls.json --out out/test_my_calls
```

**Mac:**

```bash
python3 dry_run.py take_orders.py make-sample --calls my_calls.json --out out/test_my_calls
```

Then for real:

**Windows:**

```powershell
python take_orders.py make-sample --calls my_calls.json --out out/my_calls
```

**Mac:**

```bash
python3 take_orders.py make-sample --calls my_calls.json --out out/my_calls
```

Or record real speech yourself. Put each turn in `out/my_calls/<id>/turn_1.wav`, `turn_2.wav` and so on:

| Rule for each recording | Why |
|---|---|
| **WAV file, 16-bit, mono** | Other types are refused before anything is sent. |
| **Up to 30 seconds per turn** | One Prisma request takes up to 30 seconds. Split longer turns at a pause. |
| **Recorded at 24,000 Hz** (best) | Turns at any other rate are still answered, but left out of `conversation.wav`. |

To convert a phone recording with the free tool [ffmpeg](https://ffmpeg.org/download.html), run this (the same command on Windows and Mac):

```bash
ffmpeg -i in.m4a -ac 1 -ar 24000 -sample_fmt s16 out/my_calls/my_first_call/turn_1.wav
```

**Answer them.** Your own calls need Evon, so don't use `--no-llm` for them:

**Windows:**

```powershell
python take_orders.py answer --restaurant my_restaurant.json --calls my_calls.json --audio out/my_calls --out out/my_run
```

**Mac:**

```bash
python3 take_orders.py answer --restaurant my_restaurant.json --calls my_calls.json --audio out/my_calls --out out/my_run
```

Every call in your calls file needs its recordings in the `--audio` folder first, or the program stops before sending anything.

**The three sample calls:**

| Call | Caller | What happens |
|---|---|---|
| `delivery_order` | Suresh, a Timbre 3 voice (Harshad) | Orders two chicken biryanis and a paneer tikka, takes two raitas when offered, gives an address in Aliganj, and confirms. 1,100 rupees with the 40-rupee delivery charge. |
| `pickup_sold_out` | Nazia, a Timbre 3 voice (Kalpana) | Asks for mutton korma, which is finished tonight, takes chicken korma instead, and picks up. 460 rupees. |
| `late_order_complaint` | A Timbre 3 voice (Prakash) | Complains that order 210 is an hour late, which the voice must not try to handle. |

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

You can listen to the voices in the Gnani docs at [docs.gnani.ai](https://docs.gnani.ai). The sample restaurant answers as **Riyaa**; the callers are Harshad, Kalpana and Prakash, so you can tell them apart.

### Add feelings with audio tags

Put a tag in angle brackets in a `say` sentence where the voice should change. The sample reads the order back with `<slow>` and pauses before asking for a yes: `<slow> {name} जी, आपका ऑर्डर है: ... <pauses> क्या मैं ऑर्डर पक्का कर दूँ?`. The effect lasts until the next tag or the end of the sentence.

**Only these 13 tags work:**

| Kind | Tags |
|---|---|
| Laughter | `<giggle>` `<laugh>` |
| Breath | `<sigh>` `<exhales>` `<sniffles>` `<yawns>` `<coughs>` `<clears throat>` |
| Voice | `<whispers>` `<shouting>` `<excited>` |
| Pace | `<slow>` |
| Silence | `<pauses>` (about half a second) |

If you make a typo like `<pause>`, the program stops and tells you **before anything is charged**. Tags count as characters you pay for, angle brackets included. Evon's own replies are never tagged: any tag Evon writes is removed before it is spoken.

### Tips for an ordering line with function calling

- **Keep the money in the program.** The read-back and the order number are your sentences, filled from the cart. Evon's own words in the sample run said "your order is confirmed, 1,100 rupees" before anything was placed; the caller heard the read-back instead.
- **Make placing an order a two-turn step.** `place_order` is refused in the same turn as `review_order`, so the caller always hears the full order and total and answers it first.
- **Check what the model fills in.** Evon can put a name the caller never said into `set_order_type`. The cart refuses a name that isn't in what the caller said, and Evon then asks.
- **Tell the model what the cart looks like.** Each caller turn goes to Evon with a one-line summary of the cart and what is still missing. Without it, Evon tends to forget a name or a pickup it was told one turn earlier.
- **When the model answers in words but skipped a step, name the tool.** If Evon replies without adding a dish the caller just named, the program asks again and makes the next answer call that tool. Evon accepts `tool_choice: "required"` only when there is a single tool, so the program names the function instead.
- **Expect about 13 Evon requests per order.** Each tool round is a request, and the menu and seven tool descriptions go with every one: about 2,400 tokens a request.

## Put it on a phone line

- **Connect it to your telephony provider's** call webhook or media stream. Record each caller turn until about a second of silence, then run the same steps: `transcribe`, `evon_turn`, then play the reply. Keep `messages` and the `Cart` for the length of the call.
- **Send the ticket to the kitchen** printer or display, and the `orders.csv` row to your billing software, when `place_order` succeeds. If more than one computer takes orders, keep the order counter there: the numbers here carry on only within one `--out` folder.
- **Mark dishes sold out during service** by setting `available` to `false`, or read it from your kitchen system inside `Cart.add_item`.
- **Send an SMS** with the order number and total after each order, so a misheard address can be fixed before the rider leaves.

This was tested on recorded caller turns, **not** on a live phone line.

## If something goes wrong

The program checks your files before it sends anything, so most mistakes cost nothing. Find the message you see:

| You see | What it means | How to fix it |
|---|---|---|
| `running scripts is disabled on this system` (Windows) | Windows blocks the activate command by default. | Run `Set-ExecutionPolicy -Scope Process Bypass`, answer `Y`, then run `.venv\Scripts\activate` again. This only affects the window you have open. |
| `python is not recognized` or the Microsoft Store opens (Windows) | Python isn't installed, or "Add python.exe to PATH" wasn't ticked. | Run the Python installer again, choose **Modify**, and tick **Add Python to environment variables**. Then close and reopen the terminal. |
| `command not found: python` (Mac) | A Mac calls it `python3`. | Use the **Mac** boxes in this guide, which all say `python3`. |
| `No module named 'dotenv'`, `No module named 'requests'` or `No module named 'openai'` | The add-ons aren't installed, or `(.venv)` isn't active. | Run [Step 1b](#step-1-make-a-private-python-space), then [Step 2](#step-2-install-the-add-ons) again. |
| `Error: Set GNANI_API_KEY in your environment or in a .env file.` | The program can't find your key. | Check there is a file named exactly `.env` (not `.env.txt`) in this folder, with your key in it. See [Step 3](#step-3-add-your-api-key). |
| `Error: GNANI_API_KEY should start with vach_...` | The key was pasted with extra characters. | Open `.env` and make sure the line is `GNANI_API_KEY=vach_...` with no quotes or spaces. |
| `Timbre API returned 401` or `403` | The key is wrong or has expired. | Copy a fresh key from [app.gnani.ai](https://app.gnani.ai). |
| `Error: Prisma returned 401: ...` or `403` | Prisma did not accept the key. | Check the key in `.env`, or copy a fresh one from [app.gnani.ai](https://app.gnani.ai). |
| `Error: Set LLM_BASE_URL, LLM_MODEL in your .env file, or pass --no-llm.` | The two Evon lines are missing from `.env`. | Copy them from [.env.example](.env.example) into `.env`: `LLM_BASE_URL=https://api.vachana.ai/v1` and `LLM_MODEL=evon-v3.5`. |
| `Error: Evon returned 403. Your key needs LLM access.` | Your Gnani key can't use Evon yet. | Ask Gnani to turn on LLM access for your key at [app.gnani.ai](https://app.gnani.ai), or use `--no-llm` ([Step 8](#step-8-optional-run-it-without-evon)). |
| `Error: Evon returned 403. The key is wrong or no longer active. ...` (or `401`) | The key was mistyped, deleted or switched off. | Copy a fresh key from [app.gnani.ai](https://app.gnani.ai) into `.env`. |
| `Error: Evon returned 400. ...` | Evon, or the model in `LLM_BASE_URL`, refused the request. The rest of the line says why. | With another AI model, check it supports tool calling and `tool_choice` with a named function. |
| `Error: Evon is busy (RateLimitError) on all 4 tries. Try again in a minute.` | Evon was busy and the program gave up after four tries. | Wait a minute and run it again. |
| `Error: Set LLM_API_KEY in your .env file to your key for ...` | `LLM_BASE_URL` points at another AI provider, and your Gnani key is never sent there. | Put that provider's key in `LLM_API_KEY`, or set `LLM_BASE_URL` back to `https://api.vachana.ai/v1`. |
| `Error from the LLM (Evon or the model in LLM_BASE_URL): ...` | Evon, or the AI service in `LLM_BASE_URL`, refused the request. The rest of the line says why. | Check `GNANI_API_KEY`, or `LLM_API_KEY` and `LLM_BASE_URL`, in `.env`. Or use `--no-llm` for the sample calls ([Step 8](#step-8-optional-run-it-without-evon)). |
| `Error: Could not reach the Timbre API: ...` | The connection to Gnani dropped. Nothing after that reply was charged. | Check your internet and run it again. |
| `Expecting ',' delimiter`, `Expecting property name enclosed in double quotes` or another `Expecting ...` message | One of your JSON files has a missing or extra comma, quote or bracket. The line and column are in the message. | Compare it with the [blank template](#a-blank-template-to-start-from). A comma goes between items, but not after the last one. |
| `Error: ...turn_1.wav is missing. Run make-sample first.` | A call in the calls file has no recording in the `--audio` folder. | Run [Step 7](#step-7-optional-make-the-sample-callers-again) and pass `--audio out/sample_calls` to `answer`, or add the recording yourself ([how](#add-your-own-test-calls)). |
| `Error: sample_calls is the sample that comes with this cookbook, so it was not replaced. ...` | You ran `make-sample` without `--out`, and the sample recordings are already there. Nothing was sent or charged. | Add `--out out/sample_calls` ([Step 7](#step-7-optional-make-the-sample-callers-again)). To replace the sample on purpose, add `--force`. |
| `Error: sample_evon_turns.json has no saved LLM turns for my_call. Run without --no-llm for your own calls.` | You added a call, but there are no saved Evon decisions for it. Nothing was charged. | Run without `--no-llm`, so Evon answers it. |
| `Error: Two calls share an id in my_calls.json. ...` | Two calls have the same `id`. | Give every call its own `id`. |
| `Error: Call id 'my call' must be letters, numbers and _ only.` | A call `id` has a space or another sign. | Use a name like `my_call`. |
| `Error: turn_1.wav must be 16-bit mono WAV.` | A recording is stereo or in another WAV format. | Convert it with ffmpeg ([how](#add-your-own-test-calls)). |
| `Error: could not read a WAV file (...). Use a 16-bit PCM .wav file.` | A recording isn't a real WAV file, for example an MP3 or M4A renamed to `.wav`. | Convert it with ffmpeg ([how](#add-your-own-test-calls)). |
| `Error: turn_1.wav is 34 s; one request takes up to 30 s. Split the turn at a pause.` | A single caller turn is too long. | Cut it into two turns at a pause. |
| `Error: 'Riya' (voice) is not a voice this cookbook uses. Choose one of: ...` | A voice in [restaurant.json](restaurant.json) or a calls file is misspelled. | Use a name from the [voice list](#the-13-voices), exactly as written. |
| `Error: Unknown audio tag(s) ['pause'] in ...` | A tag in one of the sentences is misspelled or not supported. | Use only the [13 tags](#add-feelings-with-audio-tags). Here, `<pauses>`. |
| `Error: "say" has no handoff sentence.` | One of the approved sentences is missing or empty. | Add it under `say` in [restaurant.json](restaurant.json). See [The sentences under `say`](#the-sentences-under-say). |
| `Error: The menu is empty. ...` | There are no dishes under `menu`. | Add at least one dish ([fields](#the-fields-of-one-dish)). |
| `Error: Menu id 'Chicken Biryani' must be lowercase letters, numbers and _ only.` | A dish id has capitals or spaces. | Use an id like `chicken_biryani`. |
| `Error: galouti_kebab: price must be a whole number of rupees above 0, like 320.` | A price has quotes around it, a decimal point or the ₹ sign. | Write it like `"price": 300`. |
| `Error: galouti_kebab: "spoken" is empty. ...` | A dish has no spoken name. | Write how it is said, in Hindi script. |
| `Error: galouti_kebab: goes_with names ['naan'], which are not on the menu.` | `goes_with` lists a dish id that isn't on the menu. | Use ids from your menu, or `[]`. |
| `Error: delivery.areas is empty. ...` | No delivery areas are listed, so every delivery would be refused. | List your areas, in Hindi script. |
| `Error: delivery.fee must be a whole number, 0 or more.` (or `min_order`, `free_above`, `minutes`) | A delivery rule has quotes around it or is negative. | Write it like `"fee": 40`. |
| `Error: pickup_minutes must be a whole number above 0.` (or `next_order`, `max_per_item`) | One of those settings has quotes around it, or is 0. | Write it like `"pickup_minutes": 25`. |
| `Error: Missing field 'category' in an input file. ...` (or another name) | A field is missing or misspelled in [restaurant.json](restaurant.json) or your calls file. | Compare your file with the tables in [Make it your own](#make-it-your-own). |
| `-> no order` at the end of a call | The call ended before the order was read back and confirmed, for example because the caller never said their name. | Read the `tool` lines for the problem, like `name_not_said_by_caller`. On a real line, the caller would just keep talking. |
| `Retrying (1 of 3): the API sent back empty audio` | A temporary hiccup at Gnani's end. | Nothing. The program tries again by itself. |
| `.env.txt` instead of `.env` (Windows) | Notepad added `.txt` when saving. | Run `ren .env.txt .env` in the terminal. |
| A reply sounds wrong, or reads a dish like English | The dish or sentence is typed in English letters. | Write it in Hindi script. See [Why is the sample in Hindi?](#why-is-the-sample-in-hindi) |

## How it works, in one picture

```mermaid
flowchart LR
  A[caller turn<br/>WAV] --> B[Prisma:<br/>words, with dish<br/>names as key terms]
  B --> C[Evon with tools<br/>+ cart summary]
  C -- add_item, set_order_type,<br/>review_order, place_order --> D[Cart rules<br/>in Python]
  D -- result or problem<br/>+ what to offer --> C
  C --> E{what<br/>happened?}
  E -- placed --> F[order-number<br/>sentence]
  E -- read back --> G[read-back sentence<br/>with the total]
  E -- sold out --> H[sold-out sentence<br/>+ Evon's words]
  E -- hand_to_staff --> I[hand-off sentence]
  E -- anything else --> J[Evon's words]
  F --> K[Timbre 3 speaks]
  G --> K
  H --> K
  I --> K
  J --> K
  K --> L[ticket, orders.csv,<br/>conversation.wav]
```

Reading it left to right:

1. **Caller turn.** One recording of one thing the caller said.
2. **Prisma, with dish names as key terms.** Prisma writes down the words. Your menu's dish names and delivery areas are sent with each turn, so it spells them the way your menu does.
3. **Evon with tools, plus a cart summary.** Evon reads what the caller said and a one-line summary of the order so far, and decides what to do. When it needs to change the order, it asks for one of its tools.
4. **Cart rules in Python.** The program carries out the tool request and checks every rule. It sends back the result, or the problem and what to offer instead, like chicken korma for a finished mutton korma. Evon can go back and forth like this a few times before it answers.
5. **What happened?** The program looks at which tools worked in this turn.
6. **Order-number sentence.** If the order was placed, the caller hears your `placed_` sentence with the order number.
7. **Read-back sentence with the total.** If the order was read back, the caller hears every dish, the address and the total from the cart, and is asked to confirm.
8. **Sold-out sentence, then Evon's words.** If a dish was finished, your `sold_out` sentence comes first, then Evon's question.
9. **Hand-off sentence.** If Evon passed the call to the manager, the caller hears your `handoff` sentence.
10. **Evon's words.** Otherwise, for example when offering a side or asking for a name, the caller hears what Evon wrote.
11. **Timbre 3 speaks** the chosen reply.
12. **Ticket, orders.csv, conversation.wav.** As soon as a call ends, its order gets a kitchen ticket and a row in `orders.csv`. At the end, the calls are saved as recordings.

## For developers: how the code works

Everything is in one file, [take_orders.py](take_orders.py). The main pieces:

| Part of the file | What it does |
|---|---|
| `timbre-client` block (top) | A small client for the Timbre 3 REST API, shared by every cookbook. It retries empty audio and fixes the WAV header. The same block is used in the other Timbre cookbooks, so if you change it, change it there too. |
| [dry_run.py](dry_run.py) (separate file) | Swaps `requests.post` for a fake: Timbre requests get a beep as long as the text, Prisma requests get a fixed Hindi transcript. Runs `take_orders.py` unchanged, logs every request to `out/dry_run_requests.json` and prints the billable character count. Evon is not faked, so use `--no-llm` with it (the saved Evon decisions are replayed). |
| `ALLOWED_TAGS`, `check_tags()`, `check_voice()` | The 13 supported tags and the 13 voices, checked before any paid request. |
| `load_restaurant()`, `load_calls()` | Read the restaurant and calls files and check every dish, price, rule, voice, tag and sentence before anything is sent. |
| `Cart` class | Every ordering rule. Its public methods (`add_item`, `remove_item`, `suggest_addons`, `set_order_type`, `review_order`, `place_order`, `hand_to_staff`) are the tools Evon can call. |
| `tool_specs()`, `call_tool()` | Describe the seven tools to Evon in the OpenAI `tools` format, and run one tool call safely. |
| `spoken_items()`, `readback()`, `sold_out()`, `placed()` | Fill the approved sentences from the cart. |
| `transcribe()` | Sends one caller turn to Prisma with the dish names and areas as key terms. |
| `system_prompt()`, `ask_evon()` | Build Evon's instructions with the menu, and send one request (retried when busy). |
| `state_note()`, `nudge()`, `stray_items()`, `evon_turn()` | Tell Evon what the cart holds, catch a turn where Evon answered in words but skipped a tool or named a dish that isn't in the cart, and loop through tool calls until Evon has something to say. |
| `replay_turn()` | For `--no-llm`: replays saved Evon decisions against the cart. |
| `kitchen_ticket()`, `make_sample()`, `answer()`, `main()` | The ticket text, the two commands and the command-line options. |

### Describe the restaurant

`restaurant.json` is a fictional Awadhi restaurant in Lucknow with 13 dishes, one of them (`mutton_korma`) marked `"available": false`. Each dish has a `spoken` Hindi name, a price in whole rupees, a `category` and `veg` flag used to pick a swap for a sold-out dish, and `goes_with` for add-ons. `delivery` holds the minimum order, fee, free-delivery threshold, time and the areas served. `say` holds the approved sentences. `load_restaurant()` reads every field once, so a missing or misspelled field stops the run before any request.

### Make test callers with Timbre 3

`make-sample` voices three made-up callers from `sample_calls.json` into `<out>/<call>/turn_N.wav` (370 billable characters) at 24 kHz, the same rate as the replies, so each call joins into one WAV. The shipped `sample_calls/` is only replaced with `--force`.

### Hear each turn

Each caller turn goes to Prisma in one REST request with `language_code: hi-IN`. The dish names and delivery areas go in as `keyterms`:

```python
keyterms = [m["spoken"] for m in shop["menu"].values()] + shop["delivery"]["areas"]
form = {
    "model": STT_MODEL,
    "language_code": shop["language"],
    "format": "transcribe",
    "topic": shop["topic"],
    "keyterms": json.dumps(keyterms, ensure_ascii=False),
}
```

Prisma wrote "दो सौ दस" as `210` and "बी-बारह" as `बी बारा`. The address goes on the ticket as heard; that's what the SMS in [Put it on a phone line](#put-it-on-a-phone-line) is for.

### Give Evon tools, not the order

Evon gets the transcript, a system prompt with the menu, the delivery areas and the minimum order, and seven functions in the OpenAI `tools` format:

| Tool | What it does |
|---|---|
| `add_item(item_id, qty)` | Adds a dish. A finished dish comes back as `sold_out_tonight` with `offer_instead` |
| `remove_item(item_id, qty)` | Takes some or all of a dish out |
| `suggest_addons()` | Up to two dishes from the cart's `goes_with`, once per call |
| `set_order_type(order_type, customer_name, address, area)` | Delivery or pickup, the name, and the address for delivery |
| `review_order()` | Checks the order can be placed and marks it as read back |
| `place_order()` | Sends it to the kitchen and returns the order number |
| `hand_to_staff(reason)` | Complaints, refunds, allergies, bulk orders, anything else |

`item_id` and `area` are `enum`s in the schema, so Evon can't invent a dish or an area. The script runs whatever Evon calls, sends the result back, and repeats until Evon has something to say (at most ten rounds per turn, then the call goes to the manager).

### Put the rules in the cart

```python
if not self.reviewed or self.reviewed[1] != self._snapshot():
    return {"ok": False, "problem": "read_back_first: call review_order, then wait for the caller's yes"}
if self.reviewed[0] == self.turn:  # the caller must hear the read-back and answer it before we cook
    return {"ok": False, "problem": "caller_has_not_answered_the_read_back_yet"}
```

- **Sold out:** `offer_instead`, up to two available dishes of the same `category` and `veg` flag, nearest in price.
- **Read-back first, in an earlier turn:** `review_order` stores the turn and a snapshot of the cart and details. `place_order` is refused if either changed since, or if it's the same turn.
- **Add-ons offered once:** `review_order` is refused until `suggest_addons` has run, and the caller has had a turn to answer it.
- **Delivery:** the `area` must be in the list, the address no longer than 60 characters (a model can paste the caller's whole sentence into it), and the subtotal at least `min_order`. A refusal says pickup is possible.
- **Names:** `set_order_type` is refused if the first word of the name isn't in what the caller has said on this call. `--no-llm` skips this, because the dry run's pretend Prisma never hears a name.
- **Quantities:** 1 to `max_per_item` of one dish.

- **After the order is placed:** nothing on it can change, because the kitchen has the ticket. Every tool that would change it answers `order_already_placed` with a note to tell the caller and hand over to staff.

A bad tool name or argument comes back to Evon as a problem too, never as a crash.

### Keep Evon on the tools

Evon can answer in words and skip the tool the turn needed, or say a dish was added after the cart refused it. Three things in `evon_turn()` handle this:

- `state_note()` adds a one-line cart summary to each caller turn (left out while the cart is empty, so a complaint isn't steered towards taking a name).
- `nudge()` runs when Evon answers in words. If a dish the caller named isn't in the cart, or the add-ons, details or read-back are due, it tells Evon and names the function in `tool_choice` for the next request. Evon returns `400` for `tool_choice: "required"` with more than one tool, so the function is named. `place_order` is never forced, because the caller may want a change.
- `stray_items()` asks once more if Evon's reply names a dish that is neither in the cart nor on offer this turn.

A dish is not nudged when the caller says no to it ("नहीं", "हटा दीजिए", "छोड़ दीजिए", "कैंसल", "मत", "की जगह" and similar, listed in `NOT_WANTED`), or when Evon has just added or removed it. `refused_items()` judges each request on its own: "रायता नहीं, गुलाब जामुन दीजिए" still nudges the gulab jamun, and "एक पनीर टिक्का, प्याज़ मत डालिए" still nudges the paneer, because onion is in `INSIDE`, the list of things that go into a dish. So "गुलाब जामुन नहीं" doesn't add gulab jamun, and "पनीर टिक्का हटा दीजिए" doesn't put the paneer back. "बिना रायता के" refuses only the raita. If Evon added a dish that the caller took back in the same sentence ("एक चिकन बिरयानी, पर बिरयानी रहने दीजिए"), the program asks Evon once to read the sentence again and remove it.

A question about a dish isn't nudged either ("फिरनी कितने की है?", "क्या मुझे दो बिरयानी मिल सकती है"), unless the caller also says to send it ("है क्या? एक दे दीजिए"). Evon answers those by itself, so a polite request worded as a question depends on Evon alone. The words are in `QUESTION_RE` and `SEND_RE`.

### Speak the reply

```python
if "place_order" in ok:
    spoken, status = placed(cart), f"order {cart.placed['order']} placed"
elif "hand_to_staff" in ok or not reply and "review_order" not in ok:
    spoken, status = shop["say"]["handoff"], "handed to staff"
elif "review_order" in ok:
    spoken, status = readback(cart), "read back, waiting for yes"
else:
    spoken = f"{sold_out(cart, made)} {reply}".strip()
```

`readback()` builds the dish list from the cart ("2 चिकन बिरयानी, 1 पनीर टिक्का और 2 बूंदी रायता") and the fee and total from `totals()`. Timbre reads the digits as Hindi numbers: sent back through Prisma, the read-back comes out as "दो चिकन बिरयानी ... कुल एक हज़ार एक सौ रुपये" and the order number as "दो सौ ग्यारह". Evon's replies are checked to be mostly in Hindi script before they are spoken, and any tag or `*` in them is removed.

### Other languages

The prompt asks for Hindi, `in_devanagari()` checks Evon's reply is in Hindi script, and `nudge()` looks for the words in `NOT_WANTED`, `INSIDE`, `ORDERED` and the patterns below them. For another language, change those, write the `say` sentences and `spoken` names in that script, and set `language`. Not tested.

You get:

- `out/tickets/<order>.txt`: one kitchen ticket per placed order. Numbers carry on from the highest one in the folder.
- `out/orders.csv`: one row per order, added to across runs. If its columns were changed, it is kept under a dated name and a new one is started. It starts with a UTF-8 byte-order mark, so Excel opens it directly.
- `out/calls.json`: every turn, with the transcript, each tool call and its result, Evon's reply, what was spoken and the cart after the turn.
- `out/calls/<call>/reply_N.wav` and `conversation.wav`, plus `out/conversation.wav` with all the calls.
- `out/evon_turns.json`: Evon's tool calls and replies, which `--no-llm` replays for free.

### Commands and options

The program has two commands. Type the command name right after `take_orders.py`.

`make-sample`: voice the sample callers with Timbre 3.

| Option | Default | Meaning |
|---|---|---|
| `--calls` | `sample_calls.json` | The callers and what they say |
| `--out` | `sample_calls` | Where to save the recordings. If `sample_calls` is already there, the program stops instead of replacing it, so pass a new folder |
| `--force` | off | Replace the sample that comes with this cookbook |

`answer`: answer every call with Prisma, Evon with the cart tools, and Timbre.

| Option | Default | Meaning |
|---|---|---|
| `--calls` | `sample_calls.json` | Who called, from which number |
| `--audio` | `sample_calls` | Folder with `CALL_ID/turn_N.wav` for every call (16-bit mono, up to 30 s each) |
| `--restaurant` | `restaurant.json` | The restaurant file |
| `--out` | `out` | Where to save everything |
| `--llm` / `--no-llm` | `--llm` | `--no-llm` replays the tool calls saved in `--replay` instead of asking Evon (free) |
| `--replay` | `sample_evon_turns.json` | The saved Evon decisions used by `--no-llm` |

Defaults are found next to the script, so it runs from any folder.

## Privacy

Orders carry callers' names, phone numbers and home addresses. Tell callers the line is automated, keep `out/`, the recordings and `orders.csv` on the restaurant's own systems, and delete recordings once the night's orders are settled. The caller's words and the dishes, name and address go to Prisma and Evon, so the voice can take the order. The phone number is not sent to them unless the caller says it aloud: the program adds it to the ticket itself. Allergy questions go to `hand_to_staff`, because the voice must never promise a dish is safe. The sample callers, phone numbers and addresses are made up.

## Cost

You pay for three things on every call:

- **Prisma: the audio it listens to, per caller turn.** The seven sample turns were 29.4 s in all, about 4 s each.
- **Evon: several requests per turn.** The three sample calls used 30 Evon requests and 72,739 tokens (tokens are the small pieces of text an AI model is billed by). Most of it is the menu and tool descriptions, which are sent each time.
- **Timbre 3: each reply.** The sample replies were 812 billable characters. The read-backs are the longest replies.

At the rates below, the three sample calls come to about ₹2.70: ₹1.46 Timbre, ₹0.16 Prisma and about ₹1.10 Evon (most tokens are input, at ₹14 per million). That's about ₹1.30 per order taken. `make-sample` used 370 Timbre characters (₹0.67), once, and you don't need it to run the included samples.

[Step 4](#step-4-test-it-for-free) tells you the characters and seconds before you spend anything. Without `--no-llm`, a test run calls Evon for real, and Evon is billed.

The rates this cookbook uses:

| Service | What it does here | Price |
|---|---|---|
| **Timbre 3** (`timbre-v3.0`) | Speaks every reply | ₹18 per 10,000 characters (₹1.80 per 1,000). Tags count as characters, angle brackets included. |
| **Prisma REST** (`prisma-v3.0`) | Hears every caller turn | ₹20 per hour of audio (about ₹0.33 a minute) |
| **Evon** (`evon-v3.5`) | Talks to the caller and builds the order | Per 1 million tokens: ₹14 input, ₹55 output, ₹4 cached input |

Rates are from [app.gnani.ai](https://app.gnani.ai) as of 25 Nov 2026 and can change, so check there before you plan a budget.

> **Last tested:** 20 Dec 2026 with `prisma-v3.0`, `evon-v3.5` and `timbre-v3.0`, Python 3.14. Tested on recorded caller turns, not on a live phone line. The callers are Timbre 3 voices, not real customers.

## Next steps

Other Gnani cookbooks that build on this one:

- **Clinic appointment booking by phone**, the same function-calling pattern for a calendar, in Hindi, Tamil and Bengali
- **Voice search for a product catalogue**, to match spoken product names to a catalogue even when the brand is misheard
- **Hands-free data entry for field agents**, to fill a form turn by turn and read it back

<details>
<summary><strong>Full script</strong> (the whole of take_orders.py, for reading on the web)</summary>

```python take_orders.py
"""Take restaurant orders by phone: Prisma hears the caller, an LLM builds the cart with function calls, Timbre 3 reads it back.

Make the sample callers (Timbre 3 voices three made-up customers calling the restaurant):
    python3 take_orders.py make-sample
Answer the calls: Prisma hears each turn, the LLM (Evon or any OpenAI-compatible model) calls the
cart tools, and Timbre speaks the reply, the read-back and the order number:
    python3 take_orders.py answer --restaurant restaurant.json --out out
"""

from __future__ import annotations

import argparse
import csv
import datetime
import json
import os
import re
import time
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

RATE = 24000  # a phone line needs no more; callers and replies share it so a call joins into one file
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


def check_voice(voice: str, where: str) -> None:
    if voice not in VOICES:
        raise ValueError(f"'{voice}' ({where}) is not a voice this cookbook uses. Choose one of: {', '.join(VOICES)}.")


SAYINGS = ("readback_delivery", "readback_pickup", "placed_delivery", "placed_pickup", "handoff",
           "sold_out", "instead", "and", "or", "free_delivery", "delivery_fee")


def load_restaurant(path: Path) -> dict:
    """Read the restaurant file and check the menu, voice, rules and sentences before anything is sent."""
    shop = json.loads(path.read_text(encoding="utf-8"))
    check_voice(shop["voice"], "voice")
    missing = [s for s in SAYINGS if not shop["say"].get(s, "").strip()]
    if missing:  # a caller must never get silence because one sentence is missing
        raise ValueError(f"\"say\" has no {', '.join(missing)} sentence.")
    for text in shop["say"].values():
        check_tags(text)
    menu = shop["menu"]
    if not menu:
        raise ValueError("The menu is empty. Add at least one item under \"menu\".")
    for item_id, item in menu.items():
        if not re.fullmatch(r"[a-z0-9_]+", item_id):
            raise ValueError(f"Menu id '{item_id}' must be lowercase letters, numbers and _ only.")
        if not isinstance(item["price"], int) or item["price"] <= 0:
            raise ValueError(f"{item_id}: price must be a whole number of rupees above 0, like 320.")
        if not item["spoken"].strip():
            raise ValueError(f"{item_id}: \"spoken\" is empty. Write how the item is said, like चिकन बिरयानी.")
        unknown = [g for g in item["goes_with"] if g not in menu]
        if unknown:
            raise ValueError(f"{item_id}: goes_with names {unknown}, which are not on the menu.")
    if not shop["delivery"]["areas"]:
        raise ValueError("delivery.areas is empty. List the areas you deliver to, or every caller is turned away.")
    for key in ("min_order", "fee", "free_above", "minutes"):
        if not isinstance(shop["delivery"][key], int) or shop["delivery"][key] < 0:
            raise ValueError(f"delivery.{key} must be a whole number, 0 or more.")
    for key in ("next_order", "pickup_minutes", "max_per_item"):
        if not isinstance(shop[key], int) or shop[key] < 1:
            raise ValueError(f"{key} must be a whole number above 0.")
    for item_id, item in menu.items():  # read every field once, so a misspelled one stops the run here
        item["name"], item["category"], bool(item["veg"]), bool(item["available"])
    shop["language"], shop["topic"], shop["restaurant"]
    return shop


# ---------------------------------------------------------------------------
# The cart: every rule lives here, in plain Python, not in the model
# ---------------------------------------------------------------------------

class Cart:
    """One caller's order. The LLM can only change it through these methods, and each one checks the rules."""

    def __init__(self, shop: dict, phone: str):
        self.shop, self.menu, self.phone = shop, shop["menu"], phone
        self.lines: dict[str, int] = {}  # item id -> quantity, in the order the caller asked
        self.details: dict = {}  # order_type, customer_name, address, area
        self.turn = 0
        self.reviewed: tuple | None = None  # (turn, snapshot) of the last read-back
        self.suggested = 0  # the turn suggest_addons was called in (0: not yet)
        self.picks: list[str] = []
        self.placed: dict | None = None
        self.heard = ""  # everything the caller has said on this call, to check names against
        self.check_names = True  # off for --no-llm, which replays decisions a live run already checked

    def heard_items(self, text: str) -> list[str]:
        """Menu items named in a caller's words, by their spoken name or a 'heard_as' alias."""
        return [i for i, m in self.menu.items()
                if any(name in text for name in [m["spoken"], *m.get("heard_as", [])])]

    # --- helpers --------------------------------------------------------------

    def _item(self, item_id: str) -> dict | str:
        item = self.menu.get(str(item_id))
        return item if item else f"unknown_item: use one of {', '.join(self.menu)}"

    def _alternatives(self, item_id: str) -> list[str]:
        """What a waiter offers when a dish is finished: same kind, same veg or not, nearest price."""
        item = self.menu[item_id]
        same = [i for i, m in self.menu.items() if i != item_id and m["available"]
                and m["category"] == item["category"] and m["veg"] == item["veg"]]
        return sorted(same, key=lambda i: (abs(self.menu[i]["price"] - item["price"]), i))[:2]

    def totals(self) -> dict:
        subtotal = sum(self.menu[i]["price"] * q for i, q in self.lines.items())
        rules = self.shop["delivery"]
        fee = 0
        if self.details.get("order_type") == "delivery" and subtotal < rules["free_above"]:
            fee = rules["fee"]
        return {"subtotal": subtotal, "delivery_fee": fee, "total": subtotal + fee}

    def _snapshot(self) -> tuple:
        return tuple(self.lines.items()), tuple(sorted(self.details.items()))

    def view(self) -> dict:
        return {"items": [{"item_id": i, "qty": q, "price_each": self.menu[i]["price"]} for i, q in self.lines.items()],
                **self.totals(), **self.details}

    # --- the tools the LLM can call --------------------------------------------

    def too_late(self) -> dict:
        """The kitchen already has the ticket, so nothing on this order can change. Said to the LLM, for the caller."""
        return {"ok": False, "problem": "order_already_placed: nothing was changed", "order_number": self.placed["order"],
                "note": "tell the caller the order is already with the kitchen; if they want a change, call hand_to_staff"}

    def add_item(self, item_id: str, qty: int) -> dict:
        if self.placed:
            return self.too_late()
        item = self._item(item_id)
        if isinstance(item, str):
            return {"ok": False, "problem": item}
        if not item["available"]:  # finished for tonight: say so and offer what the kitchen still has
            return {"ok": False, "problem": "sold_out_tonight", "item_id": item_id,
                    "offer_instead": self._alternatives(item_id),
                    "note": "the caller already hears that it is sold out and what to have instead; don't repeat it"}
        try:
            qty = int(qty)
        except (TypeError, ValueError):
            return {"ok": False, "problem": "qty_must_be_a_number"}
        new = self.lines.get(item_id, 0) + qty
        if qty < 1 or new > self.shop["max_per_item"]:
            return {"ok": False, "problem": f"qty_out_of_range: 1 to {self.shop['max_per_item']} of one item"}
        self.lines[item_id] = new
        return {"ok": True, "cart": self.view()}

    def remove_item(self, item_id: str, qty: int = 0) -> dict:
        if self.placed:
            return self.too_late()
        if item_id not in self.lines:
            return {"ok": False, "problem": "not_in_cart", "cart": self.view()}
        try:
            qty = int(qty)
        except (TypeError, ValueError):
            qty = 0
        left = self.lines[item_id] - qty if qty > 0 else 0  # 0 means take it all out
        if left > 0:
            self.lines[item_id] = left
        else:
            del self.lines[item_id]
        return {"ok": True, "cart": self.view()}

    def suggest_addons(self) -> dict:
        """Up to two items that go with what is already in the cart. Offered once per call, so it never nags."""
        if self.placed:
            return self.too_late()
        if self.suggested:
            return {"ok": False, "problem": "already_suggested_on_this_call"}
        self.suggested = self.turn
        picks: list[str] = []
        for item_id in self.lines:
            for extra in self.menu[item_id]["goes_with"]:
                if extra not in self.lines and extra not in picks and self.menu[extra]["available"]:
                    picks.append(extra)
        self.picks = picks[:2]
        return {"ok": True, "suggest": [{"item_id": i, "price": self.menu[i]["price"]} for i in self.picks]}

    def set_order_type(self, order_type: str, customer_name: str, address: str = "", area: str = "") -> dict:
        if self.placed:
            return self.too_late()
        if order_type not in ("delivery", "pickup"):
            return {"ok": False, "problem": "order_type_must_be_delivery_or_pickup"}
        name = str(customer_name).strip()
        if not name:
            return {"ok": False, "problem": "need_customer_name"}
        if self.check_names and name.split()[0] not in self.heard:  # a model can fill in a likely name
            return {"ok": False, "problem": "name_not_said_by_caller: ask the caller for their name"}
        areas = self.shop["delivery"]["areas"]
        if order_type == "delivery":
            address = str(address).strip().removesuffix(area).strip(" ,")  # the area is said after it anyway
            if not address:
                return {"ok": False, "problem": "need_delivery_address"}
            if len(address) > 60:  # a model can paste the caller's whole sentence; the rider needs the address
                return {"ok": False, "problem": "address_too_long: give only the house, street or sector, not the area"}
            if area not in areas:
                return {"ok": False, "problem": "outside_delivery_area", "we_deliver_to": areas,
                        "pickup_is_possible": True}
        self.details = {"order_type": order_type, "customer_name": name,
                        "address": address if order_type == "delivery" else "",
                        "area": area if order_type == "delivery" else ""}
        return {"ok": True, "cart": self.view()}

    def review_order(self) -> dict:
        """Check the order can be placed, and mark it as read back. The caller hears the approved read-back."""
        if self.placed:
            return self.too_late()
        if not self.lines:
            return {"ok": False, "problem": "cart_is_empty"}
        if not self.details:
            return {"ok": False, "problem": "need_order_type_name_and_address: call set_order_type first"}
        if not self.suggested:  # every caller hears the add-ons once: it is what lifts the bill
            return {"ok": False, "problem": "offer_addons_first: call suggest_addons and offer what it returns"}
        if self.suggested == self.turn and self.picks:
            return {"ok": False, "problem": "caller_has_not_answered_the_addon_offer_yet: offer them now"}
        totals = self.totals()
        rules = self.shop["delivery"]
        if self.details["order_type"] == "delivery" and totals["subtotal"] < rules["min_order"]:
            return {"ok": False, "problem": f"below_minimum_for_delivery: {rules['min_order']} rupees",
                    "subtotal": totals["subtotal"], "pickup_is_possible": True}
        self.reviewed = (self.turn, self._snapshot())
        return {"ok": True, "read_back_to_caller": True, "cart": self.view()}

    def place_order(self) -> dict:
        if self.placed:
            return {"ok": False, "problem": "already_placed", "order_number": self.placed["order"]}
        if not self.reviewed or self.reviewed[1] != self._snapshot():
            return {"ok": False, "problem": "read_back_first: call review_order, then wait for the caller's yes"}
        if self.reviewed[0] == self.turn:  # the caller must hear the read-back and answer it before we cook
            return {"ok": False, "problem": "caller_has_not_answered_the_read_back_yet"}
        number = self.shop["next_order"]
        self.shop["next_order"] += 1
        minutes = self.shop["delivery"]["minutes"] if self.details["order_type"] == "delivery" else self.shop["pickup_minutes"]
        self.placed = {"order": number, "minutes": minutes, **self.details, **self.totals(),
                       "phone": self.phone, "items": dict(self.lines)}
        return {"ok": True, "order_number": number, "ready_in_minutes": minutes}

    def hand_to_staff(self, reason: str) -> dict:
        return {"ok": True, "note": "A manager will take over the call."}


TOOLS = ("add_item", "remove_item", "suggest_addons", "set_order_type", "review_order", "place_order", "hand_to_staff")


def tool_specs(shop: dict) -> list[dict]:
    """The functions the LLM may call, in the OpenAI tools format. The descriptions are the instructions."""
    items = list(shop["menu"])

    def fn(name: str, description: str, properties: dict | None = None) -> dict:
        properties = properties or {}
        return {"type": "function", "function": {"name": name, "description": description, "parameters": {
            "type": "object", "properties": properties, "required": list(properties)}}}

    return [
        fn("add_item", "Add a menu item to the cart. A sold-out item comes back with offer_instead.",
           {"item_id": {"type": "string", "enum": items}, "qty": {"type": "integer", "minimum": 1}}),
        fn("remove_item", "Take an item out of the cart. qty 0 removes all of it.",
           {"item_id": {"type": "string", "enum": items}, "qty": {"type": "integer", "minimum": 0}}),
        fn("suggest_addons", "Up to two items that go with the cart. Call it once, after the caller's first items."),
        fn("set_order_type", "Record delivery or pickup, the customer's name and, for delivery, the address and area.",
           {"order_type": {"type": "string", "enum": ["delivery", "pickup"]},
            "customer_name": {"type": "string", "description": "as the caller said it, in Hindi script"},
            "address": {"type": "string", "description": "house and street for delivery, empty for pickup"},
            "area": {"type": "string", "enum": [*shop["delivery"]["areas"], ""],
                     "description": "the delivery area, empty for pickup"}}),
        fn("review_order", "Read the whole order and total back to the caller. Call it once the items, name and "
           "delivery or pickup are all known. The caller then hears the read-back, so don't repeat it."),
        fn("place_order", "Send the order to the kitchen. Only after review_order, and only when the caller has "
           "said yes to the read-back in this turn."),
        fn("hand_to_staff", "Pass the call to a manager: complaints, late or wrong orders, refunds, allergies, "
           "bulk or catering orders, or anything the other tools can't do.", {"reason": {"type": "string"}}),
    ]


def call_tool(cart: Cart, name: str, arguments: str | dict) -> dict:
    """Run one tool call. Bad names or arguments come back to the LLM as a problem, never as a crash."""
    try:
        args = json.loads(arguments) if isinstance(arguments, str) else dict(arguments or {})
    except ValueError:
        return {"ok": False, "problem": "arguments_not_json"}
    if name not in TOOLS:
        return {"ok": False, "problem": f"no_tool_named_{name}"}
    try:
        return getattr(cart, name)(**args)
    except TypeError as err:
        return {"ok": False, "problem": f"bad_arguments: {err}"}


# ---------------------------------------------------------------------------
# What the restaurant says: the LLM's words while ordering, approved sentences for the read-back and the order
# ---------------------------------------------------------------------------

def spoken_items(cart: Cart) -> str:
    """'2 चिकन बिरयानी, 2 बूंदी रायता और 1 पनीर टिक्का': quantities as digits, which Timbre reads in Hindi."""
    parts = [f"{q} {cart.menu[i]['spoken']}" for i, q in cart.lines.items()]
    word = cart.shop["say"]["and"]
    return parts[0] if len(parts) == 1 else f"{', '.join(parts[:-1])} {word} {parts[-1]}"


def readback(cart: Cart) -> str:
    """Every item, price and fee comes from the cart, not from the LLM, so the total the caller hears is the bill."""
    say, totals, d = cart.shop["say"], cart.totals(), cart.details
    fee = say["delivery_fee"].format(fee=totals["delivery_fee"]) if totals["delivery_fee"] else say["free_delivery"]
    kind = "readback_delivery" if d["order_type"] == "delivery" else "readback_pickup"
    address = f"{d['address']}, {d['area']}" if d["area"] and d["area"] not in d["address"] else d["address"]
    return say[kind].format(name=d["customer_name"], items=spoken_items(cart), address=address,
                            fee=fee, total=totals["total"])


def sold_out(cart: Cart, made: list[dict]) -> str:
    """'Sorry, mutton korma is finished tonight; you can have chicken korma instead', from the approved sentences.

    Said before the model's own words, because a model can skip the bad news and go straight to its next question."""
    say, menu, parts = cart.shop["say"], cart.menu, []
    for c in made:
        result = c["result"]
        if result.get("problem") == "sold_out_tonight":
            parts.append(say["sold_out"].format(item=menu[result["item_id"]]["spoken"]))
            if result["offer_instead"]:
                offer = f" {say['or']} ".join(menu[i]["spoken"] for i in result["offer_instead"])
                parts.append(say["instead"].format(offer=offer))
    return " ".join(dict.fromkeys(parts))  # the same dish asked for twice is apologised for once


def placed(cart: Cart) -> str:
    p = cart.placed
    kind = "placed_delivery" if p["order_type"] == "delivery" else "placed_pickup"
    return cart.shop["say"][kind].format(name=p["customer_name"], order=p["order"], minutes=p["minutes"])


def in_devanagari(text: str) -> bool:
    """True if most letters are Hindi script (English words like 'order' inside are fine)."""
    letters = [c for c in text if c.isalpha()]
    return bool(letters) and sum(0x0900 <= ord(c) <= 0x097F for c in letters) >= 0.6 * len(letters)


# ---------------------------------------------------------------------------
# Prisma: one REST request per caller turn
# ---------------------------------------------------------------------------

STT_URL = "https://api.vachana.ai/stt/v3"
STT_MODEL = "prisma-v3.0"


def read_wav(path: Path) -> tuple[int, bytes]:
    with wave.open(str(path)) as w:
        if w.getsampwidth() != 2 or w.getnchannels() != 1:
            raise ValueError(f"{path.name} must be 16-bit mono WAV.")
        return w.getframerate(), w.readframes(w.getnframes())


def write_wav(path: Path, pcm: bytes, rate: int = RATE) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(path), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(rate)
        w.writeframes(pcm)


def seconds_of(path: Path) -> float:
    rate, pcm = read_wav(path)
    return len(pcm) / 2 / rate


def transcribe(path: Path, shop: dict, key: str) -> str:
    """One caller turn, up to 30 s. The dish names go in as keyterms, so 'गलौटी' isn't heard as something else."""
    import requests

    seconds = seconds_of(path)
    if seconds > 30:
        raise ValueError(f"{path.name} is {seconds:.0f} s; one request takes up to 30 s. Split the turn at a pause.")
    keyterms = [m["spoken"] for m in shop["menu"].values()] + shop["delivery"]["areas"]
    form = {
        "model": STT_MODEL,
        "language_code": shop["language"],
        "format": "transcribe",
        "topic": shop["topic"],
        "keyterms": json.dumps(keyterms, ensure_ascii=False),
    }
    for attempt in range(1, TRIES + 1):
        with open(path, "rb") as f:
            try:
                response = requests.post(STT_URL, headers={"X-API-Key-ID": key},
                                         files={"audio_file": (path.name, f)}, data=form, timeout=60)
                problem = "" if response.status_code == 200 else f"Prisma returned {response.status_code}"
            except requests.RequestException as err:  # a dropped connection: send the turn again
                response, problem = None, f"could not reach Prisma ({err.__class__.__name__})"
        if response is not None and response.status_code == 200:
            return response.json().get("transcript", "").strip()
        if response is not None and response.status_code != 429 and response.status_code < 500:
            hint = " Check GNANI_API_KEY." if response.status_code in (401, 403) else ""
            raise ValueError(f"Prisma returned {response.status_code}: {response.text[:200]}{hint}")
        if attempt == TRIES:
            raise ValueError(f"{problem[0].upper()}{problem[1:]} on all {TRIES} tries. Try again in a minute.")
        print(f"  Retrying ({attempt} of {TRIES - 1}): {problem}. Waiting {2 * attempt}s.")
        time.sleep(2 * attempt)


# ---------------------------------------------------------------------------
# The LLM: talk to the caller, and call the cart tools when something needs checking or changing
# ---------------------------------------------------------------------------

SYSTEM = (
    "You take phone orders for {restaurant}. You speak as a woman (use feminine verb forms in Hindi).\n"
    "If the caller is not placing a new order (a complaint, a late or wrong order, a refund, an allergy question, "
    "a bulk or catering order), call hand_to_staff straight away and don't ask for anything first.\n"
    "Menu (item_id: name, price in rupees):\n{menu}\n"
    "Delivery areas: {areas}. Minimum order for delivery: {min_order} rupees. Pickup is from the restaurant.\n"
    "Use the tools for every change: add_item, remove_item, set_order_type. "
    "After the caller's first items are added, call suggest_addons once and offer only what it returns, in one "
    "short question; if the caller says no, drop it. "
    "Find out delivery or pickup and the customer's name, plus the address and area for delivery, then call "
    "set_order_type. Never guess a name: if the caller hasn't said it, ask. When the items, name and delivery "
    "or pickup are all known, call review_order: the caller then hears the full order and total, so don't say it "
    "yourself. Call place_order only when the caller says yes to "
    "that read-back. Once the order is placed it can't be changed: for a change, call hand_to_staff. "
    "If a tool reports a problem, explain it simply and offer what it gave instead. "
    "Never invent dishes, prices or times; never say a total. Anything the tools can't do: call hand_to_staff. "
    "Reply in Hindi only, in Hindi script, in one or two short spoken sentences. Say prices as '320 रुपये'. "
    "No lists, no markdown."
)
EVON_TRIES = 4
LAST_EVON = [0.0]  # when the last LLM call went out


def system_prompt(shop: dict) -> str:
    menu = "\n".join(f"- {i}: {m['name']} ({m['spoken']}), {m['price']}" for i, m in shop["menu"].items())
    return SYSTEM.format(restaurant=shop["restaurant"], menu=menu,
                         areas=", ".join(shop["delivery"]["areas"]), min_order=shop["delivery"]["min_order"])


def thinking_off() -> dict:
    """Evon thinks before it answers unless asked not to. Other LLMs may reject reasoning_effort:
    set LLM_REASONING_EFFORT= (empty) in .env to leave it out, or to low/medium/high to change it."""
    effort = os.getenv("LLM_REASONING_EFFORT", "none").strip()
    return {"reasoning_effort": effort} if effort else {}


def llm_api_key() -> str:
    """LLM_API_KEY if set. Otherwise your Gnani key, but only for a Gnani endpoint, so it never goes to another provider."""
    from urllib.parse import urlparse

    if key := os.getenv("LLM_API_KEY", "").strip():
        return key
    host = urlparse(os.getenv("LLM_BASE_URL", "").strip()).hostname or ""
    if host in ("localhost", "127.0.0.1", "::1"):
        return "not-needed"  # a local server such as Ollama takes no key
    if host and not any(host == d or host.endswith("." + d) for d in ("vachana.ai", "gnani.ai")):
        raise ValueError(f"Set LLM_API_KEY in your .env file to your key for {host}. "
                         "The Gnani key is only sent to Gnani's own endpoint.")
    return os.getenv("GNANI_API_KEY", "").strip()


def ask_evon(llm, usage: dict, messages: list[dict], tools: list[dict], tool_choice: str | dict = "auto"):
    """One LLM request, retried when it is busy. Returns the assistant message.

    tool_choice names a function to make the model call it instead of answering in words."""
    import openai

    for attempt in range(1, EVON_TRIES + 1):
        wait = LAST_EVON[0] + 1.1 - time.monotonic()  # Evon allows about 1 request per second per key
        if wait > 0:
            time.sleep(wait)
        LAST_EVON[0] = time.monotonic()
        try:
            response = llm.chat.completions.create(
                model=os.environ["LLM_MODEL"],
                temperature=0.1,
                **thinking_off(),  # an order-taker's turn doesn't need thinking time
                messages=messages,
                tools=tools,
                tool_choice=tool_choice,
            )
            break
        except (openai.RateLimitError, openai.InternalServerError, openai.APIConnectionError) as err:
            if attempt == EVON_TRIES:
                raise ValueError(f"Evon is busy ({err.__class__.__name__}) on all {EVON_TRIES} tries. "
                                 "Try again in a minute.") from None
            time.sleep(2 * attempt)
        except openai.APIStatusError as err:
            hint = (f" {str(err.message)[:200]}" if err.status_code not in (401, 403)
                    else " Your key needs LLM access." if "scope" in str(err).lower()
                    else " The key is wrong or no longer active. Copy a fresh one from https://app.gnani.ai into .env.")
            raise ValueError(f"Evon returned {err.status_code}.{hint}") from None
    usage["calls"] += 1
    usage["tokens"] += getattr(response.usage, "total_tokens", 0) or 0
    return response.choices[0].message


def state_note(cart: Cart) -> str:
    """The order as the cart sees it, sent with every caller turn. A model that can see the cart keeps using it."""
    d = cart.details
    if not cart.lines and not d:
        return ""  # nothing ordered yet: a complaint call shouldn't be steered towards taking a name
    items = ", ".join(f"{q} x {i}" for i, q in cart.lines.items()) or "empty"
    where = (f"delivery to {d['address']}, {d['area']}" if d.get("order_type") == "delivery"
             else "pickup" if d else "not given yet")
    if cart.placed:
        step = f"order {cart.placed['order']} is placed and can't be changed; for a change, call hand_to_staff"
    elif cart.reviewed and cart.reviewed[1] == cart._snapshot():
        step = "the caller has heard the read-back; call place_order if they agree"
    elif not d:
        step = ("not yet. Still needed: name and delivery or pickup (check everything the caller has said, "
                "then call set_order_type)")
    else:
        step = "not yet. Everything is known: call review_order"
    return (f"[Order state from the system, not said by the caller. Cart: {items}. "
            f"Name: {d.get('customer_name') or 'not set'}. Delivery or pickup: {where}. "
            f"suggest_addons: {'done' if cart.suggested else 'not called yet'}. Read-back: {step}.]")


# Words that say a dish is not wanted: "नहीं चाहिए", "हटा दीजिए", "छोड़ दीजिए", "कैंसल कर दो", "मत डालिए", "की जगह".
NOT_WANTED = (r"(?:नहीं|नही|भूल जा(?:इए|इये|ओ)|हटा|हटव|निकाल|कैंसल|कैंसिल|कैन्सल|कैन्सिल|रद्द|रहने द|कम कर|घटा|छोड़|छोड़|छोड|(?:की|के) (?:जगह|बजाय)"
              r"|(?<![\u0900-\u097F])(?:मत(?![\u0900-\u097F])|(?:ना|न) (?:डाल|दे|दी|भेज|लगा|चाहिए))"
              r"|\b(?:cancel|remove|delete|skip|don't|no)\b)")
NOT_WANTED_RE = re.compile(NOT_WANTED, re.I)
# What goes into a dish. "मिर्च कम कर दीजिए" and "बिना प्याज़" say how to cook it, not to leave it out.
INSIDE = (r"(?:मिर्च\S*|प्याज\S*|लहसुन|अदरक|तीखा|तीखी|तीखे|मसाला|मसाले|नमक|तेल|घी|मक्खन|मलाई|क्रीम|धनिया|चीनी|मीठा|मीठी|खट्टा|चटनी|सलाद"
          r"|नींबू|काजू|spicy|spice|onions?|garlic|chilli|oil|salt|sugar|butter|cream|sauce)")
COOKING_RE = re.compile(rf"(?<![\u0900-\u097F]){INSIDE}\s+(?:[^\s,।.\uE000-\uF8FF]+\s+){{0,2}}?{NOT_WANTED}\S*|(?:बिना|without|no|less)\s+{INSIDE}|{INSIDE}\s+के\s+बिना"
                        r"|(?:नहीं|मत|ना)\s+भूल\S*|भूल\S*\s+(?:नहीं|मत|ना)", re.I)  # "रायता मत भूलिए" is an order for raita
ORDERED = (r"(?:दीजिए|दीजिये|दे दो|दे दें|दे देना|चाहिए|चाहिये|भेज दो|लगा दो|कर दो|डाल दो|लूँगा|लूंगा|लूँगी|लूंगी)")
SURE_RE = re.compile(ORDERED + r"|\d|(?<![\u0900-\u097F])(?:एक|दो|तीन|चार|पाँच|पांच|छह|सात|आठ|नौ|दस|हाफ|फुल|प्लेट)(?![\u0900-\u097F])")
# Where one request ends. "और" ends one only after a verb: "पनीर टिक्का और रायता हटा दीजिए" removes both.
REQUEST_END_RE = re.compile(rf"((?:है|हो) तो|(?:की|के) (?:जगह|बजाय))\s|({ORDERED}|(?<!\S)(?:दो|दें|देना|नहीं)|(?:हटा|निकाल|छोड़|घटा)\S+)\s+(?:और|and)\s")
COUNT = r"\d+|एक|दो|तीन|चार|पाँच|पांच|छह|सात|आठ|नौ|दस"
DISH = "[\uE000-\uF8FF]"  # refused_items() puts one such sign in place of each dish name
WITHOUT_RE = re.compile(rf"(?:बिना|without|no)\s+{DISH}(?:(?:\s+और\s+{DISH})+\s+के)?|{DISH}(?:\s+और\s+{DISH})*\s+के\s+बिना", re.I)
NEITHER_RE = re.compile(rf"(?<![\u0900-\u097F])(?:ना|न)\s+(?:तो\s+)?({DISH})")  # "ना रायता चाहिए ना गुलाब जामुन"
# A question about a dish is not an order for it, unless the caller also says to send it.
QUESTION_RE = re.compile(r"\?|(?<![\u0900-\u097F])(?:क्या|कितन[ाेी]|कैस[ाेी]|कौन|दाम|रेट|मिलत[ाेी])(?![\u0900-\u097F])")
COUNTED_RE = re.compile(rf"(?:{COUNT})\s+({DISH})(?=\s+और\s+(?!(?:{COUNT})\s))")  # "दो बिरयानी और फिरनी कितने की है" orders two
PRICE_RE = re.compile(r"कितन[ाेी]\s+(?:का|की|के)|(?:है|हैं|मिलेगा|मिलेगी|मिलता|मिलती)(?:\s+क्या)?\s*\?|है\s+क्या|दाम|रेट|कैस[ाी]")
SEND_RE = re.compile(ORDERED + r"|(?:भेज|दे|लगा|कर)\s+सकत[ाेी]|(?:दे|भेज|लगा|डाल)\s+(?:देना|दीजिएगा)|मँगव|मंगव|(?<!\S)(?:लाओ|भेजो|भेजिए|डालिए|लगाइए)")
TELL_RE = re.compile(r"(?:बता|समझा|सुना)\s*(?:दीजिए|दीजिये|दो|दें|देना)")  # "कितने की है, बता दीजिए" orders nothing
CLAUSE_RE = re.compile(r"[,।.!;]|(?<![\u0900-\u097F])(?:लेकिन|मगर|पर|बल्कि|बस)(?![\u0900-\u097F])|\bbut\b", re.I)
ONLY_REFUSED_RE = re.compile(r"\s*(?:(?:वो|वह|उसे|उसको|इसे|इसको|ये|यह|दोनों|सब|अब|अभी|मुझे|हमें|तो|जी|भैया|भाई|प्लीज़|please|ज़रा|बिल्कुल|फिर)\s+)*"
                             + NOT_WANTED, re.I)


# "दो पनीर टिक्का, नहीं नहीं, तीन कर दीजिए" changes how many. "नहीं, दो रायता" is about another dish.
NEW_COUNT_RE = re.compile(rf"(?:\s*(?:नहीं|नही|no)[\s,]*)+(?:{COUNT})\s+(?!{DISH})", re.I)


def refused_items(cart: Cart, transcript: str) -> set[str]:
    """Dishes the caller names only to say no to them, or to ask about them. Each request is judged on its own.

    "रायता हटा दीजिए, एक पनीर टिक्का" refuses the raita, not the paneer, and "प्याज़ मत डालिए" refuses no dish."""
    text, marks = transcript, {}
    names = [(name, i) for i, m in cart.menu.items() for name in [m["spoken"], *m.get("heard_as", [])]]
    for n, (name, item) in enumerate(sorted(names, key=lambda pair: -len(pair[0]))):
        marks[chr(0xE000 + n)] = item  # one sign per dish, so "मसाला" in a dish name isn't read as spice
        text = text.replace(name, chr(0xE000 + n))
    for c in {c for c in text if c in marks}:  # "एक चिकन बिरयानी, पर बिरयानी रहने दीजिए": its short name, if no other dish ends the same
        short = cart.menu[marks[c]]["spoken"].split()[-1]
        if sum(cart.menu[marks[o]]["spoken"].split()[-1] == short for o in {o for o in text if o in marks}) == 1:
            text = re.sub(rf"(?<!\S){re.escape(short)}(?=[\s,।.?!]|$)", c, text)
    refused = {marks[c] for found in WITHOUT_RE.findall(text) for c in found if c in marks}  # "बिना रायता के"
    text = WITHOUT_RE.sub(" ", TELL_RE.sub(" ", COOKING_RE.sub(" ", text)))
    text = REQUEST_END_RE.sub(lambda m: f"{m[0]}, ", text).replace("?", " ?,")
    pieces = [p for p in CLAUSE_RE.split(text) if p.strip()]
    for n, piece in enumerate(pieces):
        named = {marks[c] for c in piece if c in marks}
        neither = NEITHER_RE.findall(piece)
        if len(neither) > 1 or neither and NEITHER_RE.match(piece.strip()):
            refused |= {marks[c] for c in neither}
        following = pieces[n + 1] if n + 1 < len(pieces) and not any(c in marks for c in pieces[n + 1]) else ""
        asked = QUESTION_RE.search(piece) or not SURE_RE.search(piece) and PRICE_RE.search(following)
        later_order = any(SEND_RE.search(p) and not NOT_WANTED_RE.search(p) and not any(c in marks for c in p) for p in pieces[n + 1:])
        if asked and not SEND_RE.search(piece) and not later_order:  # "है क्या? एक दे दीजिए" is an order
            refused |= named - {marks[c] for c in COUNTED_RE.findall(QUESTION_RE.split(piece)[0])}
        no = NOT_WANTED_RE.search(piece) or (n + 1 < len(pieces) and ONLY_REFUSED_RE.match(pieces[n + 1])
                                             and not NEW_COUNT_RE.match(", ".join(pieces[n + 1:])))
        if not no and not SURE_RE.search(piece):  # a list: "पनीर टिक्का, रायता हटा दीजिए"
            for later in pieces[n + 1:]:
                if not any(c in marks for c in later) or SURE_RE.search(NOT_WANTED_RE.split(later)[0]):
                    break
                if NOT_WANTED_RE.search(later):
                    no = True
                    break
        refused |= named if no else set()
    return refused


def nudge(cart: Cart, transcript: str, made: list[dict]) -> tuple[str, str]:
    """When the model answers in words but skipped a tool the turn clearly needed: (what to tell it, tool to force).

    A model can say 'I've added that' or 'your order is confirmed' without calling a tool, and the
    caller would believe it. The cart, not the model's words, decides what happened, so ask again.
    The tool is forced only where calling it can't do harm: a wrong name or address is refused by the cart."""
    tried = {c["name"] for c in made}
    named = [i for i in cart.heard_items(transcript) if i not in cart.lines
             and not any(c["name"] in ("add_item", "remove_item") and c["arguments"].get("item_id") == i for c in made)]
    if named:  # "गुलाब जामुन नहीं" names a dish the caller doesn't want
        refused = refused_items(cart, transcript)
        named = [i for i in named if i not in refused]
    if named:
        return f"(The caller asked for {', '.join(named)}. Call add_item for it before you reply.)", "add_item"
    if cart.placed:
        return "", ""
    if cart.reviewed and cart.reviewed[0] < cart.turn and cart.reviewed[1] == cart._snapshot() \
            and "place_order" not in tried:
        return ("(The caller has heard the read-back. If they said yes, call place_order now. "
                "If they want a change, make it with the tools.)"), ""
    if cart.lines and not cart.suggested:
        return "(Call suggest_addons now and offer the caller only what it returns.)", "suggest_addons"
    if cart.suggested == cart.turn and cart.picks:
        return "", ""  # the caller hasn't answered the add-on offer yet, so the read-back waits
    if cart.lines and cart.details and "review_order" not in tried:
        return "(Items, name and delivery or pickup are all known. Call review_order now.)", "review_order"
    if cart.lines and not cart.details and "set_order_type" not in tried:
        return ("(Read everything the caller has said on this call. If they already gave their name and said "
                "delivery or pickup, call set_order_type now instead of asking again.)"), "set_order_type"
    return "", ""


def stray_items(cart: Cart, reply: str, made: list[dict]) -> list[str]:
    """Dishes the reply names that are neither in the cart nor offered this turn (an add-on or a sold-out swap)."""
    offered = set(cart.picks if cart.suggested == cart.turn else [])
    for c in made:
        offered.update(c["result"].get("offer_instead", []))
        if c["name"] == "remove_item":  # "I've taken the paneer tikka out" names it too
            offered.add(c["arguments"].get("item_id"))
    return [cart.menu[i]["spoken"] for i in cart.heard_items(reply) if i not in cart.lines and i not in offered]


def evon_turn(llm, usage: dict, messages: list[dict], tools: list[dict], cart: Cart,
              transcript: str) -> tuple[list[dict], str]:
    """Let the LLM call tools until it has something to say. Returns (tool calls made, its reply)."""
    made, nudged, choice, rephrased, doubted = [], 0, "auto", False, False
    for _ in range(10):  # a turn rarely needs more than three tool rounds; stop a loop early
        message = ask_evon(llm, usage, messages, tools, choice)
        messages.append(message.model_dump(exclude_none=True))
        choice = "auto"
        if not message.tool_calls:
            reply = TAG_RE.sub("", message.content or "").replace("*", "").strip()  # spoken: drop stray markup
            hint, force = nudge(cart, transcript, made) if nudged < 3 else ("", "")
            added = {c["arguments"].get("item_id") for c in made if c["name"] == "add_item" and c["result"].get("ok")}
            dropped = sorted(added & set(cart.lines) & refused_items(cart, transcript)) if not cart.placed and not doubted else []
            if dropped:  # "एक चिकन बिरयानी, पर बिरयानी रहने दीजिए": added, though the caller took it back
                doubted = True
                hint, force = (f"(The caller may have said no to {', '.join(dropped)} in that same sentence. Read it again. If they don't want it, "
                               "call remove_item now. If they do, change nothing.)"), ""
            if hint:
                messages.append({"role": "user", "content": hint})
                nudged += 1
                # Evon refuses tool_choice "required" when there is more than one tool, so name the function.
                choice = {"type": "function", "function": {"name": force}} if force else "auto"
                continue
            if reply and not in_devanagari(reply):
                # The model can answer in English or Hinglish letters even when asked for Hindi. Ask once more.
                messages.append({"role": "user", "content": "(Say that again in Hindi, in Hindi script.)"})
                continue
            wrong = stray_items(cart, reply, made)
            if wrong and not rephrased:
                # The model can say "I've added mutton korma" right after the cart refused it. Ask once more.
                rephrased = True
                messages.append({"role": "user", "content": f"(Your reply mentions {', '.join(wrong)}, which is not "
                                 "in the cart and not on offer. Say it again without mentioning it.)"})
                continue
            return made, reply
        for call in message.tool_calls:
            result = call_tool(cart, call.function.name, call.function.arguments)
            try:
                arguments = json.loads(call.function.arguments or "{}")
            except ValueError:
                arguments = {"raw": call.function.arguments}
            made.append({"name": call.function.name, "arguments": arguments, "result": result})
            messages.append({"role": "tool", "tool_call_id": call.id,
                             "content": json.dumps(result, ensure_ascii=False)})
    return made, ""  # no answer after ten rounds: hand the call to a person


def replay_turn(record: dict, cart: Cart) -> tuple[list[dict], str]:
    """--no-llm: run the tool calls a live run made (sample_evon_turns.json) against the cart, for free."""
    made = [dict(c, result=call_tool(cart, c["name"], c["arguments"])) for c in record["tool_calls"]]
    return made, record["reply"]


# ---------------------------------------------------------------------------
# make-sample: three callers, voiced by Timbre 3
# ---------------------------------------------------------------------------

def turn_file(audio_dir: Path, call: dict, n: int) -> Path:
    return audio_dir / call["id"] / f"turn_{n}.wav"


def load_calls(path: Path) -> list[dict]:
    calls = json.loads(path.read_text(encoding="utf-8"))["calls"]
    ids = [c["id"] for c in calls]
    if len(set(ids)) != len(ids):
        raise ValueError(f"Two calls share an id in {path.name}. Give every call its own id.")
    for call in calls:
        if not re.fullmatch(r"[A-Za-z0-9_]+", call["id"]):
            raise ValueError(f"Call id '{call['id']}' must be letters, numbers and _ only.")
        if not call["turns"]:
            raise ValueError(f"Call {call['id']} has no turns.")
    return calls


def make_sample(calls_path: Path, out: Path) -> None:
    calls = load_calls(calls_path)
    for call in calls:
        check_voice(call["voice"], call["id"])
        for text in call["turns"]:
            check_tags(text)
    client, billable = TimbreClient(), 0
    for call in calls:
        for n, text in enumerate(call["turns"], start=1):
            path = turn_file(out, call, n)
            client.synthesize(text, voice=call["voice"], model=MODEL, language=call["language"],
                              audio_config=AUDIO, output_file=path)
            billable += len(text)
            print(f"  {call['id']:<22} turn {n}  {seconds_of(path):4.1f}s  {text}")
    print(f"Saved {sum(len(c['turns']) for c in calls)} caller turns to {out}. Billable characters: {billable}")


# ---------------------------------------------------------------------------
# answer: every call, turn by turn
# ---------------------------------------------------------------------------

def kitchen_ticket(cart: Cart) -> str:
    """What the kitchen printer gets: English dish names, quantities, and where it goes."""
    p = cart.placed
    lines = [f"ORDER {p['order']}  {p['order_type'].upper()}  ready in {p['minutes']} min",
             f"{p['customer_name']}  {p['phone']}"]
    if p["order_type"] == "delivery":
        lines.append(f"{p['address']}, {p['area']}" if p["area"] not in p["address"] else p["address"])
    lines.append("-" * 32)
    lines += [f"{q:>3} x {cart.menu[i]['name']}" for i, q in p["items"].items()]
    lines.append("-" * 32)
    if p["delivery_fee"]:
        lines.append(f"Delivery fee  Rs {p['delivery_fee']}")
    lines.append(f"TOTAL  Rs {p['total']}  (cash on {'delivery' if p['order_type'] == 'delivery' else 'pickup'})")
    return "\n".join(lines) + "\n"


def open_list(path: Path, columns: list[str]) -> None:
    """Get a list such as orders.csv ready before the first paid request. Rows from earlier runs stay in it.
    If someone changed its columns, that file is kept under a new name and a new list is started."""
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.exists():
        try:
            with open(path, newline="", encoding="utf-8-sig") as f:
                same = next(csv.reader(f), None) == columns
        except UnicodeDecodeError:  # saved by a spreadsheet program in another encoding
            same = False
        if same:
            ends_well = path.read_bytes().endswith(b"\n")
            with open(path, "ab") as f:  # also fails here, before anything is paid for, if the file is locked
                f.write(b"" if ends_well else b"\r\n")
            return
        kept, n = path.with_name(f"{path.stem}_{datetime.datetime.now():%Y%m%d-%H%M%S}{path.suffix}"), 1
        while kept.exists():
            n += 1
            kept = path.with_name(f"{path.stem}_{datetime.datetime.now():%Y%m%d-%H%M%S}_{n}{path.suffix}")
        path.rename(kept)
        print(f"Note: the columns of {path.name} were changed, so it is kept as {kept.name} and a new {path.name} is started.")
    with open(path, "w", newline="", encoding="utf-8-sig") as f:  # utf-8-sig: Excel shows Hindi
        csv.writer(f).writerow(columns)


def add_row(path: Path, columns: list[str], row: dict) -> None:
    with open(path, "a", newline="", encoding="utf-8") as f:
        csv.DictWriter(f, fieldnames=columns).writerow(row)


def first_column(paths) -> list[str]:
    """The first value of every row in these lists, to see which numbers earlier runs gave out."""
    found = []
    for path in paths:
        with open(path, newline="", encoding="utf-8-sig", errors="replace") as f:
            found += [row[0].strip() for row in csv.reader(f) if row]
    return found


ORDER_COLUMNS = ["order", "call", "phone", "name", "type", "address", "area", "items", "subtotal", "delivery_fee",
                 "total", "ready_in_min"]


def carry_on_numbers(shop: dict, out: Path) -> None:
    """Start after the highest order number already in this folder, so two customers never hold the same number."""
    used = [p.stem for p in (out / "tickets").glob("*.txt")] + first_column(out.glob("orders*.csv"))
    used = [int(number) for number in used if re.fullmatch(r"[0-9]+", number)]
    if used and max(used) >= shop["next_order"]:
        shop["next_order"] = max(used) + 1
        print(f"Note: {out} already has orders up to {max(used)}. They are kept, and this run starts at "
              f"{shop['next_order']}. To start a separate list, use another --out folder.")


def answer(args) -> None:
    shop = load_restaurant(args.restaurant)
    calls = load_calls(args.calls)
    for call in calls:
        for n in range(1, len(call["turns"]) + 1):
            if not turn_file(args.audio, call, n).exists():
                raise ValueError(f"{turn_file(args.audio, call, n)} is missing. Run make-sample first.")

    llm, replay, usage = None, {}, {"calls": 0, "tokens": 0}
    if args.llm:
        missing = [k for k in ("LLM_BASE_URL", "LLM_MODEL") if not os.getenv(k, "").strip()]
        if missing:
            raise ValueError(f"Set {', '.join(missing)} in your .env file, or pass --no-llm.")
        import logging

        from openai import OpenAI
        logging.getLogger("httpx").setLevel(logging.WARNING)  # don't log request URLs
        llm = OpenAI(base_url=os.environ["LLM_BASE_URL"], api_key=llm_api_key(), max_retries=0)
    else:
        replay = json.loads(args.replay.read_text(encoding="utf-8"))
        gaps = [c["id"] for c in calls if len(replay.get(c["id"], [])) < len(c["turns"])]
        if gaps:  # checked up front, so a replay never stops halfway through a paid run
            raise ValueError(f"{args.replay.name} has no saved LLM turns for {', '.join(gaps)}. "
                             "Run without --no-llm for your own calls.")

    client = TimbreClient()
    tools = tool_specs(shop)
    log, orders, evon_turns = [], [], {}
    billable, prisma_seconds, everything = 0, 0.0, b""
    gap = bytes(int(0.5 * RATE) * 2)
    tickets, order_list = args.out / "tickets", args.out / "orders.csv"
    carry_on_numbers(shop, args.out)
    open_list(order_list, ORDER_COLUMNS)
    for call in calls:
        cart = Cart(shop, call["phone"])
        cart.check_names = llm is not None  # the dry run's pretend Prisma never hears a name
        messages =[{"role": "system", "content": system_prompt(shop)}]
        print(f"Call {call['id']} from {call['phone']}:")
        conversation, status = b"", "no order"
        for n in range(1, len(call["turns"]) + 1):
            cart.turn = n
            audio = turn_file(args.audio, call, n)
            transcript = transcribe(audio, shop, client.api_key)
            prisma_seconds += seconds_of(audio)
            cart.heard += " " + transcript
            messages.append({"role": "user", "content": f"{transcript}\n\n{state_note(cart)}".strip()})
            if llm is not None:
                made, reply = evon_turn(llm, usage, messages, tools, cart, transcript)
            else:
                made, reply = replay_turn(replay[call["id"]][n - 1], cart)
            evon_turns.setdefault(call["id"], []).append(
                {"tool_calls": [{"name": c["name"], "arguments": c["arguments"]} for c in made], "reply": reply})

            # What the caller hears: approved sentences for the read-back and the order, so prices can't drift.
            ok = {c["name"] for c in made if c["result"].get("ok")}
            if "place_order" in ok:
                spoken, status = placed(cart), f"order {cart.placed['order']} placed"
            elif "hand_to_staff" in ok or not reply and "review_order" not in ok:
                spoken, status = shop["say"]["handoff"], "handed to staff"
            elif "review_order" in ok:
                spoken, status = readback(cart), "read back, waiting for yes"
            else:
                spoken = f"{sold_out(cart, made)} {reply}".strip()
            check_tags(spoken)
            reply_path = args.out / "calls" / call["id"] / f"reply_{n}.wav"
            client.synthesize(spoken, voice=shop["voice"], model=MODEL, language=shop["language"],
                              audio_config=AUDIO, output_file=reply_path)
            billable += len(spoken)

            print(f"  caller           {transcript}")
            for c in made:
                result = c["result"]
                outcome = "ok" if result.get("ok") else result.get("problem", "?")
                extra = result.get("offer_instead") or [s["item_id"] for s in result.get("suggest", [])] or ""
                if c["name"] == "place_order" and result.get("ok"):
                    extra = f"order {result['order_number']}"
                shown = ", ".join(str(v) for v in c["arguments"].values() if v != "")
                print(f"    tool  {c['name']}({shown}) -> {outcome} {extra}".rstrip())
            print(f"  restaurant {seconds_of(reply_path):5.1f}s  {' '.join(TAG_RE.sub('', spoken).split())}")
            log.append({"call": call["id"], "phone": call["phone"], "turn": n, "transcript": transcript,
                        "tool_calls": made, "llm_reply": reply, "spoken": spoken,
                        "reply_file": str(reply_path.relative_to(args.out)), "cart": cart.view(), "status": status})
            rate, pcm = read_wav(audio)
            if rate == RATE:  # caller, then the restaurant's reply: one file to hear the whole call
                conversation += pcm + gap + read_wav(reply_path)[1] + gap
        if cart.placed:
            p = cart.placed
            tickets.mkdir(parents=True, exist_ok=True)
            (tickets / f"{p['order']}.txt").write_text(kitchen_ticket(cart), encoding="utf-8")
            orders.append({"order": p["order"], "call": call["id"], "phone": p["phone"], "name": p["customer_name"],
                           "type": p["order_type"], "address": p["address"], "area": p["area"],
                           "items": "; ".join(f"{q} x {shop['menu'][i]['name']}" for i, q in p["items"].items()),
                           "subtotal": p["subtotal"], "delivery_fee": p["delivery_fee"], "total": p["total"],
                           "ready_in_min": p["minutes"]})
            add_row(order_list, ORDER_COLUMNS, orders[-1])  # saved call by call, so a later failure loses no order
        write_wav(args.out / "calls" / call["id"] / "conversation.wav", conversation)
        everything += conversation + gap * 2
        print(f"  -> {status}")

    args.out.mkdir(parents=True, exist_ok=True)
    (args.out / "calls.json").write_text(json.dumps(log, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    (args.out / "evon_turns.json").write_text(json.dumps(evon_turns, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    write_wav(args.out / "conversation.wav", everything)
    print(f"Saved orders.csv, tickets, calls.json and conversation.wav to {args.out}. "
          f"{len(orders)} order(s) placed. Billable characters: {billable}. "
          f"Audio sent to Prisma: {prisma_seconds:.1f} s. Evon: {usage['calls']} calls, {usage['tokens']} tokens")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = parser.add_subparsers(dest="mode", required=True)
    m = sub.add_parser("make-sample", help="voice the sample callers with Timbre 3")
    m.add_argument("--calls", type=Path, default=HERE / "sample_calls.json")
    m.add_argument("--out", type=Path, default=HERE / "sample_calls")
    m.add_argument("--force", action="store_true", help="replace the sample that comes with this cookbook")
    a = sub.add_parser("answer", help="answer every call: Prisma, the LLM with cart tools, Timbre")
    a.add_argument("--calls", type=Path, default=HERE / "sample_calls.json", help="who called, from which number")
    a.add_argument("--audio", type=Path, default=HERE / "sample_calls",
                   help="folder with CALL_ID/turn_N.wav for every call (16-bit mono, up to 30 s each)")
    a.add_argument("--restaurant", type=Path, default=HERE / "restaurant.json")
    a.add_argument("--out", type=Path, default=HERE / "out")
    a.add_argument("--llm", action=argparse.BooleanOptionalAction, default=True,
                   help="--no-llm replays the tool calls saved in --replay instead of asking the LLM (free)")
    a.add_argument("--replay", type=Path, default=HERE / "sample_evon_turns.json")
    args = parser.parse_args()

    if args.mode == "make-sample":
        keep_sample(args.out, HERE / "sample_calls", args.force)
        make_sample(args.calls, args.out)
    else:
        answer(args)


if __name__ == "__main__":
    run(main)
```

</details>
