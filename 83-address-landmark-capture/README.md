# Address verification call with landmark capture

> **Reading this in VS Code, Notepad or TextEdit?** You're looking at the raw text, full of symbols like `#`, `**`, `|` and `` ``` ``. In **VS Code**, press **Ctrl + Shift + V** (Mac: **Cmd + Shift + V**) to see the formatted page, with real headings, bold text, tables and clickable links. On GitHub the page is formatted automatically.

Build an address verification call in Hindi for failed deliveries. A voice bot asks the customer for the address and landmark, reads it back, and saves clean fields for the courier.

> **Hear the result first:** open [sample.mp3](sample.mp3). It is 55 seconds: the bot says it is an AI, the customer gives an address and says "opposite the Hanuman temple", then corrects it to "behind the temple". The bot reads the corrected address back and she says yes. (The bot's questions in between are cut out.)

| | |
|---|---|
| **Time needed** | About 20 minutes the first time |
| **Cost** | About ₹3.40 to make the four sample calls (1,698 characters, 55 seconds of audio and about 3,300 Evon tokens). The test in [Step 4](#step-4-test-it-for-free) is free. |
| **Difficulty** | Intermediate. The sample needs no coding. A real phone line does. |
| **Language of the sample** | Hindi with some English, as people speak it. See [Which languages does this work with?](#which-languages-does-this-work-with) |
| **What else you need** | A Gnani key with **LLM access**, so it can use Evon ([why](#2-a-gnani-api-key)). The free test works without it. |

> **These are practice calls. No phone rings.** The customers, addresses and numbers are made up. Before you call real people, read [Before you call a real customer](#before-you-call-a-real-customer).

## Contents

1. [What this does, in plain words](#what-this-does-in-plain-words)
2. [Which languages does this work with?](#which-languages-does-this-work-with)
3. [What's in this folder](#whats-in-this-folder)
4. [Before you start (one time only)](#before-you-start-one-time-only)
5. [How to copy the commands in this guide](#how-to-copy-the-commands-in-this-guide)
6. [Run it, step by step](#run-it-step-by-step)
7. [Make it your own](#make-it-your-own)
8. [What it can get wrong](#what-it-can-get-wrong)
9. [Before you call a real customer](#before-you-call-a-real-customer)
10. [If something goes wrong](#if-something-goes-wrong)
11. [How it works, in one picture](#how-it-works-in-one-picture)
12. [For developers: how the code works](#for-developers-how-the-code-works)
13. [Privacy](#privacy)
14. [Cost](#cost)
15. [Next steps](#next-steps)

## What this does, in plain words

"Udaharan Courier" (उदाहरण means "example") is a made-up courier company. A driver came back with a parcel because the address said only "मंदिर के पास, कोरमंगला". Someone now has to phone the customer and find out which building, which lane, and whether the house is behind the temple or opposite it.

This program has that conversation. It turns "फ्लैट नंबर तीन सौ दो, बी विंग, गली नंबर पाँच" into separate boxes: flat, wing, street.

**On each turn of the call:**

| Step | What happens | Who does it |
|---|---|---|
| 1. Hear | The customer's words become text | **Prisma**, Gnani's speech-to-text service |
| 2. Hide | An OTP, card or phone number is taken out | Plain Python rules |
| 3. Sort | Flat, floor, lane, PIN code and "behind" or "opposite" are found by fixed rules. Names of buildings, areas and landmarks are sorted by AI. | Python, and **Evon**, Gnani's AI writing model |
| 4. Check | A word the customer didn't say is thrown away. The PIN code is compared with the state. | Plain Python rules |
| 5. Speak | The next question or the read-back is said aloud | **Timbre 3**, Gnani's text-to-speech service |

**What the bot does, and doesn't do:**

- **It says who is calling, and that it is an AI,** in its first two sentences.
- **It can't give anything away.** It knows the customer's name and phone number, and nothing else. The program refuses a delivery list with an address, an order or a price in it. The customer says the address, and the bot repeats only that.
- **It never asks for an OTP, money or card details,** and says so in the call. If someone reads out an OTP, it is hidden.
- **It saves nothing as confirmed without a clear yes.** "नहीं, मंदिर के पीछे" changes only the landmark, and the whole address is read back again.
- **It doesn't correct people.** If the PIN code doesn't fit the state, it asks once more. If it still doesn't fit, a person gets both.

**Every call ends in one of these ways:**

| Result | When |
|---|---|
| `confirmed by the customer` | They heard the whole address and said yes |
| `a person must check this` | Two unclear answers to one question, a PIN code that doesn't fit, two different flat numbers, a number that found no box, a name that may be cut short, or they asked for a person. The reason and their own words are saved. |
| `never call this number again` | They said "फोन मत करना" or similar. A request such as "पहुँचकर फोन कर देना" never does this. The number goes on a list at once, before the bot says goodbye, and the program skips it from then on. |
| `wrong number` | At any point in the call. This number is skipped from then on too. |
| `the customer was not there`, `asked to be called later` | The bot says goodbye and asks nothing more |
| `the call ended early` | The recordings ran out before a yes |

## Which languages does this work with?

| The customer speaks | What to expect |
|---|---|
| Hindi (`hi-IN`) | **Recommended.** Tested with four recorded sample customers. |
| Hindi mixed with English ("near SBI ATM", "B wing", "double zero") | Works for common address words. One sample customer does this. |
| Only English | Common phrases are in the word lists, but the bot still speaks Hindi. **Not tested** as audio. |
| Another Indian language | Not supported. The program knows a few ways to say "don't call me" in Marathi, Gujarati, Punjabi, Bengali, Tamil, Telugu, Kannada and Malayalam. They were **not tested** as audio. |

**Why Hindi script and not English letters?** The voice reads `गली` correctly because the script says exactly how it sounds. `gali` leaves it to guess. **Hindi typed in English letters is not recommended.**

**The Hindi wording needs a native speaker's check.** An AI wrote it. Please have a Hindi speaker read [call_script.json](call_script.json), above all `greeting`, `reason`, `read_back` and `do_not_call`.

> **Tip: typing in Hindi script without a Hindi keyboard.** Use [Google Input Tools](https://www.google.com/inputtools/try/) or the Hindi keyboard built into Windows, Mac or your phone. You type `mandir` in English letters and it turns into `मंदिर` as you go.

## What's in this folder

| File | What it is | Do you need to change it? |
|---|---|---|
| [capture_address.py](capture_address.py) | **The program itself.** You run this. | No |
| [dry_run.py](dry_run.py) | **The free tester.** Runs the program against a pretend Gnani service, so nothing is charged ([Step 4](#step-4-test-it-for-free)). | No |
| [deliveries.json](deliveries.json) | **Who to call:** four made-up customers. | **Yes**, for your own list ([how](#use-your-own-deliveries)) |
| [call_script.json](call_script.json) | **What the bot says**, and its voice. | **Yes**, to use your company's name ([how](#change-what-the-bot-says)) |
| [sample_customers.json](sample_customers.json) | **What the sample customers say.** | Only to change the test calls ([how](#add-your-own-test-customers)) |
| `sample_customers/` | **Their recordings**, one file per turn. They are Timbre 3 voices, not real people. | No |
| [sample_evon_turns.json](sample_evon_turns.json) | What Prisma heard and what Evon answered on a real run, saved so the free test can replay it. | No |
| [check_phrases.json](check_phrases.json) | 764 things customers may say, for the free test. | Add the ones you hear ([how](#teach-it-new-words)) |
| [.env.example](.env.example) | **A template for your private API key.** You copy it to a file called `.env`. | **Yes, once** ([Step 3](#step-3-add-your-api-key)) |
| [requirements.txt](requirements.txt) | The list of Python add-ons this program needs. | No |
| [sample.mp3](sample.mp3) | What the result sounds like. | No |
| `out/` | Appears after your first run. Recordings and results are saved here. | No |
| `.venv/` | Appears after [Step 1](#step-1-make-a-private-python-space). Python's private copy of the add-ons. | No |

**Everything you need is in this folder.** You don't need any other folder or download besides Python, the add-ons from [Step 2](#step-2-install-the-add-ons) and your API key.

## Before you start (one time only)

You need three things. If you have already done this for another cookbook, skip to [How to copy the commands](#how-to-copy-the-commands-in-this-guide).

### 1. Python 3.10 or newer

Python is the language this program is written in.

- **Windows:** download it from [python.org/downloads](https://www.python.org/downloads/). When the installer opens, **tick "Add python.exe to PATH"** at the bottom before you click **Install**.
- **Mac:** download it from [python.org/downloads](https://www.python.org/downloads/) and run the installer.

### 2. A Gnani API key

This is a password that lets the program use Gnani's services and bills your account. Sign up at [app.gnani.ai](https://app.gnani.ai) and copy your key. It starts with `vach_`.

**Your key needs LLM access, so it can use Evon.** If you're not sure, the program tells you on the first real run (see [If something goes wrong](#if-something-goes-wrong)). The free test in [Step 4](#step-4-test-it-for-free) works without it.

### 3. A terminal open in this folder

A **terminal** is a window where you type commands.

- **Windows:** open this folder (`83-address-landmark-capture`) in File Explorer. Click the address bar at the top, type `powershell` and press **Enter**. A blue or black window opens, already inside this folder.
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

This makes the four sample calls against a pretend version of Gnani's services on your own computer. **Nothing is sent and nothing is charged.**

**Windows:**

```powershell
python dry_run.py capture_address.py call --no-llm --out out/test
```

**Mac:**

```bash
python3 dry_run.py capture_address.py call --no-llm --out out/test
```

**You should see** the four calls, line by line. `evon` is what the AI suggested:

```text
Delivery D101:
  bot       नमस्ते, मैं उदाहरण कूरियर की एआई असिस्टेंट हूँ, इंसान नहीं। यह कॉल रिकॉर्ड हो रही है। क्या मेरी बात मीरा शर्मा जी से हो रही है?
  customer  हाँ जी, मैं मीरा बोल रही हूँ।
  ...
  customer  फ्लैट नंबर 302। B wing, तीसरी मंज़िल, Sunrise apartment, गली नंबर 5, कोरमंगला।
    evon    {"flat": "302", "building": "Sunrise apartment", "street": "गली नंबर 5", "area": "कोरामंगला", "landmarks": [], "city": "", "state": ""}
  bot       पास की कोई पहचान बताइए। आपका घर उसके सामने है, पीछे है, बगल में है या पास में?
  customer  हनुमान मंदिर के सामने।
    evon    {"landmarks": [], "city": "None", "state": "None"}
  ...
  customer  नहीं, मंदिर के सामने नहीं, मंदिर के पीछे।
    evon    {"landmarks": [], "state": "None"}
  bot       मैं दोहराती हूँ। फ्लैट नंबर तीन सौ दो, तीसरी मंज़िल, B wing, Sunrise apartment, गली नंबर पाँच, कोरमंगला, हनुमान मंदिर के पीछे, बेंगलुरु, कर्नाटक। पिन कोड पाँच, छह, शून्य, शून्य, तीन, चार। क्या यह पता सही है?
  customer  हाँ, सही है।
  bot       धन्यवाद। पता नोट हो गया है। नमस्ते।
  result    confirmed by the customer
    flat      फ्लैट नंबर 302
    floor     तीसरी मंज़िल
    wing      B wing
    building  Sunrise apartment
    street    गली नंबर 5
    area      कोरमंगला
    landmark  हनुमान मंदिर के पीछे   [behind]
    city      बेंगलुरु
    state     कर्नाटक
    pin_code  560034
...
Saved 4 call(s) to out\test. Billable characters: 1698. Prisma audio: 55.0 s. Evon: 0 call(s), 0 tokens (0 of them output). Used again, not paid again: 2.
[dry run] 28 request(s), 1698 billable characters
```

(On a Mac the folder is shown as `out/test`.)

Look at Evon's lines above. It spelled the area "कोरामंगला", and it missed the temple both times. The result still has the customer's own "कोरमंगला" and "मंदिर के पीछे", because the fixed rules read those from her words.

**Then test what customers may say, and what can go wrong.** This is free too, and takes about 10 seconds:

**Windows:**

```powershell
python dry_run.py selftest
```

**Mac:**

```bash
python3 dry_run.py selftest
```

**You should see** `ok` on every line:

```text
ok    'don't call me' is obeyed, and similar words are not mistaken for it: 148 of 148
  ok    'call me when you reach' never blocks, and 'not at night' goes to a person: 120 of 120
  ok    is it the customer?: 62 of 62
  ok    spoken PIN codes: 58 of 58
  ok    OTPs, cards and phone numbers hidden, house numbers kept: 129 of 129
  ok    flat, floor, wing, lane, sector and place words: 46 of 46
  ok    a clear yes, and nothing else, is a yes: 56 of 56
  ok    names stay whole, and every word lands in a field or in also_said: 40 of 40
  ok    'wrong number' in the middle of a call: 21 of 21
  ok    a good address is confirmed, and any word that finds no field goes to a person: 84 of 84
  ok    whole calls end right, and every field holds only the customer's words: 96 of 96
  ok    Evon never sees an OTP or a PIN code: 143 of 143
  ok    no word of an address is lost when Evon finds nothing: 98 of 98
  ok    Evon's real answers, put right by the rules: 12 of 12
  ok    digits read as words: 7 of 7
  ok    saving, and nothing paid for twice: 20 of 20
  ok    files, keys and old Windows text encoding: 24 of 24
[dry run] 1164 of 1164 checks passed. Nothing was sent to Gnani.
```

(Two checks are only for Windows, so a Mac shows 1162 of 1162.)

**You can also try one PIN code by typing it.** This needs no key:

**Windows:**

```powershell
python capture_address.py pin "पाँच छह डबल ज़ीरो तीन चार" --place पुणे
```

**Mac:**

```bash
python3 capture_address.py pin "पाँच छह डबल ज़ीरो तीन चार" --place पुणे
```

**You should see:**

```text
PIN code: 560034
PIN code 560034 does not fit Maharashtra. The bot would ask again.
```

### Step 5: Make the sample calls for real

This uses your key and costs about ₹3.40. The recordings are already in this folder, so you don't need to make them. No phone rings.

**Windows:**

```powershell
python capture_address.py call
```

**Mac:**

```bash
python3 capture_address.py call
```

**You should see** the same four calls. It takes about 30 to 40 seconds. This is the second one, where the customer reads out an OTP and then gives a PIN code from another state:

```text
...
Delivery D102:
  ...
  customer  मेरा ओटीपी है [hidden]।
  bot       कृपया ओटीपी, पिन, कार्ड, आधार या मोबाइल नंबर मत बताइए। इनकी ज़रूरत नहीं है। अपना मकान या फ्लैट नंबर, बिल्डिंग, गली और इलाका बताइए।
  customer  मकान नंबर 12, गली नंबर 7, शिवाजी नगर। Near SBI ATM, opposite the water tank.
    evon    {"flat": "12", "building": "", "street": "", "area": "शिवाजी नगर", "landmarks": ["Near SBI ATM", "opposite the water tank"], "city": "", "state": ""}
  bot       शहर, राज्य और छह अंकों का पिन कोड बताइए।
  customer  पुणे, महाराष्ट्र, पिन कोड 560034।
  bot       यह पिन कोड बताए गए शहर या राज्य से मेल नहीं खाता। कृपया शहर, राज्य और पिन कोड फिर से बताइए।
  customer  पुणे, पिन कोड 560034।
  bot       धन्यवाद। हमारी टीम से एक व्यक्ति इसे देखेंगे और ज़रूरत हुई तो आपसे बात करेंगे। नमस्ते।
  result    a person must check this
            - PIN code 560034 does not fit Maharashtra
  ...
Delivery D103:
  ...
  customer  बार-बार फोन मत किया करो, मेरा नंबर अपनी लिस्ट से हटा दो।
  bot       ठीक है, अब इस नंबर पर ऐसी कॉल नहीं आएगी। माफ़ कीजिए। नमस्ते।
  result    never call this number again
Delivery D104:
  ...
  customer  wrong number है भाई, यहाँ कोई रमेश नहीं रहता।
  bot       माफ़ कीजिए, आपको तकलीफ़ हुई। नमस्ते।
  result    wrong number
Saved 4 call(s) to ...\83-address-landmark-capture\out. Billable characters: 1698. Prisma audio: 55.0 s. Evon: 4 call(s), 3268 tokens (261 of them output). Used again, not paid again: 2.
```

Evon and Prisma can answer a little differently next time.

**Run it again and D103 and D104 are skipped.** One asked not to be called and the other is a wrong number, so both are in `do_not_call.json`. The other calls cost nothing the second time: answers you have paid for are kept. Add `--fresh` to pay for new ones.

### Step 6: Look at the results

Everything is in the `out` folder:

| File | What's in it |
|---|---|
| `addresses.csv` | **Start here.** One row for each delivery: the result, the reason a person must look, each address field, and what the customer said. Opens in Excel. |
| `D101.wav` | The whole call. A turn with an OTP is silent. |
| `calls.json` | Every turn, and for each field the words it came from |
| `do_not_call.json` | Numbers that must not be called again, and why. A number counts by its last ten digits, so `+91` or spaces make no difference. **Don't delete it,** or a `do_not_call_2.json` next to it. |
| `paid.json`, `evon_turns.json`, `voice/` | Answers already paid for, so a rerun doesn't pay twice |

One field in `calls.json`:

```json
"landmark": [
  {
    "value": "हनुमान मंदिर के पीछे",
    "kind": "landmark",
    "words": "हनुमान मंदिर के सामने। / नहीं, मंदिर के सामने नहीं, मंदिर के पीछे।",
    "position": "behind"
  }
]
```

**Columns to know in `addresses.csv`:**

- `for_the_person`: why this call needs a person. Empty when nothing does.
- `landmark_position`: `behind`, `opposite`, `next_to`, `before`, `near` and so on. "सामने" is always `opposite`, and never turned into "near".
- `also_said`: words that found no field, and wishes such as "पहुँचकर फोन कर देना". **Read it.** If a word in it may be part of the address, `for_the_person` names it too.
- `customer_words`: everything the customer said, with secrets hidden.

If `addresses.csv` is open in Excel during a run, the results go to `addresses_2.csv` and the program tells you. The next run reads every `do_not_call` file it finds, `do_not_call_2.json` included.

## Make it your own

### Use your own deliveries

Copy [deliveries.json](deliveries.json), name the copy `my_deliveries.json`, and change what's inside:

```json
{
  "deliveries": [
    {"id": "P1", "name": "सुनीता वर्मा", "name_in_english": "Sunita Verma", "phone": "+910000000201"}
  ]
}
```

- Write `name` in Hindi script, so the voice says it properly. `name_in_english` is optional. It helps when Prisma writes the name in English letters.
- **Don't add the old address, the order or the price.** The program stops if you do. A stranger who picks up can't be told what the program doesn't know.

### Add your own test customers

**1. Write what they say.** Copy [sample_customers.json](sample_customers.json), name the copy `my_customers.json`, and use the same `id` as in your deliveries:

```json
{
  "customers": [
    {
      "id": "P1",
      "voice": "Vasudha",
      "turns": [
        "हाँ, बोल रही हूँ।",
        "मकान नंबर बारह, गली नंबर सात, शिवाजी नगर।",
        "पानी की टंकी के बगल में।",
        "पुणे, महाराष्ट्र, पिन कोड चार एक एक शून्य शून्य पाँच।",
        "हाँ, सही है।"
      ]
    }
  ]
}
```

A line is used only when its turn comes, so write them in the order of the bot's questions.

**2. Try it as text.** This asks Evon (a few paise) but makes no audio:

**Windows:**

```powershell
python capture_address.py call --deliveries my_deliveries.json --customers my_customers.json --text --out out/my_text
```

**Mac:**

```bash
python3 capture_address.py call --deliveries my_deliveries.json --customers my_customers.json --text --out out/my_text
```

**3. Give them a voice** with Timbre:

**Windows:**

```powershell
python capture_address.py make-sample --customers my_customers.json --out out/my_customers
```

**Mac:**

```bash
python3 capture_address.py make-sample --customers my_customers.json --out out/my_customers
```

**4. Make the call:**

**Windows:**

```powershell
python capture_address.py call --deliveries my_deliveries.json --customers my_customers.json --audio out/my_customers --out out/my_calls
```

**Mac:**

```bash
python3 capture_address.py call --deliveries my_deliveries.json --customers my_customers.json --audio out/my_customers --out out/my_calls
```

**To use your own voice instead of step 3,** record each answer on your phone or computer. Save the files as `out/my_customers/P1/turn_1.wav`, `turn_2.wav` and so on, each up to 30 seconds, one for every line in `turns`. They must be 16-bit mono WAV at 16000 Hz. The free tool [ffmpeg](https://ffmpeg.org/download.html) converts other formats (the same command on Windows and Mac):

```text
ffmpeg -i answer.m4a -ac 1 -ar 16000 -c:a pcm_s16le turn_1.wav
```

Ask permission before you record anyone else. **Own recordings are the best test you can do:** say your real kind of address the way you say it to a driver, but with invented numbers.

### Change what the bot says

The sentences are in [call_script.json](call_script.json). Put your company's name in `company`. Keep the words in curly brackets, because Python fills them in.

**The program refuses a script that breaks these rules,** before anything is charged:

- The greeting must say within two sentences that the caller is an AI.
- `reason` must say that you never ask for an OTP, money or card details.
- No sentence may seem to ask for an OTP, a password, a card or money. "ओटीपी मत बताइए" is fine.

These are simple word checks, so **a person must still read the script.** Leave advertising out of it too: one offer can change which rules the call falls under ([why](#before-you-call-a-real-customer)).

`listen_for` is a list of words Prisma should expect. Add the areas you deliver to.

### Change the voice

Set `voice` in [call_script.json](call_script.json). The sentences are written for a woman's voice (`दोहराती हूँ`). For a man's voice, change them to match (`दोहराता हूँ`).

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

You can put these 13 tags in a sentence, for example `<slow>` before the read-back. The sample uses none, and they are **not tested** here. Any other tag stops the program before anything is charged. Tags count as characters you pay for.

`<giggle>` `<laugh>` `<sigh>` `<exhales>` `<sniffles>` `<yawns>` `<coughs>` `<clears throat>` `<whispers>` `<shouting>` `<excited>` `<slow>` `<pauses>`

### Teach it new words

People will say things the word lists don't know. When you find one in `customer_words`:

**1. Add it to [check_phrases.json](check_phrases.json)** with what should happen:

```json
{"kind": "stop", "said": "अब कॉल आया तो शिकायत कर दूँगा", "expect": true}
```

| `kind` | What it checks | `expect` |
|---|---|---|
| `stop` | Is this "don't call me again"? | `true` or `false` |
| `calls` | What does it say about calls? | A list of right answers: `"stop"`, `"limit"` (not at night, not the guard) or `""` (nothing against calls) |
| `who` | Is it the customer? | `"yes"`, `"not_me"`, `"later"`, `"stop"` or `"unclear"` |
| `confirm` | Is it a clear yes to the read-back? | `"yes"` or `"not_yes"` |
| `pin` | Which PIN code is it? | The six digits, or `"ask"` |
| `wrong` | Is this "wrong number" in the middle of a call? | `true` or `false` |
| `parts`, `secret`, `words`, `address` | Flat, floor, lane and place words; what must be hidden; names that must stay whole; whole calls that must be confirmed, or go to a person | Copy a line of that kind from the file and change it |

**2. Run `selftest`** ([Step 4](#step-4-test-it-for-free)). A `FAIL` line shows the phrases the program gets wrong.

**3. Add the word** to the matching list in [capture_address.py](capture_address.py): `STOP_RE`, `NO_CALL_RE` and `REMOVE_RE` for "don't call", `NOTHING` for words that say nothing about an address, `YES_CORE` for yes, `POSITIONS` for place words, `CITIES` for cities. Run `selftest` again, to see that nothing else broke.

## What it can get wrong

**How well does it do?** The word rules were tried on phrases that were kept aside and written without sight of the rules. The score that counts is the first try, before anything was fixed:

| Phrases kept aside | Right at the first try |
|---|---|
| First set: 70 phrases of every kind | 67 |
| Second set: 100 harder phrases, about codes, house numbers, names, "remove my number" and "wrong number" | 84 |
| Third set: 20 about being called, 15 "don't call me", 20 whole addresses | 46 |

In the second set, all 24 about "don't call me" were right. Two codes got through, and five numbers that belonged to the address were hidden by mistake. Four people who said "wrong number" were asked for the address again.

In the third set, all 20 sentences such as "call me when you reach" were understood, and none blocked the number. But **4 of the 15 "don't call me" sentences were missed.** Of the 15 good addresses, 4 went to a person for no good reason. After the fixes it is 1 in 30, counting the 15 that were open during the work.

All the misses are fixed, so `selftest` now shows no failures. **Expect real customers to find more.** The phrases were written by an AI, not taken from real calls.

**When the program isn't sure, it hides or asks.** Five examples you will meet:

- **"जी 12" goes to a person.** "जी" is the letter G and also a polite "yes". "फ्लैट जी 12" is clear.
- **"जी कहिए" is not taken as "yes, this is Meera".** Anyone who picks up may say it, so the bot asks again. "हाँ जी, बोल रहे हैं" answers the question, so it counts.
- **"रात में फोन मत करना" and "गार्ड को फोन मत करना, मुझे करना" don't block the number.** The sentence goes to a person as a note.
- **A word it can't place sends the call to a person:** "ईस्ट", "नीले गेट वाला घर" or "अब मैं वहाँ नहीं रहती". Greetings, thanks and "घंटी बजा दीजिए" don't.
- **A bare number after talk of an OTP or a message is hidden,** even if it was a flat number. The bot asks again. "फ्लैट 302" is kept.

**A person must check these:**

| What can go wrong | What to do |
|---|---|
| **"Don't call me" in words it doesn't know.** The program would go on asking. | Read `customer_words` for every call the same day. Add the number to `do_not_call.json` by hand. |
| **A name in the wrong box.** Evon can put a building in `area`, or an area in `building`. The words are the customer's, and the read-back sounds right, so nobody notices. | Read the row before it goes on a label. |
| **A detail that found no box,** such as "नीले गेट वाला घर". It is not read back. The call goes to a person, unless the program takes the words for small talk. | Read `for_the_person` and `also_said`. Every word that found no box is in `also_said`, apart from small words such as है and में. |
| **Prisma hears a wrong word clearly,** such as another flat number. Only the read-back can show it. | Don't shorten the read-back. |
| **A real address that is wrong.** The program doesn't know if a building exists. | The driver or your map service must check. |
| **A place word it doesn't know.** | It stays out of the landmark, and the call goes to a person. |

**What the PIN code check can and can't do.** It needs six digits, and the first can't be 0. Then it compares the **first two digits** with the state. So it catches a Bengaluru PIN code for Pune, but **not** a wrong PIN code inside the same state. The list of digits for each state comes from [Wikipedia's page on PIN codes](https://en.wikipedia.org/wiki/Postal_Index_Number), because India Post's own list couldn't be opened, and it is loose at state borders. For real use, check the full PIN code against India Post's data. The program knows about 180 city names and spellings. For any other place, the bot asks for the state.

**The bot never fixes or completes a PIN code.** With five digits, or two different PIN codes in one answer, it asks again.

## Before you call a real customer

This cookbook makes **practice calls** from recordings. For a real phone line, see the **Pharmacy refill reminder calls with Twilio** (cookbook 68). The conversation is in the `AddressCall` class, which has no network code, so it can sit behind any line.

### The rules in India

> **Rules checked on 25 Dec 2026.** This is general information, not legal advice. An AI read the pages below, and no lawyer has checked this table. Rules change, so check the latest official guidelines before you call real people. Start with [TRAI's list of regulations](https://trai.gov.in/release-publication/regulations).

TRAI is India's telecom regulator. Its rules for business calls are the [TCCCPR 2018](https://www.trai.gov.in/sites/default/files/2026-05/CA_21052026.pdf) (TRAI's own combined copy, for easy reading only). They changed again in [September](https://www.trai.gov.in/sites/default/files/2026-09/PR_No119of2026.pdf) and [November 2026](https://trai.gov.in/sites/default/files/2026-11/Regulation_TCCCPR_04112026.pdf).

| Question | What TRAI's pages say | What it means here |
|---|---|---|
| **Which number may I call from?** | Courier, express and parcel companies were in the first group told to move their service and transactional calls to numbers that start with **1601** ([direction of 10 Aug 2026](https://www.trai.gov.in/sites/default/files/2026-08/Direction_10082026.pdf)). Phone companies had 90 days, so until about 8 Nov 2026. Larger online shops, retail chains and food apps got 180 days from 27 Nov 2026 ([second direction](https://www.trai.gov.in/sites/default/files/2026-11/Direction_27112026.pdf)). | Ask your phone company for a 1601 number. Don't call from a normal mobile number. |
| **What kind of call is this?** | A **service call** tells a customer something about a product or service, "information regarding delivery of goods or services" included. It needs no separate consent. Any advertising makes the call **promotional**, with stricter rules. | TRAI doesn't say how a call that **asks** for an address is classed. **Ask your phone company in writing.** Keep offers out of the script. |
| **May a computer make the call?** | Tell your phone company in advance and in writing that you use automatic calls, and why. After the September change, calls started by software, artificial voices included, must be declared with the numbers they come from. Undeclared ones count as spam. | Do this before the first call. |
| **At what time?** | 9 pm to 10 am is switched off by default for business calls. The rules treat kinds of calls differently. | Call between 10 am and 9 pm. **The program doesn't check the time.** |
| **What if they say stop?** | People can block and report business calls on [1909](https://trai.gov.in/preference-registration). After someone takes back consent, you must wait 90 days before asking for it again. | The program never calls that number again, written with or without `+91`, as long as you keep using the same `out` folder. Copy `do_not_call.json` to your other systems. |

**Not confirmed:** the full text of the September change was not read, only TRAI's press release. One part of it starts on a date TRAI has yet to announce.

**Data protection.** Names, phone numbers and addresses are personal data. The main duties under India's data protection law start on 13 May 2027, says a [government press release](https://www.pib.gov.in/PressReleseDetailm.aspx?PRID=2336151). Plan how you tell people what you keep, and for how long.

### A checklist

1. Someone has read the latest official rules and asked your phone company the questions above.
2. A Hindi speaker has read and heard every sentence.
3. Someone is there to answer when the bot says "हमारी टीम से एक व्यक्ति".
4. Someone reads `customer_words`, `also_said` and `for_the_person` the same day.
5. `do_not_call.json` is checked before every call, by every system that calls.
6. Your drivers never ask for an OTP on the phone in the company's name. The bot has just told people you don't.
7. The first calls go to your own team, with noise, accents and a bad line.

## If something goes wrong

The program checks your files before it sends anything, so most mistakes cost nothing. Find the message you see:

| You see | What it means | How to fix it |
|---|---|---|
| `running scripts is disabled on this system` (Windows) | Windows blocks the activate command by default. | Run `Set-ExecutionPolicy -Scope Process Bypass`, answer `Y`, then run `.venv\Scripts\activate` again. This only affects the window you have open. |
| `python is not recognized` or the Microsoft Store opens (Windows) | Python isn't installed, or "Add python.exe to PATH" wasn't ticked. | Run the Python installer again, choose **Modify**, and tick **Add Python to environment variables**. Then close and reopen the terminal. |
| `command not found: python` (Mac) | A Mac calls it `python3`. | Use the **Mac** boxes in this guide. |
| `No module named 'dotenv'`, `'requests'` or `'openai'` | The add-ons aren't installed, or `(.venv)` isn't active. | Run [Step 1b](#step-1-make-a-private-python-space), then [Step 2](#step-2-install-the-add-ons) again. |
| `Error: Set GNANI_API_KEY in your environment or in a .env file.` | The program can't find your key. | Check there is a file named exactly `.env` (not `.env.txt`) in this folder, with your key in it. See [Step 3](#step-3-add-your-api-key). |
| `.env.txt` instead of `.env` (Windows) | Notepad added `.txt` when saving. | Run `ren .env.txt .env` in the terminal. |
| `Error: GNANI_API_KEY should start with vach_...` | The key was pasted with extra characters. | Make sure the line in `.env` is `GNANI_API_KEY=vach_...` with no quotes or spaces. |
| `Timbre API returned 401: ...` or `Prisma returned 401: ...` | The key is wrong or has expired. | Copy a fresh key from [app.gnani.ai](https://app.gnani.ai). |
| `Evon returned 401. ...` or `403` | The key is wrong, or can't use Evon yet. The rest of the line says which. | Copy a fresh key, or ask Gnani to turn on LLM access for yours. |
| `Error: Set LLM_BASE_URL, LLM_MODEL in your .env file, or pass --no-llm.` | The Evon lines are missing from `.env`. | Copy them from [.env.example](.env.example). |
| `Error: Set LLM_API_KEY in your .env file to your key for ...` | `LLM_BASE_URL` points at another AI provider, and your Gnani key is never sent there. | Put that provider's key in `LLM_API_KEY`, or set `LLM_BASE_URL` back to `https://api.vachana.ai/v1`. |
| `Retrying (1 of 5): ...` | Too many requests at once, or a short network problem. | Nothing. The program tries again by itself. |
| `failed  Prisma returned 429 on all 6 tries. ...`, `Evon is busy ... on all 4 tries. ...` or `Could not reach ...` | Too many requests with your key, or no internet. | Wait a minute and run it again. What you paid for is kept. |
| `Error: 1 call(s) not finished: ...` | A call stopped. The reason is next to `failed` above. | Fix the reason, then add the `--only` the message shows. After two failed calls in a row the program stops trying. |
| `skipped   this number is in do_not_call.json: ...` | They asked not to be called, or it was a wrong number. | Nothing, that is right. For another test, use a new `--out` folder. |
| `Error: Take address out of deliveries.json. ...` | A delivery has a field the program must not know. | Remove it ([why](#use-your-own-deliveries)). |
| `Error: The greeting in call_script.json must say ... an AI ...` | The AI line was taken out. | Put it back. It is there on purpose. |
| `Error: The reason sentence in call_script.json must say that the call never asks for an OTP, ...` | That promise was taken out. | Put it back. |
| `Error: The '...' sentence in call_script.json seems to ask for an OTP, a card or money: ...` | A sentence names one of these without "नहीं" or "मत". | Reword it. |
| `Error: The '...' sentence in call_script.json must use exactly these words in curly brackets: ...` | A word in curly brackets is missing or misspelled. | Use the ones the message lists. |
| `Error: greeting in call_script.json is empty or is not text in quotes. ...` | A sentence has no words, or its quotes are missing. | Write it, in quotes. |
| `Error: say in call_script.json must be a group ...` or `Error: listen_for in call_script.json must be a list ...` | The brackets are missing or of the wrong kind. | Compare it with the sample. |
| `Error: 'Laxmi' (call_script.json) is not a voice this cookbook uses. ...` | The voice name is misspelled. | Copy it from [the 13 voices](#the-13-voices). |
| `Error: Unknown audio tag(s) ['wisper'] in ...` | A tag is misspelled. | Use one of [the 13 tags](#add-feelings-with-audio-tags). |
| `Error: Missing field 'name' in an input file. ...` or `Error: phone is empty for a delivery in ...` | A field is missing, misspelled or empty. | Compare your file with the sample. |
| `Error: deliveries.json is not valid JSON: Expecting ',' delimiter: line 5 ...` | A comma, quote or bracket is missing or extra near that line. | Compare it with the sample. |
| `Error: ... must start with { ...`, `Error: deliveries in ... must be a list ...`, `Error: customers in ... must be a list ...` or `Error: turns of customer ... must be a list ...` | Part of the file has another shape than the sample. | Copy the sample again and change only the values. |
| `Error: Two deliveries in ... have the same id. ...` or `Error: Delivery id '...' must be letters, numbers and _ only.` | A mistake in an `id`. | Give each delivery its own simple `id`. |
| `Error: No delivery 'D9' in deliveries.json. ...` | `--only` has an id that isn't in the file. | Use one the message lists. |
| `Error: sample_customers.json has nobody to answer for delivery 'P1'. ...` | A practice call needs a customer with the same `id`. | Add one ([how](#add-your-own-test-customers)). |
| `Error: ...turn_1.wav is missing. Run make-sample first, or pass --text.` | A customer has no recording. | Run `make-sample` for them, or add `--text`. |
| `Error: turn_1.wav must be a 16-bit mono WAV at 16000 Hz. ...` or `Error: could not read a WAV file ...` | The recording is in another format. | Convert it with the command in the message. |
| `Error: ...turn_1.wav is empty (0 bytes). ...` or `Error: ...turn_1.wav is not a WAV file ...` | The recording failed, or has only the name of a WAV file. | Record it again, or convert it with the command under [Add your own test customers](#add-your-own-test-customers). |
| `Error: turn_1.wav is 42.0 s. Each customer turn must be 0.3 to 30 seconds.` | The recording is too long, or empty. | Cut it, or record it again. |
| `Error: sample_evon_turns.json has no saved turns for '...'. Run without --no-llm.` | `--no-llm` only knows the sample customers. | Leave out `--no-llm`. |
| `Error: sample_customers is the sample that comes with this cookbook, so it was not replaced. ...` | You ran `make-sample` without `--out`. Nothing was charged. | Add `--out out/my_customers`. |
| `Error: File not found: ...` | A file name is misspelled, or you are in another folder. | Check the name, and that the terminal is in this folder. |
| `Error: ... is not saved as UTF-8. ...` | The file was saved in another format. | In your editor choose **Save As**, then the encoding **UTF-8**. |
| `note ... addresses.csv is open in another program, such as Excel, ...` | Nothing is lost. The line names the file that has the results. | Close Excel before the next run. |
| `Error: ... is open in another program. Close it and run again.` | A file the program must copy or replace is in use. | Close the program that has it open. |
| `Note: ... already has results. A copy of them is now in ...earlier_1.` | You made the same call again. | Nothing. Delete the `earlier_` folders when you don't need them. |
| `Error: --out ... is a file. Give a folder name.` | `--out` names a file. | Give a folder, such as `out/test`. |
| `Error: The do-not-call list in ... can't be saved ..., so nobody is phoned. ...` | The program can't write the list. It stops, so that nobody is called by mistake. | Close the program that has the file open, or free up disk space. Then run it again. |
| `note      the goodbye was not spoken, but the result is saved. ...` | Timbre failed on the last sentence. A "don't call me" is already on the list. | Nothing. |
| `Error: do_not_call.json is not valid JSON: ...` | The do-not-call list was changed by hand and is broken. The program won't call anyone without it. | Fix the comma or quote near that line. **Don't delete the file.** |
| `result    the call ended early` | The recordings ran out before the call was finished. | Add the missing turns to your customers file. |

## How it works, in one picture

```mermaid
flowchart LR
  A[Customer] --> B[Prisma<br/>speech to text]
  B --> C[Python<br/>hides OTPs, hears<br/>don't call me]
  C --> D[Python<br/>flat, floor, lane,<br/>PIN, behind or opposite]
  C --> E[Evon<br/>building, area,<br/>landmark]
  D --> F[Python<br/>only the customer's words,<br/>PIN fits the state?]
  E --> F
  F -->|next question<br/>or read-back| G[Timbre 3]
  G --> A
  F -->|after a clear yes| H[addresses.csv]
  F -->|not sure| I[A person]
```

1. **Prisma** turns the customer's answer into text.
2. **Python** takes out secrets first. Then it looks for "don't call me", a wrong number or a request for a person. Those end the call without asking Evon.
3. **Python** finds the parts with a label or a number, and the place words. **Evon** sorts the names.
4. **Python** throws away what the customer didn't say, and checks the PIN code.
5. **Timbre 3** asks the next question or reads the address back.

## For developers: how the code works

Everything is in one file, [capture_address.py](capture_address.py). The main pieces:

| Part of the file | What it does |
|---|---|
| `timbre-client` block (top) | A small client for the Timbre 3 REST API. The same block is in the other Timbre cookbooks. |
| `Tokens`, `plain()` | One spelling for words that Prisma and people write in several ways |
| `number_runs()`, `find_pin()`, `pin_fits()` | Spoken digits, PIN codes, and the check against the state |
| `fixed_parts()`, `find_positions()`, `settle()` | Flat, floor, wing and lane; behind and opposite; "5 नहीं, 7" |
| `Guard` | Hides secrets before Evon, the screen or a file. It remembers the last two turns, so "ओटीपी", then "हाँ", then "4821" is hidden. |
| `call_talk()`, `driver_talk()` | Take "पहुँचकर फोन कर देना" out of the turn, so the address before it stays clean |
| `leave()`, `lost()`, `NOTHING` | The word count: every word is in a field, in `also_said` or a small word. If a word outside `NOTHING` found no field, a person must look. |
| `call_wish()`, `who_is_it()`, `clear_yes()` | Decisions made from word lists, without a model |
| `AddressCall` | The state of one call. `hear(text, take_notes)` returns the next line. No network, so it is easy to test. |
| `ask_evon()`, `transcribe()` | One Evon or Prisma request, with retries |
| `Results` | Saves after each call, keeps what was paid for, and copes with a locked file |

### Evon points at words, and never writes them

Evon gets the last question and the last turn, and must call one tool with seven optional fields. `place()` and `landmark()` look for each value in the customer's turn, and copy **the customer's** words, not Evon's:

| The customer says | Evon answers | What is saved |
|---|---|---|
| "…कोरमंगला" | `area: कोरामंगला` | कोरमंगला, as the customer said it |
| "हनुमान मंदिर के सामने" | `landmarks: []` | The landmark, found by `missed_landmarks()` |
| "हनुमान मंदिर के पास" | `landmarks: ["हनुमान मंदिर के पीछे"]` | के पास. Evon's version was never said. |
| "सरकारी स्कूल के सामने, ज़िला सीवान" | `building: सरकारी स्कूल` | A landmark, because a place word follows |
| "लक्ष्मी नगर दिल्ली" | `area: दिल्ली` | A city, because it is on the city list |
| "मेरा घर…" | `flat: मकान या फ्लैट नंबर` | Nothing. The customer didn't say it. |

Most of these are real answers from Evon. They are saved in [dry_run.py](dry_run.py) under `SORTED`, so a change to the rules is tested against them.

- **The PIN code never reaches Evon.** It sees `[PIN]` instead.
- **Any word that found no field** makes the call go to a person, even after a yes. Only the words in `NOTHING`, such as thanks and greetings, don't.
- **Evon isn't asked** about a yes or a no, or when a turn has only cities, states, numbers with labels and a PIN code.

### Corrections change one thing

`settle()` turns "गली नंबर 5 नहीं, 7" into "गली नंबर 7" and remembers what was replaced. "पीछे, सामने नहीं" works the same way round. A bare "5 नहीं, 7" changes the one field that has a 5, and if two fields do, the bot asks. After four rounds of corrections a person takes over.

### A yes is a whole answer

`clear_yes()` must match everything the customer said, as in "हाँ जी, बिल्कुल सही है". "हाँ, पर…" and "ठीक है लेकिन…" are not a yes. A yes to "क्या बदलना है?" doesn't count either.

### Commands and options

**`pin`** checks a spoken PIN code: the words in quotes, and `--place` for a city or state.

**`make-sample`** voices the customers: `--customers`, `--out` (default `sample_customers`) and `--force`.

**`call`** makes the practice calls.

| Option | Default | Meaning |
|---|---|---|
| `--deliveries` | `deliveries.json` | Who to call |
| `--customers` | `sample_customers.json` | Who answers, and what they say |
| `--audio` | `sample_customers` | Folder with `DELIVERY_ID/turn_N.wav` |
| `--script` | `call_script.json` | The sentences |
| `--only` | all deliveries | Make just this call |
| `--text` | off | Use the words as text: no Prisma, no Timbre |
| `--no-llm` | off | Replay `--replay` instead of asking Evon |
| `--replay` | `sample_evon_turns.json` | Saved Evon answers |
| `--fresh` | off | Pay again instead of using saved answers |
| `--out` | `out` | Where to save the results, and the do-not-call list |

To use another OpenAI-compatible model, change `LLM_BASE_URL`, `LLM_MODEL` and `LLM_API_KEY` in `.env`. It must support tool calling. Only Evon was tested.

## Privacy

- **The greeting says the call is recorded.** Keep that line if you record.
- **Secrets are hidden before Evon and before saving.** An OTP, a PIN, a card, Aadhaar, PAN or phone number shows as `[hidden]`, and that turn is silent in the saved call. If the customer says "4821" and then "यह मेरा ओटीपी है", the earlier turn is cleaned too.
- **By then, Evon may have seen that earlier number.** Nobody could know it was a secret until the next turn.
- **Prisma hears everything.** The audio must become text before anyone can know it holds an OTP. The customer's own recording in the `--audio` folder keeps it too.
- **The filter works on word patterns and can miss some.** Test it with your own customers' phrases.
- **Look after `out/`.** It holds names, addresses and recordings. Limit who can open it, and delete old calls. Keep `do_not_call.json`.

The courier, the customers and the phone numbers are made up. The voices are Timbre 3 voices, not real people.

## Cost

You pay for three things. These are the numbers from the last real run of the four sample calls:

- **Timbre 3: each sentence the bot says.** 1,698 characters, ₹3.06. A sentence that comes up twice is made and paid for once.
- **Prisma: the customers' answers.** 55 seconds, ₹0.31.
- **Evon: one request for each answer with names in it.** 4 requests and 3,268 tokens (small pieces of text an AI model is billed by), ₹0.06.

That is **₹3.42 for four calls.** The full call with a correction is the longest. In a rough count, the second read-back alone is about ₹0.35, because the whole address is said again. `make-sample` used 566 characters (₹1.02), once, and you don't need it to run the included samples. A phone line costs extra.

| Service | What it does here | Price |
|---|---|---|
| **Timbre 3** (`timbre-v3.0`) | Speaks the bot's lines | ₹18 per 10,000 characters (₹1.80 per 1,000). Tags count as characters, angle brackets included. |
| **Prisma REST** (`prisma-v3.0`) | Hears the customer | ₹20 per hour of audio (about ₹0.33 a minute) |
| **Evon** (`evon-v3.5`) | Sorts names into fields | Per 1 million tokens: ₹14 input, ₹55 output, ₹4 cached input |

Rates are from [app.gnani.ai](https://app.gnani.ai) as of 25 Nov 2026 and can change, so check there before you plan a budget.

> **Last tested:** 25 Dec 2026 with `prisma-v3.0`, `evon-v3.5` and `timbre-v3.0`, Python 3.14 on Windows. Tested on four recorded customers with Timbre 3 voices, and 22 more addresses with Evon, three of them spoken. Some word rules changed after that, and were checked with Evon's saved answers. Prisma also listened to every sentence the bot said in the sample calls, and heard the names, numbers and PIN codes correctly. The other phrases were tested as text, with `dry_run.py selftest`. **Not tested:** real customers, a microphone, a phone line, background noise or accents. The Hindi was not checked by a native speaker.

## Next steps

Other Gnani cookbooks that go with this one:

- **Pharmacy refill reminder calls with Twilio** (cookbook 68), to put a conversation like this on a real phone line
- **Outbound campaign from a CSV** (cookbook 70), for working through a long list of people to call
- **Hands-free data entry for field agents** (cookbook 24), for drivers who fill in a form by voice

<details>
<summary><strong>Full script</strong> (the whole of capture_address.py, for reading on the web)</summary>

```python capture_address.py
"""Address verification call: phones after a failed delivery, takes the address and landmark by voice, checks every word.

Check a spoken PIN code (free, no key):
    python3 capture_address.py pin "पाँच छह डबल ज़ीरो तीन चार" --place कर्नाटक
Make the sample customers' recordings once (Timbre 3 voices made-up customers):
    python3 capture_address.py make-sample
Make the practice calls (Prisma hears, Evon sorts the words, Timbre 3 speaks). No phone rings:
    python3 capture_address.py call
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import io
import json
import os
import re
import shutil
import sys
import time
import unicodedata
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

RATE = 16000  # enough for a phone voice, and what Prisma needs. A call joins into one file, so every clip shares it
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


# ---------------------------------------------------------------------------
# Words: one spelling for what Prisma and people write in several ways
# ---------------------------------------------------------------------------
# English words that turn up in Hindi speech, and common Hindi words typed in English letters
LATIN = {w: hindi for hindi, latin in {
    "कॉल": "call calls calling", "फ़ोन": "phone phones phoning", "नंबर": "number", "नो": "no", "ओके": "ok okay", "यस": "yes yeah yep",
    "बंद": "band bandh", "हाँ": "haan han haa", "जी": "ji jee", "नहीं": "nahi nahin nahee", "मत": "mat", "मुझे": "mujhe",
    "ठीक": "theek thik", "सही": "sahi", "है": "hai", "हूँ": "hoon hun", "बोल": "bol", "रही": "rahi", "रहा": "raha", "बोलिए": "boliye bolie",
    "कर": "kar", "करो": "karo", "करना": "karna", "कीजिए": "kijiye kijie", "बाद": "baad", "में": "mein", "अभी": "abhi", "दोबारा": "dobara dubara",
    "से": "se", "के": "ke", "की": "ki", "का": "ka", "मेरा": "mera", "मेरी": "meri", "घर": "ghar", "गली": "gali galli", "मंज़िल": "manzil",
    "पीछे": "peeche piche pichhe", "सामने": "samne saamne", "पास": "paas", "बगल": "bagal", "पिन": "pin", "कोड": "code", "फ्लैट": "flat",
    "फ्लोर": "floor", "विंग": "wing", "ब्लॉक": "block", "टावर": "tower", "सेक्टर": "sector", "फेज": "phase", "क्रॉस": "cross", "लेन": "lane",
    "मकान": "makan makaan", "हाउस": "house", "प्लॉट": "plot", "रोड": "road", "ओटीपी": "otp", "सीवीवी": "cvv cvc", "यूपीआई": "upi",
    "हटा": "hata", "हटाओ": "hatao", "आगे": "aage", "आधार": "aadhaar aadhar adhaar adhar", "पैन": "pan", "पासवर्ड": "password", "कार्ड": "card", "एटीएम": "atm", "मैसेज": "message sms"}.items()
    for w in latin.split()}
SAME = {"फोर्थ": "फोर्थ", "माले": "माला", "मंजिले": "मंज़िल", "मंजिला": "मंज़िल", "तल": "मंज़िल", "तल्ला": "मंज़िल", "तल्ले": "मंज़िल", "फ्लोअर": "फ्लोर", "टॉवर": "टावर",
        "रोंग": "रॉन्ग", "रौंग": "रॉन्ग", "wrong": "रॉन्ग", "फ्लेट": "फ्लैट", "फेस": "फेज", "फेज़": "फेज", "नम्बर": "नंबर", "नं": "नंबर", "मेसेज": "मैसेज", "एसएमएस": "मैसेज", "काल": "कॉल", "सॉरी": "सॉरी",
        "ओटिपी": "ओटीपी", "आधर": "आधार", "पेन": "पैन", "सीवीसी": "सीवीवी", "मकाँ": "मकान", "रॉग": "रॉन्ग"}


def _plain(word: str) -> str:
    word = unicodedata.normalize("NFD", word.lower().replace("\u2019", "'")).replace("ॉ", "ा").replace("ऑ", "आ").replace("न्ग", "ग")
    # Drop the dot of ज़ and फ़ and the nasal marks, and make long and short i and u equal
    word = re.sub("[\u093c\u0901\u0902\u200b-\u200d]", "", word)
    return word.translate(str.maketrans("०१२३४५६७८९ीूईऊ", "0123456789िुइउ"))


SAME = {_plain(a): _plain(b) for a, b in SAME.items()}


def plain(word: str) -> str:
    """हाँ is हा, फ़ोन and phone are फोन, नहीं and नही are नहि."""
    if word.lower() == "न":  # "न करें" is a no. Only "नं" is short for नंबर
        return "न"
    word = _plain(LATIN.get(word.lower(), word))
    return SAME.get(word, word)


TOKEN_RE = re.compile(r"\d{1,3}(?:,\d{2,3})*,\d{3}(?!\d)|\d+(?:(?:st|nd|rd|th)\b|वीं|वी|वां|वाँ|वें)|\d+(?:[/-](?:\d+|[A-Za-z](?![A-Za-z])))*(?:[A-Za-z](?![A-Za-z]))?"
                      r"|[\u0900-\u0963\u0970-\u097f\u200b-\u200d]+|[A-Za-z]+(?:['\u2019][a-z]+)?|\[\w+\]|\S")


class Tokens:
    """The words of one turn: key (one spelling) for the rules, and where each stands in the text as it was heard."""

    def __init__(self, text: str):
        self.text = text
        found = list(TOKEN_RE.finditer(text.translate(str.maketrans("०१२३४५६७८९", "0123456789"))))
        self.at = [(m.start(), m.end()) for m in found]
        self.key = [plain(m.group()) or m.group() for m in found]

    def __len__(self) -> int:
        return len(self.key)

    def slice(self, start: int, end: int) -> str:
        return self.text[self.at[start][0]:self.at[end - 1][1]]


def is_mark(key: str) -> bool:
    return not re.match(r"[\w\u0900-\u0963\[]", key)


def words_of(text: str) -> list[str]:
    return [k for k in Tokens(text).key if not is_mark(k)]


def said(text: str) -> str:
    return " ".join(words_of(text))


def word_set(words: str) -> set[str]:
    return {plain(w) for w in words.split()}


def any_of(phrases: str) -> str:
    """'फ़ोन बूथ|call centre' -> a regex group in plain spelling."""
    return "(?:" + "|".join(sorted((re.escape(said(p)).replace(r"\ ", " ") for p in phrases.split("|")), key=len, reverse=True)) + ")"


def made_of(text: str, phrases: list[str]) -> bool:
    """True if the whole text can be put together from these phrases, with nothing left over."""
    words, parts = text.split(), [said(p).split() for p in phrases]
    reached = {0}
    for i in range(len(words)):
        if i in reached:
            reached |= {i + len(p) for p in parts if words[i:i + len(p)] == p}
    return bool(words) and len(words) in reached


# ---------------------------------------------------------------------------
# Spoken numbers, by fixed rules. Evon never sees or writes a PIN code
# ---------------------------------------------------------------------------
HINDI_0_99 = (
    "शून्य एक दो तीन चार पाँच छह सात आठ नौ दस ग्यारह बारह तेरह चौदह पंद्रह सोलह सत्रह अठारह उन्नीस "
    "बीस इक्कीस बाईस तेईस चौबीस पच्चीस छब्बीस सत्ताईस अट्ठाईस उनतीस तीस इकतीस बत्तीस तैंतीस चौंतीस "
    "पैंतीस छत्तीस सैंतीस अड़तीस उनतालीस चालीस इकतालीस बयालीस तैंतालीस चवालीस पैंतालीस छियालीस "
    "सैंतालीस अड़तालीस उनचास पचास इक्यावन बावन तिरपन चौवन पचपन छप्पन सत्तावन अट्ठावन उनसठ साठ "
    "इकसठ बासठ तिरसठ चौंसठ पैंसठ छियासठ सड़सठ अड़सठ उनहत्तर सत्तर इकहत्तर बहत्तर तिहत्तर चौहत्तर "
    "पचहत्तर छिहत्तर सतहत्तर अठहत्तर उनासी अस्सी इक्यासी बयासी तिरासी चौरासी पचासी छियासी सत्तासी "
    "अट्ठासी नवासी नब्बे इक्यानवे बानवे तिरानवे चौरानवे पचानवे छियानवे सत्तानवे अट्ठानवे निन्यानवे"
).split()
OTHER_SPELLINGS = {
    "ज़ीरो जीरो zero oh shunya": 0, "ek": 1, "teen": 3, "char chaar": 4, "paanch panch": 5, "छः छे छ chhe chhah": 6, "saat": 7, "aath": 8, "nau": 9,
    "पन्द्रह": 15, "अठाईस अठ्ठाईस": 28, "चौवालीस": 44, "अठावन": 58, "उन्नासी उन्यासी": 79, "अठासी": 88, "पंचानवे पंचानबे पिचानवे पचानबे": 95,
    "इक्यानबे": 91, "बानबे": 92, "तिरानबे": 93, "चौरानबे": 94, "छियानबे": 96, "सत्तानबे": 97, "अट्ठानबे": 98, "निन्यानबे": 99}
ENGLISH = {
    "one वन": 1, "two टू": 2, "three थ्री": 3, "four फोर": 4, "five फाइव": 5, "six सिक्स": 6, "seven सेवन": 7, "eight एट": 8, "nine नाइन": 9,
    "ten टेन": 10, "eleven इलेवन": 11, "twelve ट्वेल्व": 12, "thirteen थर्टीन": 13, "fourteen फोर्टीन": 14, "fifteen फिफ्टीन": 15,
    "sixteen सिक्सटीन": 16, "seventeen सेवेंटीन": 17, "eighteen एटीन": 18, "nineteen नाइनटीन": 19, "twenty ट्वेंटी": 20, "thirty थर्टी": 30,
    "forty फोर्टी": 40, "fifty फिफ्टी": 50, "sixty सिक्स्टी सिक्सटी": 60, "seventy सेवेंटी": 70, "eighty एटी": 80, "ninety नाइंटी नाइनटी": 90}


def spread(table: dict) -> dict:
    return {plain(word): value for words, value in table.items() for word in words.split()}


ENGLISH_VALUE = spread(ENGLISH)
VALUE = spread({w: n for n, w in enumerate(HINDI_0_99)}) | spread(OTHER_SPELLINGS) | ENGLISH_VALUE
TWICE = spread({"डबल double": 2, "ट्रिपल triple तिबल": 3})
HUNDRED = word_set("सौ hundred हंड्रेड")
BIG = spread({"हज़ार thousand थाउज़ेंड": 1000, "लाख lakh": 100000})
ORDINAL = spread({"पहला पहली first फर्स्ट": 1, "दूसरा दूसरी दूसरे second सेकंड सेकेंड": 2, "तीसरा तीसरी तीसरे third थर्ड": 3, "चौथा चौथी चौथे fourth फोर्थ": 4,
                  "fifth फिफ्थ": 5, "छठा छठी छठे छठवीं sixth सिक्स्थ": 6, "seventh सेवंथ सेवेंथ": 7, "eighth एट्थ": 8, "ninth नाइंथ": 9, "tenth टेंथ": 10,
                  "eleventh इलेवंथ": 11, "twelfth ट्वेल्थ": 12, "thirteenth": 13, "fourteenth": 14, "fifteenth": 15})
ORDINAL |= {word + end: n for word, n in VALUE.items() if n and "\u0900" <= word[0] for end in ("वि", "वा", "वे")}  # सातवीं, सातवाँ, सातवें
LETTERS = {plain(name): letter for name, letter in zip(
    "ए बी सी डी ई एफ जी एच आई जे के एल एम एन ओ पी क्यू आर एस टी यू वी एक्स वाई जेड ज़ेड डब्ल्यू डबल्यू".split(), "abcdefghijklmnopqrstuvxyzzww")}
LETTERS |= {letter: letter for letter in "abcdefghijklmnopqrstuvwxyz"}
NOT = word_set("नहीं नही नहिं ना न not nahi")
SORRY = NOT | word_set("सॉरी sorry माफ़ गलती")
JOINS = word_set("और फिर and then")


NTH = r"\d(?:st|nd|rd|th|वि|वा|वे)$"  # 5th, 5वीं


def is_number(key: str) -> bool:
    return key[0].isdigit() or key in VALUE


def run_digits(keys: list[str]) -> str:
    """The digits of one spoken number: 'पाँच छह डबल ज़ीरो तीन चार', 'छप्पन डबल ज़ीरो चौंतीस', '560 034' and 'चार लाख एक' alike.
    An empty string if the words don't make one number."""
    keys = [k for k in keys if not is_mark(k) and k not in JOINS]
    if set(keys) & set(BIG):  # said as an amount: पाँच लाख साठ हज़ार चौंतीस
        total, current = 0, 0
        for k in keys:
            if k in BIG:
                total, current = total + (current or 1) * BIG[k], 0
            elif k in HUNDRED:
                current = (current or 1) * 100
            elif is_number(k) and current % 100 == 0:
                current += int(re.sub(r"\D", "", k)) if k[0].isdigit() else VALUE[k]
            else:
                return ""
        return str(total + current)
    digits, i = "", 0
    while i < len(keys):
        k, after = keys[i], keys[i + 1] if i + 1 < len(keys) else ""
        if k in TWICE:
            one = after if after.isdigit() else str(VALUE.get(after, ""))
            if len(one) != 1:
                return ""
            digits, i = digits + one * TWICE[k], i + 2
            continue
        if k in HUNDRED:
            return ""
        value = re.sub(r"\D", "", k) if k[0].isdigit() else str(VALUE[k])
        if after in HUNDRED and len(value) == 1:  # पाँच सौ साठ is 560
            then = VALUE.get(keys[i + 2], 0) if i + 2 < len(keys) else 0
            digits, i = digits + str(int(value) * 100 + then), i + (3 if then else 2)
            continue
        if k in ENGLISH_VALUE and VALUE[k] in range(20, 100, 10) and ENGLISH_VALUE.get(after, 0) in range(1, 10):  # thirty four
            value, i = str(VALUE[k] + VALUE[after]), i + 1
        digits, i = digits + value, i + 1
    return digits


class Run:
    """Number words that stand together: where they are, and their digits."""

    def __init__(self, t: Tokens, start: int, end: int):
        self.start, self.end, self.digits = start, end, run_digits(t.key[start:end])
        # A run that makes no number still has a size, so that it can be hidden
        self.size = max(len(self.digits), sum(len(re.sub(r"\D", "", k)) or (2 if VALUE.get(k, 0) > 9 else 1) for k in t.key[start:end] if is_number(k)))


def number_runs(t: Tokens, taken: set[int] = frozenset()) -> list[Run]:
    """Every run of number words. taken: words that already belong to a flat, a floor and so on."""
    runs, i, size = [], 0, len(t)
    part = lambda k: is_number(k) or k in TWICE or k in HUNDRED or k in BIG
    while i < size:
        if i in taken or not (is_number(t.key[i]) or t.key[i] in TWICE) or re.search(NTH, t.key[i]):
            i += 1
            continue
        end = i + 1
        while end < size and end not in taken:
            step = end
            while step < size and (is_mark(t.key[step]) and t.key[step] not in "?/" or t.key[step] in JOINS):
                step += 1
            if step >= size or step in taken or not part(t.key[step]) or re.search(NTH, t.key[step]):
                break
            end = step + 1
        # "302, 560034": a PIN code written as one number stands alone next to a short number
        alone = [j for j in range(i, end) if re.fullmatch(r"\d{6}|\d(?:,\d\d)?,\d{3}|\d{1,3},\d{3}|\d,\d\d,\d{3}", t.key[j]) and len(re.sub(r"\D", "", t.key[j])) == 6]
        rest = sum(len(re.sub(r"\D", "", t.key[j])) or 1 for j in range(i, end) if is_number(t.key[j]) and j not in alone)
        if alone and rest <= 4 or len(alone) == 2 and not rest:
            cuts = sorted({i, end, *alone, *(j + 1 for j in alone)})
            runs += [Run(t, a, b) for a, b in zip(cuts, cuts[1:]) if any(is_number(k) for k in t.key[a:b])]
        else:
            runs.append(Run(t, i, end))
        i = end
    return runs


SLASH = word_set("बटा बाई by ओब्लिक स्लैश slash डैश dash हाइफन hyphen")


def is_house_number(key: str) -> bool:
    """8-2-293/82/A, 34/1182 and 45/2 are house numbers. 4111-1111-1111-1111, 2345-6789-0123 and 24/7 are not."""
    groups = [len(g) for g in re.split(r"[/-]", key) if g.isdigit()]
    if not key[0].isdigit() or "/" not in key and key.count("-") < 2 or key == "24/7" or max(groups) > 5:
        return False
    if sum(groups) >= 10 and (min(groups) >= 3 or sum(groups) == 10 and groups[0] > 1 and key[0] in "6789" and not re.search("[a-z]", key)):
        return False  # 98765/43210 is a phone number
    return not (len(groups) > 2 and min(groups) >= 4) and ("/" in key or sum(groups) < 9)


def house_numbers(t: "Tokens") -> list[tuple[int, int]]:
    """House numbers that need no label: '8-2-293/82/A', and said aloud, 'पाँच सौ बारह बटा तीन'."""
    found, i = [], 0
    count = lambda k: is_number(k) and not re.search(NTH, k) or k in HUNDRED or k in TWICE
    while i < len(t):
        end, joins = i, 0
        while end < len(t) and count(t.key[end]):
            end += 1
            if end + 1 < len(t) and t.key[end] in SLASH and (count(t.key[end + 1]) or t.key[end + 1] in LETTERS):
                end, joins = end + 1, joins + 1
                if t.key[end] in LETTERS:
                    end += 1
                    break
        if end > i and (joins or end == i + 1 and is_house_number(t.key[i])):
            found.append((i, end))
        i = max(end, i + 1)
    return found


def lettered(t: "Tokens") -> list[tuple[int, int]]:
    """Flats with a letter in front and no label: 'A-45', 'B-1/1204', 'C 4/21', 'बी 27'. The letter is never left behind.
    'जी 12' is not here, because जी may just be polite: see whole_flat."""
    key, found, houses = t.key, [], dict(house_numbers(t))
    for i, k in enumerate(key):
        if k not in LETTERS or k == plain("जी"):
            continue
        at = i + 2 if i + 2 < len(t) and key[i + 1] in {"-", "/"} else i + 1
        if at >= len(t) or not is_number(key[at]) or re.search(NTH, key[at]):
            continue
        latin, dash = k.isascii(), at == i + 2
        before = key[i - 1] if i else ","
        starts = is_mark(before) or before in word_set("है हैं है। नंबर पता address is फ्लैट मकान") and not (before in NUMBER_WORD and i > 1 and key[i - 2] not in FLAT and not is_mark(key[i - 2]))
        if not starts and not (dash and before in FILLER) and not (latin and before in FILLER and k not in {"a", "i"}):
            continue
        if before in {"-", "/"} or i > 1 and before == "." and key[i - 2] in LETTERS:
            continue
        end = houses.get(at, at + 1)
        while end == at + 1 and end < len(t) and end - at < 5 and is_number(key[at]) and key[at] in VALUE and (is_number(key[end]) or key[end] in HUNDRED):
            at, end = at, end + 1
            while end < len(t) and (key[end] in VALUE or key[end] in HUNDRED) and end - at < 5:
                end += 1
        if len(run_digits(key[at:end])) > 5 and at not in houses:
            continue
        if end < len(t) and key[end] in FLOOR | WING | SECTOR | STREET | CROSS | NUMBER_WORD | BIG.keys():
            continue
        clause = next((j for j in range(end, len(t)) if key[j] in {",", "।", ";"}), len(t))
        if any(end <= s < clause for _, s, _ in find_positions(t)) and set(key[end:clause]) & word_set("के से"):
            continue  # "गेट B-2 के पास"
        found.append((i, end))
    return found


def number_words(n: int) -> str:
    """302 -> 'तीन सौ दो'."""
    hundreds, rest = divmod(n, 100)
    return " ".join(([f"{HINDI_0_99[hundreds]} सौ"] if hundreds else []) + ([HINDI_0_99[rest]] if rest or not hundreds else []))


def digit_words(digits: str) -> str:
    return ", ".join(HINDI_0_99[int(d)] for d in digits)


ORDINAL_WORDS = ("", "फर्स्ट", "सेकंड", "थर्ड", "फोर्थ", "फिफ्थ", "सिक्स्थ", "सेवंथ", "एट्थ", "नाइंथ", "टेंथ", "इलेवंथ", "ट्वेल्थ")


def speakable(text: str) -> str:
    """Digits as Hindi words, so the voice reads 302 as तीन सौ दो and 5th as फिफ्थ. The saved field keeps what was heard."""
    def one(m) -> str:
        if m[2]:
            n = int(m[1])
            return ORDINAL_WORDS[n] if n < len(ORDINAL_WORDS) else number_words(n) if n < 1000 else digit_words(m[1])
        return number_words(int(m[1])) if len(m[1]) <= 3 and not m[1].startswith("0") else digit_words(m[1])
    text = re.sub(r"(?<=\d)/(?=\d)", " बटा ", text.translate(str.maketrans("०१२३४५६७८९", "0123456789")))
    text = re.sub(r"(?<=\d)[/-]?(?=[A-Za-z]\b)(?!(?:st|nd|rd|th)\b)|(?<=[A-Za-z])-(?=\d)|(?<=\d)-(?=\d)", " ", text)
    text = re.sub(r"(\d+)(?=व[ीाे])", lambda m: number_words(int(m[1])) if len(m[1]) < 4 else digit_words(m[1]), text)  # 5वीं
    return re.sub(r"(\d+)(st|nd|rd|th)?\b", one, text)


# ---------------------------------------------------------------------------
# PIN codes: six digits, first digit 1 to 9, and the right part of India
# ---------------------------------------------------------------------------
# The first two digits of the PIN codes in each state. See "How the PIN code is checked" in the README
STATES = {
    "Delhi": ("दिल्ली|नई दिल्ली|न्यू दिल्ली|delhi|new delhi|dilli", "11"), "Haryana": ("हरियाणा|haryana", "12 13"),
    "Punjab": ("पंजाब|punjab", "14 15 16"), "Chandigarh": ("चंडीगढ़|chandigarh", "16"), "Himachal Pradesh": ("हिमाचल प्रदेश|हिमाचल|himachal pradesh|himachal", "17"),
    "Jammu and Kashmir": ("जम्मू कश्मीर|जम्मू और कश्मीर|जम्मू एंड कश्मीर|jammu and kashmir|jammu kashmir", "18 19"), "Ladakh": ("लद्दाख|ladakh", "19"),
    "Uttar Pradesh": ("उत्तर प्रदेश|यूपी|यू पी|uttar pradesh|up", "20 21 22 23 24 25 26 27 28"), "Uttarakhand": ("उत्तराखंड|उत्तराखण्ड|uttarakhand", "24 26"),
    "Rajasthan": ("राजस्थान|rajasthan", "30 31 32 33 34"), "Gujarat": ("गुजरात|gujarat", "36 37 38 39"),
    "Dadra and Nagar Haveli and Daman and Diu": ("दादरा और नगर हवेली|दमन और दीव|दमन|दीव|सिलवासा|daman|diu|silvassa", "36 39"),
    "Maharashtra": ("महाराष्ट्र|maharashtra", "40 41 42 43 44"), "Goa": ("गोवा|goa", "40"), "Madhya Pradesh": ("मध्य प्रदेश|एमपी|एम पी|madhya pradesh|mp", "45 46 47 48"),
    "Chhattisgarh": ("छत्तीसगढ़|chhattisgarh", "49"), "Telangana": ("तेलंगाना|तेलंगना|telangana", "50"), "Andhra Pradesh": ("आंध्र प्रदेश|आंध्रा|आंध्र|andhra pradesh|andhra", "51 52 53"),
    "Karnataka": ("कर्नाटक|कर्नाटका|karnataka", "56 57 58 59"), "Tamil Nadu": ("तमिलनाडु|तमिल नाडु|तमिलनाडू|tamil nadu|tamilnadu", "60 61 62 63 64"),
    "Puducherry": ("पुडुचेरी|पांडिचेरी|puducherry|pondicherry", "53 60 67"), "Kerala": ("केरल|केरला|kerala", "67 68 69"), "Lakshadweep": ("लक्षद्वीप|lakshadweep", "68"),
    "West Bengal": ("पश्चिम बंगाल|वेस्ट बंगाल|बंगाल|west bengal|bengal", "70 71 72 73 74"), "Sikkim": ("सिक्किम|sikkim", "73"),
    "Andaman and Nicobar": ("अंडमान और निकोबार|अंडमान निकोबार|अंडमान|andaman and nicobar|andaman", "74"), "Odisha": ("ओडिशा|उड़ीसा|odisha|orissa", "75 76 77"),
    "Assam": ("असम|आसाम|assam", "78"), "Arunachal Pradesh": ("अरुणाचल प्रदेश|अरुणाचल|arunachal pradesh", "79"), "Meghalaya": ("मेघालय|meghalaya", "79"),
    "Manipur": ("मणिपुर|manipur", "79"), "Mizoram": ("मिज़ोरम|mizoram", "79"), "Nagaland": ("नागालैंड|nagaland", "79"), "Tripura": ("त्रिपुरा|tripura", "79"),
    "Bihar": ("बिहार|bihar", "80 81 82 84 85"), "Jharkhand": ("झारखंड|झारखण्ड|jharkhand", "81 82 83")}
CITIES = {
    "Delhi": "दिल्ली|नई दिल्ली|न्यू दिल्ली|delhi|new delhi", "Haryana": "गुरुग्राम|गुड़गाँव|गुडगांव|फरीदाबाद|पानीपत|सोनीपत|gurgaon|gurugram|faridabad",
    "Punjab": "लुधियाना|अमृतसर|जालंधर|मोहाली|पटियाला|ludhiana|amritsar|jalandhar|mohali", "Chandigarh": "चंडीगढ़|chandigarh", "Himachal Pradesh": "शिमला|shimla",
    "Jammu and Kashmir": "श्रीनगर|जम्मू|srinagar|jammu", "Uttar Pradesh": "नोएडा|ग्रेटर नोएडा|ग़ाज़ियाबाद|लखनऊ|कानपुर|आगरा|वाराणसी|बनारस|मेरठ|प्रयागराज|इलाहाबाद|noida|greater noida|ghaziabad|lucknow|kanpur|agra|varanasi|meerut",
    "Uttarakhand": "देहरादून|हरिद्वार|dehradun|haridwar", "Rajasthan": "जयपुर|जोधपुर|कोटा|उदयपुर|अजमेर|बीकानेर|jaipur|jodhpur|kota|udaipur",
    "Gujarat": "अहमदाबाद|सूरत|वडोदरा|बड़ौदा|राजकोट|गांधीनगर|ahmedabad|surat|vadodara|rajkot", "Goa": "पणजी|मडगांव|panaji|margao",
    "Maharashtra": "मुंबई|मुम्बई|पुणे|पूना|नागपुर|नासिक|ठाणे|नवी मुंबई|औरंगाबाद|सोलापुर|कोल्हापुर|mumbai|navi mumbai|pune|nagpur|nashik|thane",
    "Madhya Pradesh": "इंदौर|इन्दौर|भोपाल|जबलपुर|ग्वालियर|उज्जैन|indore|bhopal|jabalpur|gwalior", "Chhattisgarh": "रायपुर|भिलाई|बिलासपुर|raipur|bilaspur",
    "Telangana": "हैदराबाद|सिकंदराबाद|वारंगल|hyderabad|secunderabad|warangal", "Andhra Pradesh": "विजयवाड़ा|विशाखापट्टनम|वाइज़ैग|गुंटूर|तिरुपति|vijayawada|visakhapatnam|vizag",
    "Karnataka": "बेंगलुरु|बेंगलुरू|बैंगलोर|बंगलौर|बंगलोर|मैसूर|मैसूरु|मंगलुरु|मंगलौर|हुबली|bengaluru|bangalore|mysore|mysuru|mangalore|hubli",
    "Tamil Nadu": "चेन्नई|कोयंबटूर|मदुरै|सेलम|chennai|coimbatore|madurai|salem", "Kerala": "कोच्चि|कोचीन|तिरुवनंतपुरम|कोझिकोड|kochi|cochin|thiruvananthapuram|trivandrum|kozhikode",
    "West Bengal": "कोलकाता|कलकत्ता|हावड़ा|सिलीगुड़ी|kolkata|howrah|siliguri", "Odisha": "भुवनेश्वर|कटक|bhubaneswar|cuttack", "Assam": "गुवाहाटी|guwahati",
    "Bihar": "पटना|गया|मुज़फ़्फ़रपुर|भागलपुर|औरंगाबाद|patna|gaya", "Jharkhand": "रांची|जमशेदपुर|धनबाद|ranchi|jamshedpur|dhanbad", "Himachal Pradesh ": "बिलासपुर"}
STATE_OF = {said(name): state for state, (names, _) in STATES.items() for name in names.split("|")}
CITY_STATES: dict[str, set[str]] = {}
for _state, _names in CITIES.items():
    for _name in _names.split("|"):
        CITY_STATES.setdefault(said(_name), set()).add(_state.strip())  # औरंगाबाद is in two states


def find_pin(t: Tokens, taken: set[int] = frozenset()) -> tuple[str, set[int], bool]:
    """The one PIN code in a turn, the words it takes up, and whether something looked like a PIN code but isn't a clear one."""
    good, used, bad = set(), set(), False
    for run in number_runs(t, taken):
        if run.size == 6 and run.end < len(t) and t.key[run.end] in word_set("या or"):  # "...नौ पाँच या छह"
            bad = True
        if run.size == 6:
            used |= set(range(run.start, run.end))
            if len(run.digits) == 6 and run.digits[0] != "0":
                good.add(run.digits)
            else:
                bad = True
    return (good.pop() if len(good) == 1 and not bad else ""), used, bad or len(good) > 1


def pin_fits(pin: str, city: str, state: str) -> tuple[bool | None, str]:
    """Does the PIN code belong where the customer said? None if the program knows neither place."""
    named = {STATE_OF[said(state)]} if said(state) in STATE_OF else set()
    by_city = CITY_STATES.get(said(city), set()) or ({STATE_OF[said(city)]} if said(city) in STATE_OF else set())
    if named and by_city and not named & by_city:
        return False, f"{city} is not in {state}"
    places = named or by_city
    if not places:
        return None, f"PIN code {pin} was not compared with a state"
    if any(pin[:2] in STATES[place][1].split() for place in places):
        return True, f"PIN code fits {' or '.join(sorted(places))}"
    return False, f"PIN code {pin} does not fit {' or '.join(sorted(places))}"


# ---------------------------------------------------------------------------
# The numbered parts of an address and the place words, by fixed rules
# ---------------------------------------------------------------------------
FLOOR, WING = word_set("मंज़िल माला फ्लोर"), word_set("विंग ब्लॉक टावर")
SECTOR, STREET = word_set("सेक्टर फेज पॉकेट pocket"), word_set("गली रोड लेन street स्ट्रीट सड़क")
CROSS = word_set("क्रॉस मेन main")
FLAT = word_set("फ्लैट मकान घर हाउस प्लॉट दुकान कोठी क्वार्टर रूम कमरा डोर शॉप room door shop quarter villa विला खसरा सर्वे survey khasra")
FLOOR_NAMES = word_set("ग्राउंड ground टॉप top")
NUMBER_WORD = word_set("नंबर नो no संख्या")


def fixed_parts(t: Tokens, letters: bool = True) -> list[tuple[str, str, int, int]]:
    """(field, kind, start, end) for parts that a label and a number or letter make certain: 'तीसरी मंज़िल' is a floor,
    'फ्लैट 302' is a flat, 'गली नंबर 5' and '5th cross' are streets. Evon can't change these."""
    key, size, parts, houses = t.key, len(t), [], house_numbers(t)
    taken: set[int] = set()

    def after(i: int) -> int:
        """Where the number or letter after a label at i ends, or 0. 'गली नंबर 5', 'मकान नंबर बी 12', 'फ्लैट तीन सौ दो'."""
        j = i + 2 if key[i] in FLAT and i + 2 < size and key[i + 1] == plain("का") and key[i + 2] in NUMBER_WORD else i + 1  # घर का नंबर 45
        while j < size and (key[j] in NUMBER_WORD or key[j] in ".-:#"):
            j += 1
        if j >= size:
            return 0
        letter = key[j] in LETTERS and (j == i + 2 or key[j] not in word_set("के जी ओ ई") or
                                        key[i] == plain("फ्लैट") and j + 1 < size and is_number(key[j + 1]))  # फ्लैट जी 12
        if letter:
            j += 1
            if j < size and key[j] == "-":
                j += 1
        start = j
        while j < size and (is_number(key[j]) or key[j] in TWICE or key[j] in HUNDRED) and not re.search(NTH, key[j]):
            if len(re.sub(r"\D", "", key[j])) >= 6 and j > start or j + 1 < size and is_number(key[j]) and j > start and key[j + 1] in CROSS | FLOOR:
                break
            j += 1
        if j > start and j < size and key[j] in LETTERS and key[j] not in word_set("के जी ओ") and (j + 1 == size or is_mark(key[j + 1])):
            j += 1  # 302 बी
        if j < size and key[j] in SLASH and (house := next((b for a, b in houses if a <= j < b), 0)):
            j = house
        return j if j > start or letter else 0

    def add(field: str, kind: str, start: int, end: int) -> None:
        if not taken & set(range(start, end)):
            taken.update(range(start, end))
            parts.append((field, kind, start, end))

    for i, k in enumerate(key):
        before = key[i - 1] if i else ""
        far = i - 2 if before == "-" and i > 1 else i - 1  # B-wing
        counted = before in ORDINAL or bool(re.search(NTH, before))
        if k in FLOOR:
            if counted or before in FLOOR_NAMES or before in VALUE or before.isdigit():
                add("floor", "floor", i - 1, i + 1)
            elif end := after(i):
                add("floor", "floor", i, end)
        elif k in word_set("बेसमेंट basement"):
            add("floor", "floor", i, i + 1)
        elif k in WING:
            if far >= 0 and key[far] in LETTERS and key[far] not in word_set("के जी") or counted:
                add("wing", k, far if not counted else i - 1, i + 1)
            elif end := after(i):
                add("wing", k, i, end)
            elif before in VALUE or before.isdigit() or before in LETTERS:
                add("wing", k, i - 1, i + 1)
        elif k in SECTOR:
            if counted:
                add("sector", k, i - 1, i + 1)
            elif end := after(i):
                add("sector", k, i, end)
        elif k in CROSS and not (i + 1 < size and key[i + 1] in STREET | word_set("market मार्केट gate गेट")):
            kind = "cross" if k in word_set("क्रॉस") else "main"
            if counted or before in VALUE or before.isdigit():
                add("street", kind, i - 1, i + 1)
            elif end := after(i):
                add("street", kind, i, end)
        elif k in STREET:
            if end := after(i):
                add("street", k, i, end)
            elif counted and before not in word_set("पहले"):
                add("street", k, i - 1, i + 1)
        elif k in FLAT:
            if end := after(i):
                add("flat", "flat", i, end)
    for a, b in lettered(t) if letters else ():
        add("flat", "flat", a, b)
    for a, b in houses:
        if not (a and key[a - 1] in NUMBER_WORD):
            add("flat", "flat", a, b)
        elif not (a > 1 and key[a - 2] not in FLAT and not is_mark(key[a - 2])):  # "नंबर 34/1182", but not "पिलर नंबर 45/2"
            add("flat", "flat", a, b)
    return sorted(parts, key=lambda p: p[2])


# Behind, opposite, next to and before are different places, so each has its own name. The customer's own word is kept too
POSITIONS = {
    "in_front": "in front of|इन फ्रंट ऑफ", "next_to": "next to|नेक्स्ट टू|बगल|बाजू|बाज़ू|सटा|सटे|सटी|beside|adjacent|next door|साथ वाला|साथ वाली|साथ वाले|से लगा|से लगी|से लगे",
    "before": "से पहले|के पहले|से थोड़ा पहले|से थोड़े पहले|before|बिफोर", "after": "के बाद|से आगे|के आगे|से थोड़ा आगे|से थोड़ी आगे|से ज़रा आगे|after|past|आफ्टर", "behind": "पीछे|पिछवाड़े|behind|backside|back side|बिहाइंड|बैकसाइड",
    "opposite": "सामने|opposite|opp|अपोज़िट|ऑपोज़िट|अपोजिट", "near": "पास|नज़दीक|नजदीक|करीब|near|nearby|close to|नियर|आसपास|आस पास", "between": "बीच|between|बिटवीन",
    "above": "ऊपर|above", "below": "नीचे|below|under", "inside": "अंदर|भीतर|inside", "left": "बाएँ|बाईं|बाई ओर|बायीं|लेफ्ट|on the left|left side",
    "right": "दाएँ|दाईं|दायीं|दाहिने|राइट साइड|राइट में|राइट हैंड|on the right|right side", "corner": "कोने|कोना|नुक्कड़|corner|कॉर्नर|कार्नर"}
POSITION_LIST = sorted(((said(p).split(), name) for name, words in POSITIONS.items() for p in words.split("|")), key=lambda p: -len(p[0]))


def find_positions(t: Tokens, low: int = 0, high: int | None = None) -> list[tuple[str, int, int]]:
    """Every place word in t[low:high]: its name, where it starts and ends."""
    found, i, high = [], low, len(t) if high is None else high
    while i < high:
        for words, name in POSITION_LIST:
            end = i + len(words)
            if end <= high and t.key[i:end] == words:
                before, after = t.key[i - 1] if i else "", t.key[end] if end < len(t) else ""
                if name == "near" and (before in word_set("मेरे हमारे उनके आपके") or words == [plain("करीब")] and (is_number(after) if after else False)):
                    continue  # "मेरे पास" is "I have", "करीब दो" is "about two"
                start = i + 1 if words[0] in word_set("के से") else i
                found.append((name, start, end))
                i = end - 1
                break
        i += 1
    return found


# ---------------------------------------------------------------------------
# "302 नहीं, 304": people correct themselves. Only the last thing they said counts
# ---------------------------------------------------------------------------
def settle(text: str) -> tuple[str, list[tuple[str, str, str]]]:
    """The turn with each ruled-out number, letter or place word replaced by the one that came instead, and what was replaced:
    'गली नंबर 5 नहीं, 7' -> 'गली नंबर 7', [('number', '5', '7')]. Nothing is added: every word left was said."""
    swaps = []
    for _ in range(6):
        t = Tokens(text)
        units = [("number", r.start, r.end) for r in number_runs(t)]
        units += [("number", i, i + 1) for i, k in enumerate(t.key) if k in ORDINAL or re.search(NTH, k)]
        units += [("place", a, b) for _, a, b in find_positions(t)]
        letters = [i for i, k in enumerate(t.key) if k in LETTERS and k not in word_set("के जी ओ ई ए आई") or k in word_set("ए ई") and i + 1 < len(t) and t.key[i + 1] in WING | NOT]
        units += [("letter", i, i + 1) for i in letters if not any(a <= i < b for _, a, b in units)]
        units.sort(key=lambda u: u[1])
        for (kind, a, b), (kind2, c, d) in zip(units, units[1:]):
            between = [k for k in t.key[b:c] if not is_mark(k)]
            small = word_set("है हैं था वाला वाली में की ओर तरफ जी मैंने बोला गलत नंबर मेरी मेरा मैं सॉरी sorry the no जगह भाई जी") | NUMBER_WORD | WING | FLOOR
            no = [w for w in between if w in SORRY] or between == [plain("no")] or set(between) & word_set("गलत जगह") and kind != "place"
            repeated = set(t.key[max(0, a - 4):a])  # "मंदिर के सामने नहीं, मंदिर के पीछे"
            if kind == kind2 and no and set(between) <= SORRY | small | repeated and "?" not in t.key[b:c]:
                swaps.append((kind, t.slice(a, b), t.slice(c, d)))
                # keep a label that came between: "5 नहीं 7 नंबर"
                text = text[:t.at[a][0]] + text[t.at[c][0]:]
                break
        else:
            if len(units) > 1:  # the other way round: "पीछे, सामने नहीं" and "behind it, not opposite"
                (kind, _, b), (kind2, c, d) = units[-2:]
                between = [k for k in t.key[b:c] if not is_mark(k)]
                rest = [k for k in t.key[d:] if not is_mark(k)]
                first_no = bool(between) and between[-1] in NOT
                last_no = bool(rest) and rest[-1] in NOT and set(rest) <= NOT | word_set("है हैं")
                if kind == kind2 and kind != "letter" and (first_no and not rest and set(between) <= NOT | word_set("the है") or last_no and set(between) <= word_set("है हैं में की ओर तरफ")):
                    swaps.append((kind, t.slice(c, d), t.slice(units[-2][1], b)))
                    text = text[:t.at[b - 1][1]] if not first_no else text[:t.at[next(i for i in range(b, c) if t.key[i] in NOT)][0]]
            return text, swaps
    return text, swaps


def ruled_out(t: Tokens, end: int) -> bool:
    """Is the thing that ends here followed by a 'no'? 'गली नंबर 5 नहीं'."""
    while end < len(t) and t.key[end] in word_set("है हैं वाला वाली तो में पर"):
        end += 1
    return end < len(t) and t.key[end] in word_set("नहीं नही")


# Grammar and polite words. Only these are trimmed from the ends of a field, and left out of also_said without a word.
# No word that can be part of a name is in here: not सिटी, स्टेट, मेन, गेट, बस, एक or आप
FILLER = word_set(
    "है हैं हूँ हो था थी थे में पर पे का की के को से जी हाँ मेरा मेरी मेरे हमारा हमारी हमारे पता एड्रेस यह ये वो वह और तो ही भी नाम "
    "लिखिए लिखो लिखिएगा लिख लीजिए लो नोट कीजिए कर करिए करो बता बताती बताता रही रहा रहे सुनिए देखिए मतलब अच्छा वाला वाली वाले पड़ता पड़ती मैं यहाँ वहाँ रहती रहता रहते "
    "जो फिर लैंडमार्क उधर इधर बोल अरे भाई भैया मैडम सर ओके no my the is a an at in on of it its and address name landmark i live please sir madam ok yes ji hai mera")
# These name a field: "इलाका कोरमंगला", "बिल्डिंग का नाम सनराइज़". They are left out only next to what they name
LABELS = {"flat": "फ्लैट मकान घर हाउस नंबर house number", "building": "बिल्डिंग इमारत सोसाइटी सोसायटी अपार्टमेंट building society", "street": "गली रोड सड़क street road", "area": "एरिया इलाका इलाके मोहल्ला area",
          "city": "शहर सिटी city", "state": "राज्य स्टेट state", "pin_code": "पिन कोड पिनकोड नंबर pin code pincode number", "landmark": "पहचान घर मकान", "sector": "", "floor": "", "wing": "बिल्डिंग building"}
LABELS = {field: word_set(words) for field, words in LABELS.items()}
SMALL = FILLER | set().union(*LABELS.values())  # nothing here needs Evon


# ---------------------------------------------------------------------------
# Secrets: OTP, PIN, card, Aadhaar, PAN and phone numbers are hidden before Evon, the screen or a file sees them
# ---------------------------------------------------------------------------
SECRET_RE = re.compile("|".join((
    any_of("ओटीपी|वन टाइम पासवर्ड|one time password|सीवीवी|यूपीआई|एमपिन|mpin|m pin|पासवर्ड|passcode|पैन कार्ड|पैन नंबर|पासपोर्ट|passport|कार्ड नंबर|कार्ड का नंबर|कार्ड के|"
           "डेबिट कार्ड|क्रेडिट कार्ड|debit card|credit card|अकाउंट नंबर|account number|खाता नंबर|खाता संख्या|खाते का नंबर|bank account|बैंक अकाउंट|एटीएम पिन|एटीएम का पिन|एटीएम का नंबर|एटीएम नंबर|डिलीवरी पिन|कार्ड पिन|"
           "कार्ड का पिन|वेरिफिकेशन कोड|verification code|सिक्योरिटी कोड|security code|वेरिफिकेशन नंबर|verification number|मोबाइल नंबर|mobile number|फ़ोन नंबर|व्हाट्सएप नंबर|आईएफएससी|ifsc|एक्सपायरी|expiry|"
           "वोटर आईडी|voter id|लाइसेंस नंबर"),
    plain("पैन") + r"(?= (?:है|मेरा|is|[a-z]*\d|\S+ \S+ \S+ \S+))", plain("आधार") + rf"(?! {any_of('पर|पे|केंद्र|सेंटर|सेवा|centre|center')})")))
SECRET_RE = re.compile(rf"(?<!\S)(?:{SECRET_RE.pattern})(?!\S)")
PIN_WORD = plain("पिन")
# A code that is no PIN code: "डिलीवरी कोड 4821". "पिन कोड" and "पोस्टल कोड" are taken out first
CODE_RE = re.compile(rf"(?<!\S){any_of('कोड|codes|वन टाइम|वनटाइम|one time|onetime|सीक्रेट|secret')}(?!\S)")
PIN_CODE_RE = re.compile(rf"(?<!\S){any_of('पिन कोड|पिनकोड|pincode|पोस्टल कोड|postal code|ज़िप कोड|zip code|एरिया कोड|area code|कोड नहीं|ड्रेस कोड|बार कोड')}(?!\S)")
# A number that came by message or phone: "मेरे फोन पर 739100 आया है"
CAME_RE = re.compile(rf"(?<!\S)(?:{any_of('मैसेज|मैसेजेस|message|messages|व्हाट्सएप|whatsapp|स्क्रीन|screen|नोटिफिकेशन|notification|ईमेल|email|mail|मेल|मोबाइल|mobile')}|"
                     rf"{plain('फ़ोन')} (?:पर|पे|मे|वाला|on)|(?:on|to|in) (?:my |the )?{plain('फ़ोन')}|{any_of('आया|आई|आयी|आए|आये|aaya|aya|मिला|मिली|भेजा|भेजी|came|come|received|got|sent')}(?! (?:हु|हू|करो|करे)))(?!\S)")
SHOP_RE = re.compile(rf"(?<!\S)(?:{plain('मोबाइल')}|mobile|{plain('फ़ोन')}|{plain('मैसेज')}|व्हाट्सएप|whatsapp|screen|स्क्रिन) (?:(?:कि|के|का|वालि|वाले|and|एड|रिपेयर|repair|रिपेयरिग) )*{any_of('दुकान|शॉप|shop|स्टोर|store|मार्केट|market|सेंटर|center|centre|गैलरी|gallery|टावर|tower|वर्ल्ड|world|पॉइंट|point|बूथ|booth|हाउस|प्लाज़ा|plaza|ज़ोन|zone|बाज़ार|सिटी|city')}")
# "डिलीवरी वाला नंबर 4821", "वो चार अंक वाला 4821" and "डिलीवरी बॉय को 6617 बोलना है" are codes too
TOLD_RE = re.compile(rf"(?<!\S)(?:{any_of('डिलीवरी|delivery|कन्फर्मेशन|confirmation|वेरिफिकेशन|verification|ट्रांज़ैक्शन|transaction')} (?:\S+ )?(?:{any_of('नंबर|number')})|{any_of('चार|छह|छः|पाँच|four|six|4|6|5')} {any_of('अंक|अंकों|डिजिट|digit|digits|नंबरों')}"
                     rf"(?: {any_of('वाला|वाली|वाले|का|की|number|नंबर|code')})*)(?: (?:है|वो|ये|यह|is|था|मेरा))*$")
TOLD_TO_RE = re.compile(rf"(?<!\S){any_of('डिलीवरी|delivery|राइडर|rider|ड्राइवर|driver|लड़के|कूरियर|courier|बॉय|boy|एजेंट|उसको|उनको|उसे')}(?: \S+){{0,2}}?(?: को)?(?: (?:ये|यह|वो|नबर|मै|मुझे|भि|बस|हि))*$")
PAN_RE = re.compile(r"(?<![A-Za-z])[A-Za-z]{5}\s?\d{4}\s?[A-Za-z](?![A-Za-z])")
HIDDEN = "[hidden]"
CHAT_WORDS = word_set("सब सही ठीक बस बाकी दीजिए कृपया प्लीज़ please और कुछ मिनट सेकंड minute second रुको रुकिए बोला")


def join_letters(t: Tokens) -> str:
    """The words of a turn, with letters that spell a name joined: 'ओ टी पी' and 'O.T.P.' are ओटीपी."""
    keys, out, i = [k for k in t.key if not is_mark(k)], [], 0
    names = {"otp": plain("ओटीपी"), "cvv": plain("सीवीवी"), "cvc": plain("सीवीवी"), "upi": plain("यूपीआई"), "pan": plain("पैन"), "pin": PIN_WORD, "mpin": plain("एमपिन"), "atm": plain("एटीएम")}
    while i < len(keys):
        for size in (4, 3):
            letters = "".join(LETTERS.get(k, "?") for k in keys[i:i + size])
            if len(letters) == size and letters in names:
                out.append(names[letters])
                i += size
                break
        else:
            out.append(keys[i])
            i += 1
    return " ".join(out)


class Guard:
    """Hides secrets in one call. It remembers one turn, because people say "मेरा ओटीपी है", wait, and then say the number."""

    def __init__(self):
        self.open = 0  # how many more turns may hold the number of a secret that was named, or hidden
        self.loose = False  # the last turn had a number without an address word next to it
        self.tail = ""  # its last two words, for "ओ" ... "टी पी 4821"

    def hide(self, text: str, asked: str, changing: bool = False) -> tuple[str, str, bool]:
        """The safe text, why something was hidden ('secret', 'pin' or ''), and whether this turn says that the number in the
        turn before was a secret. changing: the customer was just asked what to change in the address."""
        t = Tokens(text)
        spoken = join_letters(t)
        code = CODE_RE.search(PIN_CODE_RE.sub(" ", spoken))
        named = bool(SECRET_RE.search(spoken)) or bool(self.tail) and bool(SECRET_RE.search(join_letters(Tokens(self.tail + " " + text))))
        parts = fixed_parts(t, letters=False)  # "ओटीपी, A 4821" is no flat
        labelled = {i for _, _, a, b in parts for i in range(a, b)}
        about_pin = PIN_WORD in t.key
        everything = number_runs(t)
        loose = number_runs(t, labelled)
        if code and not named:  # "कोड है 560034" is the answer to "what is your PIN code?"
            named = not ("pin" in asked and any(r.size == 6 for r in loose) and not CAME_RE.search(spoken) and not re.search(any_of("डिलीवरी|delivery|वन टाइम|वनटाइम|one time|सीक्रेट|secret"), spoken))
        came = self.came_by_phone(t, loose, named)
        secret: set[int] = set()
        why = ""
        if HIDDEN in text:  # a saved turn, played again
            why = "secret" if named or came or not (about_pin or "pin" in asked) else "pin"
        refuses = bool(set(t.key) & NOT)
        # What is left when numbers and small words are gone: "302 सनराइज़" is an address, "4821 है" is not
        content = [k for i, k in enumerate(t.key) if k not in FILLER | NOT | NUMBER_WORD | TWICE.keys() | HUNDRED and not is_mark(k) and not is_number(k) and not CAME_RE.fullmatch(k)]
        if named or self.open and not parts and not content:
            # "ओटीपी नहीं दूँगी, फ्लैट 302 है" and "ओटीपी 4821 है, फ्लैट 302" keep the 302
            kept = [r for r in loose if refuses and self.own_clause(t, r, code) or named and self.address_clause(t, r, everything)]
            runs = [r for r in loose if r not in kept]
            for run in runs or ([] if refuses or kept or self.far(t, parts) else everything):
                secret |= set(range(run.start, run.end))
        if named:  # an expiry date such as 12/28 is no house number
            for _, _, a, b in parts:
                words = " ".join(k for k in t.key[slice(*self.clause(t, a))] if not is_mark(k))
                if t.key[a][0].isdigit() and (SECRET_RE.search(words) or CODE_RE.search(PIN_CODE_RE.sub(" ", words))):
                    secret |= set(range(a, b))
        for run in came:
            secret |= set(range(run.start, run.end))
        for run in everything:
            if run.size >= 9 and not any(a <= run.start and run.end <= b for _, _, a, b in parts if any(is_house_number(k) or k in SLASH for k in t.key[a:b])):
                secret |= set(range(run.start, run.end))  # a phone, card, account or Aadhaar number, even if nobody names it
        if secret:
            why = "secret"
        # "1204 नहीं, 1402", and "5310 है, आपने 5301 बोला": two numbers of one length and a no compare two flats
        sizes = [run.size for run in loose]
        fixes = changing or any(kind == "number" for kind, _, _ in settle(text)[1]) or not named and len(sizes) == 2 and sizes[0] == sizes[1] and bool(set(t.key) & (NOT | word_set("गलत galat wrong")))
        for run in loose:
            in_turn = set(range(run.start, run.end))
            if in_turn <= secret or run.size == 6:
                continue
            if named and self.address_clause(t, run, everything):
                continue
            pin_next = about_pin and run is next((r for r in loose if r.start > t.key.index(PIN_WORD)), None)
            if run.size >= 7 or pin_next or "pin" in asked and run.size >= 3:
                secret |= in_turn  # not six digits: half a PIN code, or somebody's card PIN
                why = why or ("pin" if about_pin or "pin" in asked else "secret")
            elif asked == "who" and run.size >= 3 or asked == "confirm" and run.size in (4, 5) and not parts and not fixes and \
                    not (run.start > 1 and t.key[run.start - 1] in NUMBER_WORD and t.key[run.start - 2] in LABELS["building"]):
                secret |= in_turn
                why = "secret"
        if named:  # a PAN or a password also has letters
            spelled = [i for i, k in enumerate(t.key) if k in LETTERS]
            groups = [g for g in spelled if g + 1 in spelled or g - 1 in spelled]
            if secret and len(groups) >= 3:
                secret |= set(groups)
            if (word := next((i for i, k in enumerate(t.key) if k == plain("पासवर्ड")), None)) is not None:
                rest = [i for i in range(word + 1, len(t)) if t.key[i] not in word_set("है is मेरा का नंबर") and not is_mark(t.key[i])]
                if rest and not set(t.key[word:]) & (NOT | word_set("क्या क्यों why what")):
                    secret |= set(rest)
                    why = "secret"
        for m in [*PAN_RE.finditer(text), *re.finditer(r"\S+@\S+", text)]:
            secret |= {i for i, (a, b) in enumerate(t.at) if a < m.end() and b > m.start()}
            why = "secret"
        safe, i = "", 0
        pos = 0
        while i < len(t):
            if i in secret:
                end = i + 1
                while end < len(t) and (end in secret or is_mark(t.key[end]) and end + 1 in secret):
                    end += 1
                safe += text[pos:t.at[i][0]] + HIDDEN
                pos, i = t.at[end - 1][1], end
            else:
                i += 1
        safe += text[pos:]
        # "यह मेरा ओटीपी है", but not "यह ओटीपी नहीं है"
        late = named and not everything and self.loose and bool(set(t.key) & word_set("यह ये यही वह वो वही this that it था थी")) and HIDDEN not in text and \
            not re.search(rf"(?:{SECRET_RE.pattern}|{CODE_RE.pattern}) (?:नहि|not)", spoken)
        waiting = named or bool(came) or not any(r.size > 1 for r in everything)  # "ओटीपी", then "एक मिनट, चश्मा लगा लूँ", then "4821"
        self.open = 0 if refuses and not secret else 2 if (named or came) and (not everything or secret) else max(0, self.open - 1) if waiting else 0
        self.loose = not secret and (any(r.size >= 3 for r in loose) or any(r.size >= 4 for r in everything))
        self.tail = " ".join(k for k in t.key[-2:] if k in LETTERS)
        return safe, why, late

    @staticmethod
    def clause(t: Tokens, at: int) -> tuple[int, int]:
        """Where the part between two commas starts and ends."""
        ends = [i for i, k in enumerate(t.key) if k in {",", "।", ";", "?", ".", "और", "aur", "and"} and not (0 < i < len(t) - 1 and is_number(t.key[i - 1]) and is_number(t.key[i + 1]))]
        return max([i + 1 for i in ends if i < at], default=0), min([i for i in ends if i >= at], default=len(t))

    def own_clause(self, t: Tokens, run: Run, code) -> bool:
        """'ओटीपी नहीं दूँगी, 302 सनराइज़': the number stands in another part, with a name next to it."""
        a, b = self.clause(t, run.start)
        words = " ".join(k for k in t.key[a:b] if not is_mark(k))
        return a > 0 and not SECRET_RE.search(words) and not CODE_RE.search(words) and any(
            k not in FILLER | NOT and not is_number(k) and not is_mark(k) for k in t.key[a:b])

    def address_clause(self, t: Tokens, run: Run, everything: list[Run]) -> bool:
        """'ओटीपी 9315 है और घर है बी 204': the secret has its own number, and this one stands with घर or पिन कोड in another part."""
        a, b = self.clause(t, run.start)
        words = " ".join(k for k in t.key[a:b] if not is_mark(k))
        if self.secret_words(words) or CAME_RE.search(words) or not (run.size == 6 and PIN_CODE_RE.search(words) or run.size <= 4 and set(t.key[a:b]) & FLAT):
            return False
        around = [self.clause(t, r.start) for r in everything if r.size >= 3 and r is not run and not a <= r.start < b]
        return any(self.secret_words(" ".join(k for k in t.key[c:d] if not is_mark(k))) for c, d in around)

    @staticmethod
    def secret_words(words: str) -> bool:
        return bool(SECRET_RE.search(words) or CODE_RE.search(PIN_CODE_RE.sub(" ", words)))

    def far(self, t: Tokens, parts: list) -> bool:
        """Does every number have an address label, in another part than the secret's name? 'ओटीपी आया था, फ्लैट 302 है'."""
        for _, _, a, b in parts:
            words = join_letters(Tokens(t.slice(*self.clause(t, a))))
            if SECRET_RE.search(words) or CODE_RE.search(PIN_CODE_RE.sub(" ", words)):
                return False
        return bool(parts)

    def came_by_phone(self, t: Tokens, loose: list[Run], named: bool) -> list[Run]:
        """Numbers that came by message or phone: '739100 आया है', 'मैसेज में 4821', 'फोन पर आया है, 4821'."""
        # "आई 203" at the start of a part is flat I-203. Elsewhere "आई" means "came"
        letter_i = lambda i: t.key[i] == plain("आई") and i + 1 < len(t) and is_number(t.key[i + 1]) and (i == 0 or is_mark(t.key[i - 1]) or t.key[i - 1] in FLAT | NUMBER_WORD)
        found = []
        for run in loose:
            if run.size < 3:
                continue
            a, b = self.clause(t, run.start)
            words = SHOP_RE.sub(" ", " ".join(k for i, k in enumerate(t.key[a:b], a) if not is_mark(k) and not letter_i(i)))
            alone = all(k in FILLER | NUMBER_WORD | NOT | word_set("दिखा दिख लिखा उसमें इसमें उस इस देखा नया अभी") or is_number(k) or is_mark(k) or k in TWICE for k in t.key[a:b])
            all_words = SHOP_RE.sub(" ", " ".join(k for i, k in enumerate(t.key) if not is_mark(k) and not letter_i(i)))
            told = " ".join(k for k in t.key[max(a, run.start - 6):run.start] if not is_mark(k))
            if TOLD_RE.search(told) or TOLD_TO_RE.search(told) and re.search(r"(?<!\S)(?:बोल|बता|दे|दि|कह|दिखा|सुना|tell|say)", " ".join(t.key[run.end:b])):
                found.append(run)
                continue
            if CAME_RE.search(words) or alone and CAME_RE.search(all_words):
                found.append(run)
        return found


# ---------------------------------------------------------------------------
# What do they want? Fixed rules: don't call me, wrong number, later, a person, yes
# ---------------------------------------------------------------------------
RELATIVE = ("बेटा|बेटी|पति|पत्नी|वाइफ|हस्बैंड|भाई|बहन|माँ|मम्मी|पिता|पापा|बहू|दामाद|सास|ससुर|देवर|ननद|भाभी|पोता|पोती|दोस्त|सहेली|पड़ोसी|पड़ोसन|चाचा|चाची|मामा|मौसी|दादी|नानी|बीवी|"
            "रूममेट|नौकर|नौकरानी|ड्राइवर|गार्ड|सिक्योरिटी|किराएदार|son|daughter|husband|wife|mother|father|brother|sister|neighbour|neighbor|friend|roommate|guard")
CALL = word_set("कॉल कॉलों फोनों कॉल्स कॉलिंग फ़ोन फ़ोन्स टेलीफ़ोन संपर्क ring ringing contact contacting रिंग")
_CALL = "(?:" + "|".join(CALL) + ")"
NOT_ABOUT_CALLS = [re.compile(p) for p in (
    r"(?:घटि|बेल|डोरबेल|bell|doorbell|हार्न) (?:मत|ना|न|नहि) \S+",  # "don't ring the bell, phone me"
    rf"(?:बिना|without) (?:\S+ )?{_CALL}(?: (?:किए|करे|के))?|{_CALL} (?:किए |करे |के )?बिना",  # "don't come without calling"
    rf"{_CALL} (?:\S+ ){{0,3}}(?:(?:मत|ना|न|नहि) भुल\S*|भुल\S* (?:मत|नहि|ना))|(?:don't|dont|not|never) (?:forget|hesitate)(?: to)?",
    r"(?:हिचक|सकोच|शरमा|झिझक|देर|भुल)\S*(?: कर\S*)? (?:मत|नहि|ना|न)|कोइ बात नहि|(?:मत|ना) (?:हिचक|सकोच|शरमा|झिझक|भुल)\S*",
    r"(?<!\S)(?:मत|नहि|ना|न) कर(?:ना|नि) पड\S*|(?<!\S)(?:ना|न|नहि) (?:\S+ ){1,2}तो(?!\S)",  # "रास्ता न मिले तो"
    r"(?:दिक्कत|परेशानि|प्राब्लम|problem|हर्ज|issue|एतराज|बुराइ) (?:भि )?(?:नहि|not)|no (?:problem|issue)|परेशान (?:मत|ना|न) हो\S*",
    rf"{_CALL} (?:तो |भि |हि )?(?:करते|करता|करति|किया|आता|आया|आइ) (?:हि |भि |तो )?नहि|{_CALL} (?:ना|न|नहि) (?:लगे|लग|लगता|लगा|मिले|उठा\S*|बजे)(?!\S)",
    rf"{_CALL} (?:वाले |वालि |रिपेयर |repair )?(?:कि |के )?(?:दुकान|शाप|स्टोर|shop|store|बूथ|booth|सेटर|centre|center|एक्सचेज|exchange)(?!\S)",
    rf"{_CALL} (?:मत|नहि) (?:काट|रख)\S*|{_CALL} (?:काट|रख)\S* (?:मत|नहि)|(?:मत|नहि) (?:काट|रख)\S*(?: {_CALL})?|(?:don't|dont|not) (?:cut|hang|disconnect)(?: up)?(?: the)?(?: {_CALL})?",
    # He never phoned, I couldn't pick up, my phone was off: about a call that is over
    rf"{_CALL}(?: (?:तो|हि|भि|मुझे|हमे|वगैरह|उठा|लग|मिल|कर|आ|अटेड|रिसिव|पिक))* नहि (?:किया(?! कर)|कि|किए|आया|आइ|आयि|आता|आते|उठा\S*|लगा|लग \S+|लगता|मिला|मिल \S+|था|थि|हुआ|गया|दिया|करते|करता|करति|कर (?:पा|रह)\S*|पा\S*)(?= |$)",
    r"(?:आवाज|सुनाइ|नेटवर्क|voice|hear)(?: \S+){0,2} (?:नहि|not)|(?:can't|cannot|not) hear",
    rf"नहि (?:किया|आया|उठाया|उठाते) {_CALL}|(?:उठा|लग|मिल) नहि (?:पा|रह)\S*",
    rf"(?:didn't|did not|never|nobody|no one|not) (?:called|get|got|receive|received|a|any|the|pick|picked|been|answer|answered)(?: \S+){{0,3}} {_CALL}|(?:nobody|no one|never|not) (?:called)(?: me)?|(?:didn't|did not|nobody|no one|couldn't|could not) (?:even |ever )?{_CALL}",
    rf"(?:बद|आफ|off|स्विच आफ) (?:हो गया|हो गइ|था|थि|है|रह\S*|पड\S*|आ रहा)|{_CALL} (?:साइलेट|silent)\S*")]
_LATER = any_of("बाद में|थोड़ी देर बाद|थोड़ी देर|देर में|शाम को|शाम में|दोपहर को|दोपहर में|सुबह|कल|परसों|घंटे बाद|later|tomorrow|in the evening|evening")
LATER_RE = re.compile(rf"{_LATER} (?:(?:मुझे|मुझको|आप|फिर|से|दोबारा|एक|बार|वापस) )*(?:{_CALL} |बात )?(?:(?:बात|वापस) )?(?:कर|किजि|लगा|कर\S*)\S*(?!.*(?:मत|नहि))|{_CALL} (?:me )?(?:back )?(?:\S+ )?{_LATER}(?!.*(?:मत|नहि))|^(?:नो )?(?:अभि नहि |not now |अभि \S+ \S+ हु )?{_LATER}$")
BUSY_RE = re.compile(any_of("बाद में बात|बाद में कीजिए|बाद में करना|busy हूँ|मीटिंग में हूँ|गाड़ी चला|ड्राइव कर|driving|in a meeting|i am busy|i'm busy|बिज़ी हूँ|व्यस्त हूँ|अभी टाइम नहीं|अभी समय नहीं|not now|call later"))
STOP_RE = re.compile("|".join((
    any_of("डीएनडी|डी एन डी|dnd|d n d|unsubscribe|opt out|leave me alone|do not disturb|don't disturb|don't bother|stop bothering|stop contacting|पीछा छोड़|पीछा छोड़ो|पीछा छोड़िए|अकेला छोड़|fed up|"
           "take me off|remove me|remove my|delete my number|block my number|नंबर ब्लॉक कर"),
    r"(?:परेशान|तग|डिस्टर्ब|disturb)(?: \S+){0,3}? (?:मत|ना|नहि)(?! हो)(?!\S)|(?:परेशान|तग) कर(?:ते| रहे| रखा|ना बद)|(?:मत|ना) (?:परेशान|तग)",
    r"(?:लिस्ट|सुचि|रिकार्ड|list|record) (?:मे )?(?:से )?(?:\S+ ){0,2}(?:हटा|निकाल|काट|डिलिट|रिमुव|मिटा|remove|delete)",
    rf"(?:हटा|निकाल|remove|delete|take)\S* (?:\S+ ){{0,3}}(?:लिस्ट|list|record)(?!\S)",
    rf"{_CALL} (?:कर|लगा)\S* (?:हि )?छोड\S*|बद (?:कर\S*|किजि\S*)(?: \S+)* {_CALL}|{_CALL}(?: \S+){{0,9}} बद (?:कर|किजि)\S*(?! (?:दिया|रखा|रखि|के))")))
STOP_RE = re.compile(rf"(?<!\S)(?:{STOP_RE.pattern})")
NOT_MY_NUMBER_RE = re.compile(rf"(?<!\S)(?:फ्लैट|मकान|घर|हाउस|प्लाट|गलि|रोड|पिन|फ्लोर|सेक्टर|ब्लाक|दुकान|गेट|मजिल|बिल्डिग|सोसाइटि|अपार्टमेट|कालोनि|एरिया|इलाके|शहर|मदिर|स्कुल|flat|house|building)(?: (?:का|के|वाला|वालि))? (?:नबर|नाम|name)")
# Take my number, name or calls off: any removing word with any of these words, in any order
REMOVE_RE = re.compile(r"(?<!\S)(?:हटा|हटव|हटाव|निकाल|निकलव|डिलिट|डिलीट|रिमुव|मिटा|मिटव|इरेज|काटो|काट दो|काट दि|कटवा|भुल जा|काढ|remove|delet|erase|hatva|hatwa|hata|nikal|mita|काट के|unsubscrib|अनसब्सक्राइब)\S*")
MINE = word_set("नंबर नाम लिस्ट सूची रिकॉर्ड सिस्टम डेटाबेस डेटा मैसेज list record records name system database data contact कॉन्टैक्ट कॉन्टेक्ट") | CALL
MESSAGES_RE = re.compile(rf"(?<!\S)(?:{plain('मैसेज')}|{plain('मैसेजेस')}|messages)(?: \S+){{0,3}} (?:मत|बद|ना)(?!\S)|(?:stop|no more|don't|dont|मत)(?: \S+){{0,2}} (?:{plain('मैसेज')}|messages|messaging|texting)")
THREAT_RE = re.compile(r"(?<!\S)(?:कप्लेट|कप्लेन|कम्प्लेट|शिकायत|पुलिस|केस|कोर्ट|ब्लाक कर|ट्राई|complaint|complain|police|sue|court|report you|ब्लाक मार)(?!\S* (?:स्टेशन|चौकि|केद्र|लाइन|station|कालोनि|क्वार्टर|थाना|थाने|भवन|के सामने|के पिछे|के बगल|हाउस|रोड|परिसर|नगर))")
OVER_RE = re.compile(r"^(?:(?:बस|प्लिज|please|अब|ये|यह|यहि|सब|जि|भाई|भाइ|अरे) )*बद (?:करो|किजिए|करिए|कर दो|कर दिजिए|करे)(?: (?:ये|यह|सब|भाइ|जि|प्लिज|बस))*$|^(?:अब |फिर |आगे |प्लिज )+(?:से )?मत कर\S*$|^(?:please )?(?:stop|स्टाप)(?: please| it)?$")
# "Don't call me" in other languages, in their own script and as Prisma may write them in Hindi script
OTHER_LANGUAGES_RE = re.compile(
    r"(?:कॉल|फोन|फ़ोन)\s*(?:करू|करु)\s*(?:नका|नकोस|नको)|(?:कॉल|फोन|फ़ोन)\s*नको|"  # Marathi
    r"(?:ફોન|કૉલ|કોલ)\S*\s+(?:\S+\s+)?(?:ના|નહીં|નહિ|બંધ|મત)|(?:फोन|कॉल)\s+ना\s+करो|"  # Gujarati
    r"(?:ফোন|কল)\S*\s+(?:\S+\s+)?(?:করবেন\s*না|কোরো\s*না|করো\s*না|না|বন্ধ)|(?:फोन|कॉल)\s+(?:कोरबेन|करबेन|कोरो)\s+ना|"  # Bengali, Assamese
    r"(?:கால்|ஃபோன்|போன்|அழைக்க|கூப்பிட)\S*\s*(?:\S*(?:ாதீங்க|ாதீர்கள்|வேண்டாம்|ாதே))|(?:कॉल|फोन)\s+(?:पण्णादी|पन्नादी|पण्णवे|वेंडाम|वेण्डाम)\S*|"  # Tamil
    r"(?:కాల్|ఫోన్)\S*\s*(?:\S*(?:ొద్దు|కండి|వద్దు|కు))|(?:कॉल|फोन)\s+(?:चेयकंडि|चेयकण्डि|चेयवद्दु|चेयोद्दु)\S*|"  # Telugu
    r"(?:ಕಾಲ್|ಫೋನ್|ಕರೆ)\S*\s*(?:\S*(?:ಬೇಡಿ|ಬೇಡ))|(?:कॉल|फोन)\s+माडबेड\S*|"  # Kannada
    r"(?:വിളിക്കരുത്|വിളിക്കണ്ട|വിളിക്കേണ്ട)|(?:കോൾ|ഫോൺ)\s*(?:ചെയ്യരുത്|വേണ്ട)|विलिक्क(?:रुत|ण्ड|ंड)\S*|"  # Malayalam
    r"(?:ਫੋਨ|ਫ਼ੋਨ|ਕਾਲ)\S*\s+(?:ਨਾ|ਨਹੀਂ|ਮਤ|ਬੰਦ)|(?:फोन|कॉल)\s+ना\s+कर(?:यो|ीं|ना)|"  # Punjabi
    r"(?:ଫୋନ|ଫୋନ୍|କଲ)\S*\s+(?:କରନ୍ତୁ\s*ନାହିଁ|କରନି|ନାହିଁ|ବନ୍ଦ)")  # Odia


def removes(text: str, words: str) -> bool:
    """'मेरा नंबर हटवा दीजिए', 'number delete karo'. Not 'पुराना नंबर हटा दो, फ्लैट नंबर 12 लिखो', which corrects an address."""
    if not REMOVE_RE.search(words) or not set(words.split()) & MINE:
        return False
    if set(words.split()) & MINE <= CALL and re.search(r"(?<!\S)काट", words):
        return False  # "कॉल काट दो" is about this call
    clear = set(words.split()) & (MINE - word_set("नंबर नाम name")) or re.search(r"(?<!\S)(?:मेरा|मेरे|मेरि|mera|my|माझा|me|मुझे)(?!\S)", words)
    return bool(clear) or not fixed_parts(Tokens(text)) and not re.search(r"(?<!\S)(?:लिख|कि जगह)", words)  # "ये नाम हटा दो, सनशाइन लिखो"


# --- calls: "never again" blocks the number, "not at night" goes to a person, and "call me when you reach" is a plain wish
_AGAIN = r"(?<!\S)(?:दोबारा|दुबारा|आइदा|आगे से|आगे|अब से|आज से|कल से|आज के बाद|इसके बाद|फिर|कभि|हमेशा|again|ever|anymore|any more|किसि भि (?:समय|टाइम|वक्त))(?!\S)"
_ASKS = r"(?:करना|कर ले\S*|कर दे\S*|कर दो|कर दि\S*|कर लि\S*|कर लो|करे|करो|करिए\S*|करिएगा|किजि\S*|करवा दे\S*|करवा दि\S*|करवा दो|करवाइए|करवाना|करके|करने के लिए|लगा|लगाना|लगा ले\S*|लगा दे\S*|मिला ले\S*|मिला दे\S*|मार\S*|घुमा\S*|दे दे\S*|दे दो|दिजि\S*)"
# A no that belongs to a call: "फोन मत करना", "कॉल नहीं चाहिए", "don't ever call". Not "करना ना", which only sounds friendly
NO_CALL_RE = re.compile(
    rf"(?<!\S){_CALL}(?! (?:\S+ )?कर (?:लि|ले|लो|दे|दि|दो)\S* (?!मत|नहि|ना(?!\S)))(?: \S+){{0,5}}? (?:(?:मत|नहि|मना|नको|नका|stop)(?!\S)|(?:ना|न) (?=कर|किजि|किया|कि जा|लगा|मिला|हो|भेज|आ(?:ए|ये|ना|नि)(?! से)))"
    rf"|(?<!\S)(?:मत|नको)(?: \S+){{0,3}} {_CALL}(?!\S)|(?<!\S)नहि चाह\S*(?: \S+){{0,7}} {_CALL}(?!\S)|(?<!\S)(?:ना|न|नहि) (?:\S+ ){{0,1}}{_CALL} (?:कर|आ|किया|चाह)"
    rf"|(?<!\S)(?:don't|dont|do not|never|stop|quit|no more|not to|नेवर|डोट|डोन्ट|स्टाप|नो मोर|no need to|no|नो|not want|need not)(?: \S+){{0,4}}? {_CALL}(?!\S)")
_TIME = (r"(?:रात|सुबह|सवेरे|दोपहर|दिन मे|शाम|बजे|अभि|कल|परसो|आज|इतवार|रविवार|सडे|सोमवार|मगलवार|बुधवार|गुरुवार|शुक्रवार|शनिवार|छुट्टि|वक्त|समय|टाइम|time|sunday|saturday|monday|weekend\S*|weekday\S*|"
         r"night|morning|evening|afternoon|now|today|tomorrow|before|after|during|between|until|till|while|hours|o'clock|pm|am|लच|lunch|नमाज|पुजा|मिटिग|meeting|office hours|सोते|सोता|सोति|सो|घटे|मिनट|जल्दि)")
_OTHERS = (rf"(?:गार्ड|वाचमैन|चौकिदार|मालिक|किराएदार|नौकर|{any_of(RELATIVE)}|उस|उन|इन|हस्बैड|ससुराल|आफिस|office|मैडम|सर) (?:जि )?(?:को|के|वाले|का|पर)|(?:उसको|उसे|उनको|उन्हे|उनके|उसके)(?!\S)|"
           r"(?:पुराने|दुसरे|पहले वाले|लैडलाइन|old|other|landline|घर वाले)(?: \S+){0,2} (?:नबर|पर|number)|(?:the|my) (?:गार्ड|guard|husband|wife|son|daughter|mother|father|neighbour|neighbor|old|other|office|landline|watchman)")
ASKS_CALL_RE = re.compile(
    rf"(?<!\S){_CALL}(?: \S+){{0,3}}? {_ASKS}(?!\S)|(?<!\S)(?:मुझे|मुझको|हमे|(?:इस|इसि|उस|उसि|दुसरे|नए)(?: वाले)?(?: नबर)? पर|शाम को|परसो|कल|दिन मे|बाद मे)(?: \S+){{0,3}} (?:करना|कर ले\S*|कर लि\S*|कर लो|कर दे\S*|किजि\S*|करे)(?!\S)"
    rf"|(?<!\S){_CALL} (?:me|my|us|the|on|before|when|once|after|him|her|from|if|only|at|in|as)(?!\S)(?!(?: \S+){{0,2}} again)|(?:give|दे) (?:\S+ ){{0,3}}{_CALL}")
_NOT_A_WISH = re.compile(r"(?<!\S)(?:बद|छोड\S*|मना|परेशान|तग|बार बार|रोज|कितनि बार|दिमाग|बेकार|क्यो|why|ब्लाक|block|खबरदार|शर्म|उत्पिडन|मुक्ति|छुटकारा|कप्लेट|शिकायत|पुलिस|complaint)(?!\S)")
# "फिर फोन किया तो देख लेना", and calls that come too often
IF_AGAIN_RE = re.compile(rf"(?:{_AGAIN}|(?<!\S)(?:अब|अगलि बार)(?!\S)).*{_CALL} (?:\S+ ){{0,2}}?(?:किया|आया|आइ|कि|लगाया|आ गया|करोगे|करेगे)(?: ना| न)? तो|{_CALL} (?:\S+ ){{0,3}}तो (?:\S+ ){{0,3}}(?:देख लेना|अच्छा नहि|बुरा होगा|ठिक नहि)|(?<!\S)if (?:\S+ ){{1,2}}{_CALL} (?:\S+ ){{0,3}}again")
NO_RING_RE = re.compile(r"(?<!\S)(?:नबर|फोन|मोबाइल) (?:पर|कि) (?:\S+ ){0,3}?घटि (?:\S+ )?(?:नहि|मत|ना|न) बज(?:नि|े)")
_WELCOME = re.compile(r"(?<!\S)(?:उठा|बता|मिल|निचे|दरवाज|खोल|ले लु|दे दु|आ जाउ|समझा)\S*")
_OFTEN = r"(?:(?:दिन|हफ्ते|घटे|महिने) मे \S+ (?:बार|दफा)|बार बार|रोज|हर दिन|दिन भर|सारा दिन|सारे दिन|दिन रात|सुबह शाम|कितनि बार|कितनि दफा|कितने|इतने|इतनि बार|हर घटे|every day|everyday|all day|constantly|keep|so many|हजार बार|सौ बार|दस बार|पचास बार)"
TOO_OFTEN_RE = re.compile(rf"(?<!\S){_OFTEN}(?!\S).*{_CALL}|{_CALL}.*(?<!\S){_OFTEN}(?!\S)")
COMPLAINS_RE = re.compile(r"(?<!\S)(?:आ (?:रह|जात)\S*|आता|आते|आति|आए|करते|कर रह\S*|करके|करेगे|करोगे|क्यो|calling|calls|why|हो गए|हो गया)(?!\S)")
ANNOYED_RE = re.compile(r"(?<!\S)(?:उत्पिडन|शर्म|खबरदार|तमाशा|बर्दाश्त|तग|परेशान|दिमाग|सिरदर्द|जिना हराम|चैन|sick of|tired of|fed up|annoy\S*|irritat\S*|harass\S*|nuisance|पक (?:ग|चु)\S*|मुक्ति|छुटकारा|पिछे पड\S*|बख्श\S*|थक ग\S*|enough)(?!\S)")
_LEAVE_IT = re.compile(r"(?<!\S)(?:आ जा\S*|चले आ\S*|आ जाए|छोड दे\S*|छोड दो|रख दे\S*|रख दो|दे देना|दे दो|दे दिजि\S*|leave it|just leave|just come|drop it|घटि|बेल|bell)")


def clauses(text: str) -> list[str]:
    """The parts of a turn between commas and full stops, in one spelling. 'फोन, मत करना' stays together."""
    parts: list[str] = []
    for piece in re.split(r"[,।;.!?]|\s(?:और|लेकिन|मगर|but|and)\s", text):
        words = said(piece)
        if parts and re.fullmatch(r"(?:मत|नहि|ना|न|not)(?: (?:कर|किजि|किया|लगा|मिला)\S*)*(?: (?:करो|भाइ|जि|प्लिज|please))*", words):
            parts[-1] += " " + words
        elif words:
            parts.append(words)
    return parts


def call_wish(text: str) -> str:
    """What this turn says about calls: 'stop' (never again), 'limit' (not at night, not the guard, no need this time) or ''.
    A wish to be called, such as "इसी नंबर पर फोन कर लीजिए", never blocks. A plain "don't call" always does."""
    if OTHER_LANGUAGES_RE.search(text):
        return "stop"

    def calm(words: str) -> str:
        words = NOT_MY_NUMBER_RE.sub(" ", re.sub(r"(?<!\S)(?:नो|no) (?=\d)", "नबर ", words))
        for pattern in NOT_ABOUT_CALLS:
            words = pattern.sub(" ", words)
        return " ".join(words.split())

    words = calm(said(text))
    parts = [part for part in map(calm, clauses(text)) if part]
    has_call = re.compile(rf"(?<!\S){_CALL}(?!\S)")
    no_again = re.compile(rf"{_AGAIN}(?: \S+){{0,4}} (?:मत|नहि|ना|न) (?:कर|किजि|किया|लगा|मिला|घुमा)")
    refused = [part for part in parts if NO_CALL_RE.search(part) or no_again.search(part)]
    wishes = [part for part in parts if part not in refused and ASKS_CALL_RE.search(part) and not _NOT_A_WISH.search(part) and not IF_AGAIN_RE.search(part)]
    corrects = re.search(r"(?<!\S)(?:नया|नइ|गलत|कि जगह)(?!\S).*लिख|लिख.*(?<!\S)(?:नया|कि जगह)(?!\S)|नाम (?:\S+ ){0,3}(?:बिल्डिग|सोसाइटि|गलि|रोड) का(?!\S)", words) and not re.search(r"मेरा नबर|my number", words)
    if corrects and REMOVE_RE.search(words):  # "पुराना पता लिस्ट से हटा दो, नया लिखो"
        words = STOP_RE.sub(" ", words)
    elif removes(text, words) and not (wishes and not set(words.split()) & word_set("लिस्ट list रिकॉर्ड record records सूची डेटा data डेटाबेस database")):
        return "stop"
    strong = STOP_RE.search(words) or MESSAGES_RE.search(words) or OVER_RE.search(words) or "ब्लाक कर" in words or \
        THREAT_RE.search(words) and bool(set(words.split()) & (CALL | word_set("नंबर मैसेज दोबारा तुमको तुम्हें आपको"))) or \
        NO_RING_RE.search(said(text)) or IF_AGAIN_RE.search(words) and not _WELCOME.search(words) or ANNOYED_RE.search(words) and has_call.search(words) or \
        any(TOO_OFTEN_RE.search(part) and COMPLAINS_RE.search(part) for part in parts)
    if wishes and any(re.search(r"(?<!\S)(?:पर|को|मुझे) (?:मत|नहि|ना)(?: कर\S*)?$", part) for part in parts):
        return "limit"  # "इस नंबर पर मत करना, दूसरे पर फोन करना"
    if not refused:
        if strong:
            return "limit" if wishes and not IF_AGAIN_RE.search(words) else "stop"
        # A call word with a no or a complaint, in words no rule knows: the call goes on, and a person reads the sentence
        doubt = [part for part in parts if has_call.search(part) and (set(part.split()) & word_set("मत नहीं न don't stop बंद") or _NOT_A_WISH.search(part))]
        return "limit" if doubt and not wishes else ""
    if wishes:
        return "limit"  # "गार्ड को मत करना, मुझे करना"
    if strong:
        return "stop"
    for part in refused:
        time_or_person = re.search(rf"(?<!\S){_TIME}(?!\S)|(?<!\S){_OTHERS}", re.sub(r"(?<!\S)(?:आज|कल|अब) से(?!\S)|आज के बाद|इसके बाद|किसि भि (?:समय|टाइम|वक्त)|दिन रात|सुबह शाम", " ", part))
        no_need = re.search(r"जरुरत|need", part) and not re.search(r"(?<!\S)(?:आगे|कभि|आइदा|अब से|ever|again)(?!\S)", part)
        leave_it = _LEAVE_IT.search(words) and not re.search(r"(?<!\S)(?:मुझे|मेरे|हमे|me|कोइ)(?!\S)", part)
        if re.search(_AGAIN, part) and not no_need or not (time_or_person or leave_it or no_need and set(words.split()) & word_set("पता address")):
            return "stop"
    return "limit"


def refuses_calls(text: str) -> bool:
    return call_wish(text) == "stop"


# Words around a wish to be called. "पहुँचकर इसी नंबर पर फोन कर लीजिएगा" is cut out of the turn, so the address before it stays clean
CALL_TALK = CALL | FILLER | NOT | word_set(
    "मत बिना किए करना करो कीजिए करिए करके करवा करवाइए करने करेंगे करोगे कीजिएगा करिएगा करें करे लेना लीजिएगा देना दीजिए दीजिएगा दो दें दे देंगे लगाना लगा लगाइए मार मारना घुमा मिला मिलाना ज़रूर पहले बाद आने आकर आके आ पहुँचकर पहुँच पहुँचने पहुँचते पहुँचो पहुँचें पहुँचे "
    "जब तब जैसे इस इसी उस उसी दूसरे दूसरा नए मुझे मुझको मुझसे हमें हमको एक बार प्लीज़ please आप और या अगर बताना देना सकते सकती तभी निकलने निकल रात सुबह शाम दोपहर दिन बजे मिनट घंटे अभी थोड़ी देर कभी वॉट्सऐप व्हाट्सएप whatsapp मिस्ड missed "
    "ड्राइवर driver rider राइडर delivery डिलीवरी boy बॉय लड़के बोलो बोलना बोलिए बोलिएगा कहना नेटवर्क चाहो बस ताकि इसलिए वापस back सीधे खुद बात गार्ड guard वाचमैन ज़रूरत चलेगा टाइम time समय वक्त "
    "me my us we you your when before after once reach reaching come coming arrive arriving on this that number then first if can could will would just only not don't dont at night in morning evening any anytime him her them give near outside there here for to with later let know get got be")
CALL_ACT = word_set("मत don't dont do never at कर करना करके करवा करवाइए करने करेंगे कीजिए कीजिएगा करिए करिएगा करें करे करो लगाना लगा लगाइए मार मारना घुमा मिला मिलाना दे देना दीजिए me us my before when on once after")
AT_THE_DOOR = word_set("घर गेट gate नीचे बाहर दरवाज़े बिल्डिंग building सोसाइटी सोसायटी गली लॉबी रिसेप्शन")
# What people tell a driver, with no part of an address in it: "रास्ता न मिले तो पूछ लेना", "घंटी मार दीजिए, मैं नीचे आ जाऊँगी"
# Words that say nothing about where a home is. Any other word that finds no field goes to a person
NOTHING = FILLER | NOT | SORRY | JOINS | CHAT_WORDS | word_set(
    "हम घर मकान नंबर number एरिया area इलाका इलाके शहर सिटी city राज्य स्टेट state पिन कोड पिनकोड pin code pincode पहचान नाम रहना रहने रहेगा रहेगी कहते बोलते बोलते बुलाते पूरा पूरी पुरा सुनो सुनना सुन देखो देखिएगा समझ समझे समझिए समझो गए गई गया "
    "जाता जाती जाते पहुँच पहुँचकर आकर मैंने हमने मुझे हमें आप आपको आपका आपके आपने इसका इसके इसमें उसका उसके उसमें अपना अपनी अपने कृपया प्लीज़ please जरा ज़रा थोड़ा एक्चुअली actually basically वैसे यानी यानि मतलब जैसे कि क्योंकि इसलिए "
    "लोग लोगों इसी उसी पते भेजना भेजो भिजवा आराम आसान जाएगा जाएगी जाएँगे सबको ढूँढना ढूँढ सुबह शाम दोपहर दिन रात बजे समय टाइम time आया आई कोई कुछ दिक्कत परेशानी बोलना कहना लिफ्ट थैंक यू क्या क्यों अब तक जब तब अगर बजा दें यहीं वहीं इधर उधर हमेशा रोज़ "
    "मिल मिलेगा मिलेगी मिलूँगी मिलूँगा दिख दिखेगा दिखेगी पार्सल सामान ऑर्डर order कृपा करके करना करेंगे करें कॉल फ़ोन call phone सके हाल काफ़ी बहुत बढ़िया good fine great sure problem no issue find easy it come came see will help "
    "इतना ही यही वही हाँजी जी ओके okay right correct so well just hello hi hey um uh हम्म हूँ अं उम ठीक सही बिल्कुल दरअसल असल दे देती देता बताऊँ बताओ बताइए बताना बोलो बोलती बोलता बोलूँ लिखना लिखवा लिखवाती लिखाती लिखाता चाहिए चाहती चाहता सकते सकती सकता हो होता होती "
    "that's this that here there we us you your have has can will would for to all i'm it's stay staying live living write note down take kindly मेडम जनाब साहब यार दीदी अंकल आंटी फैमिली परिवार साथ")
NAME_LIKE = word_set("आराम सुबह शाम दिन स्टेट सिटी state city शहर राज्य पूरा पूरी साहब दीदी अंकल आंटी बस पहचान नमस्ते धन्यवाद शुक्रिया आज कल सब मदद इतना परिवार मंदिर अपना अपने साथ जनाब")  # "नमस्ते सोसाइटी": next to a name they may belong to it
DRIVER_TALK = word_set("रास्ता घंटी बेल bell बजा बजाना मार दीजिए दे देना दो लेना लूँगी लूँगा लो मिले आ आऊँगी आऊँगा जाऊँगी जाऊँगा जाना आना नीचे बाहर पार्सल parcel सामान डिलीवरी delivery मैं खुद समझा दूँगी दूँगा बता पूछ ढूँढने दिक्कत होगी परेशानी थोड़ी "
                       "भेज भेजिए भेजिएगा जल्दी आज कल इतना इतनी सब धन्यवाद शुक्रिया थैंक्स thanks thank you नमस्ते नमस्कार हेलो hello hi तकलीफ हुई आपको आपका बहुत मदद सॉरी sorry माफ़ कीजिएगा बस ठीक")


def call_talk(t: Tokens) -> set[int]:
    """The words of a turn that only ask for a call, or say when or whom not to call."""
    text = " ".join(t.key)
    found: set[int] = set()
    talk = lambda i: t.key[i] in CALL_TALK or is_number(t.key[i]) and i + 1 < len(t) and t.key[i + 1] in word_set("बजे मिनट घंटे pm am minutes") or \
        t.key[i] in NUMBER_WORD and i > 0 and t.key[i - 1] in word_set("इस इसी उस उसी दूसरे दूसरा नए मेरे this my that other")
    for i, k in enumerate(t.key):
        if k not in CALL or i in found or SHOP_RE.match(" ".join(t.key[i:i + 5])):
            continue
        a, b = i, i + 1
        while b < len(t) and not is_mark(t.key[b]) and (talk(b) or t.key[b] in AT_THE_DOOR):
            b += 1
        while a and not is_mark(t.key[a - 1]) and talk(a - 1):
            a -= 1
            came = next((j for j in range(a, i) if re.match(r"(?:आक|आके|आने|पहुच|coming|reach)", t.key[j])), None)
            if a and t.key[a - 1] in AT_THE_DOOR and came is not None and came - a <= 2:
                a -= 1  # "गेट पर आकर फोन करना"
        while a < i and t.key[a] in word_set("में पर पे के की का है"):  # these belong to the address before them
            a += 1
        if set(t.key[a:b]) & (CALL_ACT | NOT):
            found |= set(range(a, b))
    if found:  # the rest of the wish between other commas: "गार्ड को फोन मत करना, मुझे करना"
        start = 0
        for end in [i for i, k in enumerate(t.key) if k in {",", "।", ";", ".", "?"}] + [len(t)]:
            part = range(start, end)
            if part and not set(part) & found and all(talk(i) or is_mark(t.key[i]) for i in part) and {t.key[i] for i in part} & (CALL_ACT | word_set("रात सुबह शाम दोपहर बजे night morning पहुँचकर आकर")):
                found |= set(part)
            start = end + 1
    return found


def driver_talk(t: Tokens) -> set[int]:
    """Whole parts between commas that hold only words for the driver, greetings and thanks."""
    found, start = set(), 0
    for end in [i for i, k in enumerate(t.key) if k in {",", "।", ";", ".", "?", "!"}] + [len(t)]:
        part = [i for i in range(start, end) if not is_mark(t.key[i])]
        if part and {t.key[i] for i in part} - AT_THE_DOOR - FILLER - NOT - word_set("नीचे बाहर रास्ता मुझे तो खुद दो") and all(t.key[i] in DRIVER_TALK | FILLER | NOT | word_set("मुझे तो") for i in part):
            found |= set(part)
        start = end + 1
    return found


# The words say that this is not, or perhaps not, where the customer lives now
MOVED_RE = re.compile(r"(?<!\S)(?:पहले)(?: \S+){0,6}? (?:रहत|रहने|रहा करत)\S*(?: (?:थ|नहि))?|(?<!\S)नहि रह\S*|रहत\S* (?:थि|था|थे|नहि)(?!\S)|(?:शिफ्ट|shift\S*|moved|move हो|घर बदल|मकान बदल|पता बदल|नाम बदल|बदल ग\S*|छोड दिया|छोड चु\S*|बेच दिया|टुट ग\S*|गिर ग\S*)(?!\S)"
                      r"|(?:पुराना|पुराने|old|previous) (?:पता|घर|address)|(?:don't|dont|no longer|not) (?:live|stay)|used to (?:live|stay)|(?:आफिस|office|दुकान|मायके|ससुराल|दोस्त|भाइ|बहन|किसि और)(?: \S+){0,2} (?:का|कि) (?:पता|address)")
UNSURE_RE = re.compile(r"(?<!\S)(?:शायद|पक्का नहि|याद नहि|पता नहि|मालुम नहि|कफर्म नहि|sure नहि|ठिक से नहि|not sure|maybe|perhaps|i think|i guess|don't remember|लगता है|अदाज\S*|या फिर|या तो|या|or|either)(?!\S)|(?:आर्डर|order|मगाया|मगवाया)(?: \S+){0,4} (?:नहि|not)|(?:किया|मगाया|मगवाया) (?:हि )?नहि")


PERSON_RE = re.compile(rf"(?<!\S)(?:इसान|इन्सान|आदमि|कस्टमर केयर|एजेट|मैनेजर|अधिकारि|human|person|agent|manager|customer care|executive|स्टाफ) (?:\S+ ){{0,3}}?(?:बात|चाहिए|दिजिए|जोड|मिला|कनेक्ट|ट्रासफर|दे दो)"
                       r"|(?:talk|speak|connect)(?: \S+){0,3} (?:human|person|agent|manager|executive|someone)|(?:मशिन|रोबोट|machine|robot) से (?:बात )?नहि")
WHO_RE = re.compile(any_of("कौन|आप कौन|who is this|who are you|who's this|कहाँ से|किस कंपनी|मशीन हो|रोबोट हो|रोबोट है|robot|क्या आप एआई|रिकॉर्डिंग है"))
SECRET_QUESTION_RE = re.compile(any_of("पार्सल में क्या|क्या सामान|कौन सा सामान|क्या ऑर्डर|कौन सा ऑर्डर|कितने का|कितने पैसे|कितना पैसा|कीमत|प्राइस|price|which order|what order|what is in|what's in|"
                                       "कौन सा पता|क्या पता है आपके|आपके पास क्या पता|पुराना पता|which address|what address|पता बताइए आप|आप बताइए पता"))

POLITE = ["जी", "नमस्ते", "नमस्कार", "हेलो", "हैलो", "hello", "hi", "धन्यवाद", "शुक्रिया", "थैंक यू", "thank you", "thanks", "मैडम", "सर", "madam", "sir", "please"]
IT_IS_ME = ["हाँ", "यस", "बिल्कुल", "मैं ही हूँ", "मैं हूँ", "मैं ही", "मैं", "हूँ", "ही हूँ", "बोल रही हूँ", "बोल रहा हूँ", "बोल रहे हैं", "हम ही", "बोल रही", "बोल रहा", "speaking", "स्पीकिंग", "बात कर रही हूँ", "बात कर रहा हूँ", "i am", "this is", "it's me",
            "that's me", "सही है", "ठीक है", "बोलिए", "बताइए", "कहिए", "बोलो", "बताओ", "बोल", "हो रही है", "tell me", "go ahead", "ही", "तो", "यही", "आप", "कीजिए", "भाई", "भैया"]
_END = r"(?= |$)"
WRONG_CHAT = word_set("को कर रहे रही रहा हो है हैं यह ये तो अरे भाई भैया जी सर मैडम हाँ नहीं यार आपने आप लगाया लगा लग गया मिलाया सॉरी sorry it's its this is a the you have have got i think एक मिनट बोला ना दिया किया bhai bhaiya hai yeh ye है। शायद जनाब बहन साहब")


def who_is_it(text: str, names: list[str], first: bool) -> str:
    """The answer to "am I speaking to Meera Sharma?": yes, wrong_number, someone_else or unclear. After that question
    (first=False) only plain signs count, because "गलत नंबर" may then mean a flat number."""
    words = said(text)
    name = any_of("|".join(names))
    relative, wrong = any_of(RELATIVE), any_of("रॉन्ग नंबर|रॉन्ग नम्बर|wrong number|गलत नंबर|नंबर गलत|गलत जगह|wrong person|गलत फोन|गलत कॉल|गलत आदमी|गलत इंसान|गलत बंदे|गलत लोग")
    if first and re.search(rf"(?<!\S){wrong}{_END}", words) or re.search(rf"(?:कोइ|कोई|koi) {name}(?: \S+)? (?:नहि|नाम)|{name}(?: \S+){{0,3}} (?:नबर|फोन) नहि|no (?:one |body )?(?:called |named )?{name}|{wrong} (?:लगा|मिला|डायल|लग)|इस नाम का कोइ|किसि {name} को नहि|{name}(?: जि)? नाम (?:का|कि|के)(?: \S+){{0,3}} नहि|कोइ {name}(?: जि)? नाम", words):
        return "wrong_number"
    # On its own, "गलत नंबर है भाई" is about the phone number at any point. "फ्लैट नंबर गलत है" has another word in it
    alone = lambda part: re.search(rf"(?<!\S){wrong}{_END}", part) and not set(part.split()) - WRONG_CHAT - set(said("आदमी इंसान बंदे लोग रॉन्ग नंबर गलत जगह wrong person फोन कॉल").split())
    about_flat = set(words.split()) & (FLAT | STREET | SECTOR | FLOOR | WING | {PIN_WORD}) or any(run.digits != "1" for run in number_runs(Tokens(text)))  # "एक मिनट" is no number
    if alone(words) or not about_flat and any(alone(said(part)) for part in re.split(r"[,।;.!?]", text)):
        return "wrong_number"
    if re.search(rf"किसि {name}(?: जि)? (?:का|के|कि) (?:पास )?(?:था|थि|था|हो|हुआ|नबर)|(?:किसि और|दुसरे) को (?:ढुढ|फोन|काल|चाह)", words):
        return "wrong_number"
    if re.search(rf"{name}(?: जि)? (?:तो )?(?:यहा )?नहि रह|(?:किसि और|दुसरे|किसि दुसरे) (?:का|कि) (?:नबर|फोन)|(?:यह|ये) (?:\S+ )?{name}(?: जि)? का (?:नबर|फोन) नहि", words):
        return "wrong_number"
    if re.search(rf"मै (?:तो )?{name}(?: जि)? नहि|{name}(?: जि)? नहि (?:हु|बोल)|(?:i'm|i am|this is) not {name}|मै (?:\S+ )?नहि हु$|(?<!\S)not {name}", words):
        return "wrong_number" if first else "someone_else"
    whose = rf"(?:उनका|उनकि|उनके|उसका|उसकि|उसके|her|his|{name}(?: जि)? (?:का|कि|के))"
    if re.search(rf"(?<!\S){whose} (?:\S+ )?{relative}{_END}|मै {relative} (?:बोल|हु)|(?<!\S){relative} (?:बोल रह|हु|speaking)|(?:वो|वह|she|he)(?:'s)? (?:is )?(?:my|मेरि|मेरे|मेरा) |(?:she's|he's|she|he)(?: is)? (?:not|out|at|sleeping)|"
                 rf"(?:{name}(?: जि)?|वो|वह|{relative}) (?:(?:तो|अभि|इस|समय) )*(?:घर|बाहर|बाज़ार|बाजार|आफिस|सो रह|नहा|अस्पताल|नहि है|अभि नहि)|{name} (?:has |is )?(?:gone|not|out|sleeping)", words):
        return "someone_else"
    if re.search(rf"{name}(?: जि)? (?:तो )?(?:मेरि|मेरा|मेरे|हमारि|हमारे) (?:\S+ )?{relative}", words):
        return "someone_else"
    if not first:
        return ""
    if re.search(any_of("उनका|उनकी|उनके|उनको|उन्हें|उनसे"), words):
        return "someone_else"
    if "?" in text or WHO_RE.search(words):
        return "unclear"
    if re.fullmatch(r"(?:(?:जि|हेलो|हैलो|सारि|sorry) )*(?:(?:नहि|ना|न|नो) ?)+(?:(?:जि|मै नहि हु|है) ?)*", words):
        return "wrong_number"
    me = [*IT_IS_ME, *names]
    if made_of(words, [*me, *POLITE]) and re.search(rf"(?<!\S)(?:{any_of('हाँ|यस|मैं|बोल रही|बोल रहा|हम ही|speaking|स्पीकिंग|it is me|this is|it' + chr(39) + 's me|बिल्कुल|बात कर रही हूँ|सही है')}|{name}){_END}", words):
        return "yes"
    return "unclear"


# The read-back needs an answer made only of these, with at least one clear word. "हाँ, पर ..." has a word left over
YES_CORE = ["हाँ", "यस", "ओके", "ठीक है", "ठीक", "सही है", "सही", "बिल्कुल", "यही है", "यही पता है", "करेक्ट", "correct", "right", "perfect", "परफेक्ट", "that's right", "that's correct", "that is correct", "it's correct", "it is correct", "सही बताया", "सही बोला", "सही पता", "कोई गलती नहीं", "कोई गलती नहीं है"]
YES_MORE = ["जी", "एकदम", "पूरा", "पूरी तरह", "सब", "सब कुछ", "यह", "ये", "वो", "पता", "पता है", "यह पता", "मेरा पता", "आपने", "है", "all", "is", "everything", "address", "the address", "इसी पते पर", "यहीं", "भेज दीजिए", "भेज दो", "भेज दीजिएगा", "भिजवा दीजिए", *POLITE]


def clear_yes(text: str) -> bool:
    words = said(text)
    if words.split()[:1] == ["हेलो"] or words.split()[:1] == ["hello"]:
        return False  # "हेलो, हाँ?" may only mean "can you hear me?"
    return "?" not in text and made_of(words, YES_CORE + YES_MORE) and any(f" {said(p)} " in f" {words} " for p in YES_CORE)


# ---------------------------------------------------------------------------
# The files: what the bot says, and whom it phones
# ---------------------------------------------------------------------------
def load_json(path: Path) -> dict:
    try:
        data = json.loads(path.read_text(encoding="utf-8-sig"))  # utf-8-sig also reads files that Notepad saved with a BOM
    except UnicodeDecodeError:
        raise ValueError(f"{path.name} is not saved as UTF-8. In your editor choose Save As, then the encoding UTF-8.") from None
    except json.JSONDecodeError as err:
        raise ValueError(f"{path.name} is not valid JSON: {err}") from None
    if not isinstance(data, dict):
        raise ValueError(f"{path.name} must start with {{ and hold named fields, like the sample.")
    return data


SENTENCES = {  # every sentence, and the words in curly brackets it may use
    "greeting": ("company", "name"), "who_again": ("name",), "reason": (), "ask_address": (), "ask_house": (), "ask_area": (), "ask_landmark": (), "ask_position": ("place",),
    "ask_city_pin": (), "ask_city": (), "ask_state": (), "ask_pin": (), "read_back": ("address",), "again": (), "pin_again": (), "pin_mismatch": (), "yes_or_no": (),
    "what_to_change": (), "no_secrets": (), "who_we_are": ("company",), "cannot_say": (), "confirmed": (), "needs_person": (), "do_not_call": (), "wrong_number": (),
    "someone_else": (), "call_later": ()}
AI_RE = re.compile(r"(?<![\w\u0900-\u0963])(?:एआई|ए\.? ?आई|A\.?I\.?|artificial intelligence)(?![\w\u0900-\u0963])", re.I)
FORBIDDEN_RE = re.compile(r"ओटीपी|OTP|पासवर्ड|कार्ड|यूपीआई|UPI|पैसे|भुगतान|payment", re.I)


def load_script(path: Path) -> dict:
    script = load_json(path)
    if not isinstance(script["say"], dict):
        raise ValueError(f"say in {path.name} must be a group in curly brackets {{ }}, like the sample.")
    for where, name in [(script, "company"), (script, "voice"), *((script["say"], s) for s in SENTENCES)]:
        if not isinstance(where[name], str) or not where[name].strip():
            raise ValueError(f"{name} in {path.name} is empty or is not text in quotes. The customer would hear nothing.")
    if not isinstance(script["listen_for"], list) or not all(isinstance(w, str) for w in script["listen_for"]):
        raise ValueError(f"listen_for in {path.name} must be a list of words in square brackets [ ].")
    check_voice(script["voice"], path.name)
    for name, allowed in SENTENCES.items():
        text = script["say"][name]
        check_tags(text)
        if set(re.findall(r"\{(\w*)\}", text)) != set(allowed) or re.search(r"[{}]", re.sub(r"\{\w+\}", "", text)):
            raise ValueError(f"The '{name}' sentence in {path.name} must use exactly these words in curly brackets: "
                             f"{', '.join('{' + a + '}' for a in allowed) or 'none'}.")
        for sentence in re.split("[।?!]", text):  # "never tell me your OTP" is fine, "tell me your OTP" is not
            if FORBIDDEN_RE.search(sentence) and not re.search(r"नहीं|मत|\bnot\b|\bnever\b", sentence):
                raise ValueError(f"The '{name}' sentence in {path.name} seems to ask for an OTP, a card or money: {sentence.strip()!r}. This call must never do that.")
    first = " ".join(re.split("[।?!]", script["say"]["greeting"])[:2])
    if not AI_RE.search(first) or re.search(r"एआई नहीं|not an? AI", first):
        raise ValueError(f"The greeting in {path.name} must say in its first or second sentence that the caller is an AI, for example: मैं एक एआई असिस्टेंट हूँ, इंसान नहीं।")
    if not FORBIDDEN_RE.search(script["say"]["reason"]):
        raise ValueError(f"The reason sentence in {path.name} must say that the call never asks for an OTP, money or card details.")
    return script


ALLOWED_IN_DELIVERY = {"id", "name", "name_in_english", "phone"}


def load_deliveries(path: Path, only: str = "") -> list[dict]:
    deliveries = load_json(path)["deliveries"]
    if not isinstance(deliveries, list) or not deliveries or not all(isinstance(d, dict) for d in deliveries):
        raise ValueError(f"deliveries in {path.name} must be a list with at least one delivery, like the sample.")
    for d in deliveries:
        for field in ("id", "name", "phone"):
            if not str(d[field]).strip():
                raise ValueError(f"{field} is empty for a delivery in {path.name}.")
            d[field] = str(d[field]).strip()
        if not re.fullmatch(r"[A-Za-z0-9_]+", d["id"]):
            raise ValueError(f"Delivery id '{d['id']}' must be letters, numbers and _ only.")
        if extra := sorted(set(d) - ALLOWED_IN_DELIVERY):  # what the program doesn't know, it can't give away
            raise ValueError(f"Take {', '.join(extra)} out of {path.name}. This call may only know the id, the name and the phone number, so it can't give away anything else.")
    ids = [d["id"].lower() for d in deliveries]
    if len(set(ids)) != len(ids):  # Windows and Mac see D1.wav and d1.wav as one file
        raise ValueError(f"Two deliveries in {path.name} have the same id. Give each its own.")
    if only and only.lower() not in ids:
        raise ValueError(f"No delivery '{only}' in {path.name}. Choose one of: {', '.join(d['id'] for d in deliveries)}.")
    return [d for d in deliveries if not only or d["id"].lower() == only.lower()]


def load_customers(path: Path) -> dict[str, dict]:
    customers = load_json(path)["customers"]
    if not isinstance(customers, list) or not all(isinstance(c, dict) for c in customers):
        raise ValueError(f"customers in {path.name} must be a list, like the sample.")
    for c in customers:
        check_voice(c["voice"], f"customer {c['id']}")
        if not isinstance(c["turns"], list) or not c["turns"] or not all(isinstance(x, str) and x.strip() for x in c["turns"]):
            raise ValueError(f"turns of customer {c['id']} must be a list of sentences in quotes, with at least one.")
        for text in c["turns"]:
            check_tags(text)
    return {str(c["id"]): c for c in customers}


# ---------------------------------------------------------------------------
# One call: what is known so far, what to say next. No AI model and no network in here
# ---------------------------------------------------------------------------
FIELDS = ("flat", "floor", "wing", "building", "street", "sector", "area", "landmark", "city", "state", "pin_code")
FROM_EVON = ("flat", "building", "street", "area", "city", "state")
MISSES = 2  # unclear answers to one question before a person takes over
CORRECTIONS = 4  # rounds of corrections before a person takes over
AREA_ENDS = word_set("नगर विहार कुंज एन्क्लेव एनक्लेव कॉलोनी लेआउट गार्डन बाग गंज पेठ nagar vihar kunj enclave colony layout")
VILLAGE = word_set("गाँव ग्राम village पोस्ट ज़िला district तहसील तालुका थाना")
CHAT = word_set("सब सही ठीक बस बाकी गलत बदल बदलो बदलिए दीजिए दो होना चाहिए चेंज change wrong कृपया प्लीज़ please अब और कुछ नहीं आखिरी वो जगह लिखा लिखना लेकिन पर मगर एक मिनट रुको रुकिए only just बोला मैंने था")  # said around a correction
WAY = word_set("गली बिल्डिंग इमारत घर मकान सड़क रोड लेन सोसाइटी दुकान")
NO_LANDMARK_RE = re.compile(rf"^(?:जि |हा |अरे )*(?:नहि )?(?:(?:ऐसा|ऐसि|यहा|पास|मे|तो|खास|एसि|एसा|वहा) )*(?:कोइ|कुछ)(?: \S+){{0,4}} नहि(?: है)?$|^(?:no|there is no|there isn't any)(?: \S+)? (?:लैडमार्क|landmark)|^(?:लैडमार्क|landmark) (?:\S+ )?नहि(?: है)?$")
DONT_KNOW_RE = re.compile(r"^(?:जि )?पता नहि(?: है)?$")  # "I don't know", not "the address is wrong"
NO_NUMBER_RE = re.compile(r"(?:नबर|number)(?: \S+){0,2} नहि|(?:कोइ|कुछ) (?:नबर|number)? ?नहि|^नहि(?: है)?$")
NAMED_FIELDS = {"flat": "फ्लैट मकान प्लॉट", "floor": "मंज़िल माला फ्लोर", "wing": "विंग ब्लॉक टावर", "building": "बिल्डिंग सोसाइटी सोसायटी अपार्टमेंट building", "street": "गली रोड लेन क्रॉस सड़क street",
                "sector": "सेक्टर फेज", "area": "एरिया इलाका मोहल्ला area", "city": "शहर सिटी city", "state": "राज्य स्टेट state", "pin_code": "पिन"}
NAMED_FIELDS = {field: word_set(words) for field, words in NAMED_FIELDS.items()}


def place_of(text: str) -> set[str]:
    """The words of a landmark without the place word: 'मंदिर के पीछे' -> {मंदिर}."""
    t = Tokens(text)
    skip = {i for _, a, b in find_positions(t) for i in range(a, b)}
    return {k for i, k in enumerate(t.key) if i not in skip and k not in FILLER | NUMBER_WORD and not is_mark(k)}


class AddressCall:
    def __init__(self, script: dict, delivery: dict):
        self.say, self.company = script["say"], script["company"]
        self.name = delivery["name"]
        full = [delivery["name"], *([delivery["name_in_english"]] if delivery.get("name_in_english") else [])]
        self.names = [n for name in full for n in (name, name.split()[0])]
        self.fields: dict[str, list[dict]] = {}  # field -> pieces, each with the words it came from
        self.notes: list[str] = []  # things a person must see
        self.other: list[str] = []  # words said that found no field
        self.turns: list[str] = []  # what the customer said, with secrets hidden
        self.asked, self.stage, self.misses, self.rounds, self.mismatches, self.questions = "who", "who", 0, 0, 0, 0
        self.status, self.pin_check, self.no_landmark, self.no_number = "", "", False, False
        self.changing = False  # the last question was "what should I change?"
        self.guard, self.safe, self.late = Guard(), "", False
        self.said: list[str] = []  # every answer that should have ended up in a field or in self.other
        self.placed: list[str] = []  # every value that was ever in a field, and what the customer ruled out
        self.earlier: dict | None = None  # how the call stood before the last turn

    # --- what to say ---
    def greeting(self) -> str:
        return self.say["greeting"].format(company=self.company, name=self.name)

    def value(self, field: str) -> str:
        return ", ".join(p["value"] for p in self.fields.get(field, []))

    def next_question(self) -> str:
        have = {f for f in FIELDS if self.fields.get(f)}
        if not have - {"city", "state", "pin_code", "landmark"}:
            return "ask_address"
        if not have & {"flat", "building"} and not self.no_number:
            return "ask_house"
        if not have & {"street", "area", "sector"}:
            return "ask_area"
        if "landmark" not in have and not self.no_landmark:
            return "ask_landmark"
        if any(not p["position"] for p in self.fields.get("landmark", [])):
            return "ask_position"
        if "city" not in have:
            return "ask_city" if "pin_code" in have else "ask_city_pin"
        if "pin_code" not in have:
            return "ask_pin"
        if pin_fits(self.value("pin_code"), self.value("city"), self.value("state"))[0] is None and "state" not in have:
            return "ask_state"
        return "confirm"

    def ask(self) -> str:
        """The sentence for the question that is open now."""
        if self.asked == "who":
            return self.say["who_again"].format(name=self.name)
        if self.asked == "confirm":
            return self.read_back()
        if self.asked == "ask_position":
            piece = next(p for p in self.fields["landmark"] if not p["position"])
            return self.say["ask_position"].format(place=speakable(piece["value"]))
        return self.say[self.asked]

    def next_line(self, before: str = "") -> str:
        asked = self.next_question()
        if asked == "confirm":
            fits, self.pin_check = pin_fits(self.value("pin_code"), self.value("city"), self.value("state"))
            if fits is False:
                self.mismatches += 1
                if self.mismatches > 1:  # asked twice: nothing is corrected, a person sees both
                    self.notes.append(self.pin_check)
                    return self.finish("needs_person")
                self.asked, self.stage, self.misses = "ask_city_pin", "address", 0
                return self.say["pin_mismatch"]
        self.misses = self.misses if asked == self.asked else 0
        self.asked, self.stage = asked, "confirm" if asked == "confirm" else "address"
        return f"{before} {self.ask()}".strip()

    def read_back(self) -> str:
        self.changing, parts = False, []
        for field in ("flat", "floor", "wing", "building", "street", "sector", "area", "landmark", "city", "state"):
            value = speakable(self.value(field))
            if not value:
                continue
            bare = field == "flat" and re.fullmatch(r"[\d/A-Za-z-]+", self.value(field))
            parts.append(f"मकान या फ्लैट नंबर {value}" if bare else value)
        return self.say["read_back"].format(address=f"{', '.join(parts)}। पिन कोड {digit_words(self.value('pin_code'))}")

    def finish(self, status: str) -> str:
        self.stage, self.status = "done", status
        return self.say[status]

    def miss(self, line: str, why: str = "") -> str:
        self.misses += 1
        if self.misses >= MISSES:
            question = {"who": "Are you the customer?", "confirm": "Is this address right?"}.get(self.asked, self.asked.replace("ask_", "").replace("_", " and "))
            self.notes.append(f"Two unclear answers to: {question}")
            return self.finish("needs_person")
        if self.asked == "confirm":
            self.changing = line == "what_to_change"
            return self.say[line]
        return f"{self.say[line]} {self.ask()}".strip()

    # --- what was said ---
    def hear(self, text: str, take_notes) -> str:
        """One customer turn. take_notes(question, words) asks Evon which words belong to which field. Returns the line to say.
        Secrets are hidden first, so Evon, the screen and the files only get self.safe."""
        kind = "who" if self.asked == "who" else "confirm" if self.asked == "confirm" else "pin" if "pin" in self.asked else "address"
        self.safe, hid, self.late = self.guard.hide(text, kind, self.changing)
        if self.late and self.earlier:  # "4821", then "यह मेरा ओटीपी है": undo what the turn before changed
            for name, value in self.earlier.items():
                setattr(self, name, value)
            self.turns.append(HIDDEN)
        self.spots: set[int] = set()  # where the names of this turn stand
        self.earlier = {name: json.loads(json.dumps(getattr(self, name))) for name in
                        ("fields", "notes", "other", "said", "placed", "turns", "asked", "stage", "misses", "rounds", "mismatches", "changing", "pin_check", "no_landmark", "no_number")}
        text = self.safe
        self.turns.append(text)
        wish = call_wish(text)
        if wish == "stop":
            return self.finish("do_not_call")
        who = who_is_it(text, self.names, first=self.asked == "who")
        if who in ("wrong_number", "someone_else"):
            if who == "someone_else" or self.asked != "who":
                self.notes.append("Someone else answered" if who == "someone_else" else "They said this is a wrong number after saying yes")
            return self.finish(who)
        if hid or self.late:
            return self.miss("pin_again" if hid == "pin" else "no_secrets")
        if wish == "limit":
            self.notes.append(f"About calls: {text}")
        t = Tokens(text)
        if talk := call_talk(t):  # the wish goes to also_said, and the rest of the turn is the answer
            self.other.append(" ".join(t.slice(i, i + 1) for i in sorted(talk)))
            text = "".join("" if i in talk else text[t.at[i][0]:t.at[i + 1][0] if i + 1 < len(t) else len(text)] for i in range(len(t))).strip(" ,;")
        only_wish = bool(talk) and not {k for k in words_of(text)} - FILLER
        words = said(self.safe)
        if PERSON_RE.search(words):
            self.notes.append("Asked for a person")
            return self.finish("needs_person")
        address = [k for k in words_of(text) if k not in SMALL | CALL_TALK | CHAT | DRIVER_TALK | word_set("मीटिंग meeting busy बिज़ी व्यस्त गाड़ी चला ड्राइव driving")]
        if (LATER_RE.search(words) or BUSY_RE.search(words)) and not number_runs(Tokens(text)) and len(address) < 2:
            return self.finish("call_later")
        if only_wish and self.asked != "who" and self.questions < 3:  # "हाँ, फोन कर लेना" is no answer and no miss either
            self.questions += 1
            return self.ask()
        words = said(text)
        if (asks_who := WHO_RE.search(words)) or SECRET_QUESTION_RE.search(words):
            self.questions += 1
            if self.questions <= 2 and not fixed_parts(Tokens(text)):
                return f"{self.say['who_we_are'].format(company=self.company) if asks_who else self.say['cannot_say']} {self.ask()}"
        if self.asked == "who":
            return self.next_line(self.say["reason"]) if who == "yes" else self.miss("again")
        if self.asked not in ("who", "confirm") and clear_yes(text):
            return self.miss("again")  # "हाँ, सही है" is no address, whatever Evon makes of it
        if self.asked == "confirm" and self.changing and clear_yes(text):
            return self.miss("yes_or_no")  # a yes to "what should I change?" is no yes to the address
        if self.asked == "confirm" and clear_yes(text):
            if lost := self.lost():
                self.notes.append(f"Said, but in no field: {' '.join(lost)}")
            if pin_fits(self.value("pin_code"), self.value("city"), self.value("state"))[0] is None:
                self.notes.append(self.pin_check)
            return self.finish("needs_person" if self.notes else "confirmed")
        if self.asked == "confirm" and not self.changing and set(words.split()) & NOT and not set(words.split()) - NOT - word_set("जी यह ये पता सही ठीक है गलत no") and not DONT_KNOW_RE.search(words):
            self.rounds, self.changing = self.rounds + 1, True  # a plain no is a clear answer
            return self.say["what_to_change"]
        return self.note(text, take_notes)

    def note(self, original: str, take_notes) -> str:
        """Put the words of one turn into fields. Evon only suggests. A value counts if the customer said it, in those words."""
        confirming, asked = self.asked == "confirm", self.asked
        text, swaps = settle(original)
        self.said.append(original)
        if not swaps and not DONT_KNOW_RE.search(said(original)) and (MOVED_RE.search(said(original)) or UNSURE_RE.search(said(original))):
            self.notes.append(f"Perhaps not the right address: {original}")
        self.placed += [before for _, before, _ in swaps]
        t = Tokens(text)
        parts = fixed_parts(t)
        taken = {i for _, _, a, b in parts for i in range(a, b)}
        pin, pin_at, bad_pin = find_pin(t, taken)
        self.placed += [t.slice(i, i + 1) for i in pin_at]  # a clear PIN code is a field, and any other is asked again
        new: dict[str, list[dict]] = {}
        refused, self.in_landmark = False, set()  # refused: a value was named and ruled out, with nothing in its place

        def add(field: str, kind: str, value: str, position: str = "") -> None:
            piece = {"value": value, "kind": kind, "words": original}
            if field == "landmark":
                piece["position"] = position
            new.setdefault(field, []).append(piece)

        answered: set[int] = set()
        instead = None
        if asked == "ask_position" and not swaps:  # "पीछे" is a whole answer here
            found = {name for name, _, _ in find_positions(t)}
            places = find_positions(t)
            piece = next(p for p in self.fields["landmark"] if not p["position"])
            in_place = {i for _, a, b in places for i in range(a, b)}
            others = {i for i, k in enumerate(t.key) if i not in in_place | taken | pin_at and not is_mark(k) and k not in place_of(piece["value"]) | FILLER | word_set("ठीक बिल्कुल एकदम उसके इसके उस इस घर मकान मेरा हमारा just right exactly")}
            # "स्टेट बैंक के पीछे" names another place. It is noted as it was said, and the bot asks about the first one again
            if len(found) == 1 and not set(t.key) & NOT and not others - set(range(places[0][2], len(t))):
                piece.update(value=f"{piece['value']} के {t.slice(places[0][1], places[0][2])}", position=places[0][0], words=f"{piece['words']} / {original}")
                here = {i for i, k in enumerate(t.key) if i not in others | taken | pin_at}
                self.placed.append(" ".join(t.slice(i, i + 1) for i in sorted(here)))
                if not others and not taken and not pin_at:
                    return self.next_line()
                answered = here  # "मंदिर के पीछे वाली गली नंबर 4 में": the lane is noted too
            elif found and others and set(t.key) & NOT and not ruled_out(t, places[-1][2]):  # "नहीं, स्टेट बैंक के पीछे" gives another place instead
                instead = piece
        if asked == "ask_landmark" and NO_LANDMARK_RE.search(" ".join(k for k in t.key if not is_mark(k))):
            self.no_landmark = True
            self.placed.append(original)
            return self.next_line()
        if asked == "ask_house" and NO_NUMBER_RE.search(said(text)) and not number_runs(t):
            self.no_number = True
            self.placed.append(original)
            self.notes.append("The customer said there is no house number")
            return self.next_line()

        rest = [i for i, k in enumerate(t.key) if i not in taken | pin_at | answered | driver_talk(t) and k not in SMALL | NOT | SORRY | (CHAT if confirming else set()) and not is_mark(k)]
        only_places = {i for _, a, b in find_positions(t) for i in range(a, b)}
        used = taken | pin_at | answered
        places = STATE_OF.keys() | CITY_STATES.keys()
        known = {i for a in range(len(t)) for b in range(a + 1, min(a + 5, len(t)) + 1) if " ".join(t.key[a:b]) in places for i in range(a, b)}
        args: dict = {}
        if rest and not set(rest) <= only_places and not (not confirming and set(rest) <= known) and not (confirming and swaps and set(rest) <= only_places):
            hide_pin = "".join(text[a:b] if i not in pin_at else "[PIN]" if i == min(pin_at) else "" for i, (a, b) in
                               ((i, (t.at[i][0], t.at[i + 1][0] if i + 1 < len(t) else len(text))) for i in range(len(t))))
            args = take_notes(self.ask() if asked != "confirm" else "क्या यह पता सही है?", hide_pin)
        elif rest and set(rest) <= known:
            args = self.known_places(t, rest)
        # Landmarks first: "गली नंबर 5 के सामने" is a landmark, not a street
        suggested = args.get("landmarks")
        for value in suggested if isinstance(suggested, list) else [suggested] if isinstance(suggested, str) else []:
            if not answered or not (spot := self.find(t, str(value))) or not set(range(*spot)) & answered:
                refused |= self.landmark(t, str(value), parts, used, add)
        for field, kind, a, b in parts:
            if (field, kind, a, b) in self.in_landmark:
                continue
            if ruled_out(t, b):
                refused = True
                self.placed.append(t.slice(a, b))
            else:
                add(field, kind, t.slice(a, b))
        self.twice(t, [p for p in parts if p not in self.in_landmark])
        self.villages(t, used, add)
        city, area = args.get("city"), str(args.get("area") or "")
        if said(area) in CITY_STATES and (not city or said(str(city)) == said(area) or not self.find(t, str(city))):
            args = args | {"city": area, "area": ""}  # Evon sometimes files Delhi as an area
        name = words_of(str(args.get("building") or ""))
        if name and name[-1] in AREA_ENDS and not confirming and not any(str(args.get(f) or "").strip() for f in ("area", "street")) and not self.value("area"):
            args = args | {"building": "", "area": args["building"]}  # "A-45, लाजपत नगर": Evon may call the area a building
        for field in FROM_EVON:
            if isinstance(args.get(field), (str, int)) and str(args[field]).strip():
                refused |= self.place(t, field, str(args[field]), used, add)
        if not confirming and not swaps:
            self.missed_landmarks(t, used, add)
        if asked == "ask_landmark" and not new and not swaps and not set(t.key) & NOT:  # "हनुमान मंदिर" answers the question, even if Evon finds no landmark in it
            whole = [(a, b) for a, b in self.pieces(t, 0, len(t), used) if not all(k in NOTHING | DRIVER_TALK | CHAT or is_mark(k) for k in t.key[a:b])]
            if len(whole) == 1 and whole[0][1] - whole[0][0] <= 6 and not find_positions(t):
                used |= set(range(*whole[0]))
                add("landmark", "landmark", t.slice(*whole[0]))
        for i in sorted(set(only_places) - used):  # a landmark Evon left out is not lost: see "left over" below
            if confirming and self.move_landmark(t, i, original, swaps):
                used |= only_places
                self.leave(t, used, new, chat=True)
                return self.changed(original)
        if pin:
            add("pin_code", "pin", pin)
        if confirming and swaps and not new and (swapped := self.swap(swaps, t, original)):
            self.leave(t, used | {i for i, k in enumerate(t.key) if any(k in Tokens(after).key for _, _, after in swaps)}, new, chat=True)
            return self.changed(original) if swapped == "done" else self.miss("what_to_change")

        # Words nobody placed. A number, a floor or a "behind" among them must reach a person
        left = self.leave(t, used, new, chat=confirming)
        weighty = [i for i in left if is_number(t.key[i]) and t.key[i] not in word_set("एक दो") or t.key[i] in FLOOR | WING | SECTOR or i in only_places]
        if confirming:
            if bad_pin or not new or not self.fits_what_they_named(t, new, used):
                return self.miss("what_to_change")
            self.apply(new, replace=True)
            if left:
                self.notes.append(f"Part of a correction found no field: {' '.join(t.slice(i, i + 1) for i in left)}")
            return self.changed(original)
        driver = driver_talk(t)
        few = lambda i: t.key[i] in word_set("एक दो") and (i + 1 < len(t) and t.key[i + 1] in CHAT_WORDS | word_set("बार कि") or i and t.key[i - 1] in word_set("लिख बता नोट कर दे भेज बोल डाल मार रख कह करवा छोड पहुचा"))
        named = {k for pieces in new.values() for p in pieces for k in Tokens(p["value"]).key if len(k) > 1 and not is_number(k)}  # "Wakad Main Road, Wakad"
        rents = lambda i: t.key[i] == plain("किराए") and t.key[i + 1:i + 2] == ["पर"] and re.match("रह", "".join(t.key[i + 2:i + 3]))
        loose = [i for i in left if i in weighty or i not in driver and not few(i) and t.key[i] not in named and not rents(i) and
                 (is_number(t.key[i]) or t.key[i] not in NOTHING | DRIVER_TALK - AT_THE_DOOR or t.key[i] in NAME_LIKE and any(j in self.spots for j in (i - 1, i + 1)))]
        if loose:
            self.notes.append(f"Said, but in no field: {' '.join(t.slice(i, i + 1) for i in loose)}")
        before = json.dumps(self.fields) if not answered else ""
        if instead and new.get("landmark"):
            self.fields["landmark"].remove(instead)
            self.placed.append(instead["value"])
        # After a mismatch the city, state and PIN code are said again, so new ones replace the old
        self.apply(new, replace=self.mismatches > 0)
        if bad_pin:
            return self.miss("pin_again")
        if refused or json.dumps(self.fields) == before:
            if self.mismatches and new:  # the same city and PIN code again
                return self.next_line()
            return self.miss("again")
        return self.next_line()

    def leave(self, t: Tokens, used: set[int], new: dict, chat: bool = False) -> list[int]:
        """The words that found no field. They go to also_said. If one stands right next to a name, the name may be cut short, and a person must look."""
        labels = self.labels(t, used, new)
        self.placed += [t.slice(i, i + 1) for i in labels]
        beside = lambda i: any(0 <= j < len(t) and is_number(t.key[j]) and j not in used for j in (i - 1, i + 1))  # "जी 12" with no field keeps its letter
        numbered = lambda i: t.key[i] not in word_set("के जी ओ") and (i + 2 < len(t) and t.key[i + 1] == "-" and is_number(t.key[i + 2]) or i > 1 and t.key[i - 1] == "-" and is_number(t.key[i - 2]))
        left = [i for i, k in enumerate(t.key) if i not in used and i not in labels and not is_mark(k) and (k not in FILLER | NOT | SORRY or k in LETTERS and (beside(i) or numbered(i)))]
        if left:
            self.other.append(" ".join(t.slice(i, i + 1) for i in left))
        cut = [i for i in left if not is_number(t.key[i]) and t.key[i] not in CHAT and any(j in self.spots for j in (i - 1, i + 1))]
        if cut and chat:  # outside a correction, note() looks at every word that is left
            self.notes.append(f"Perhaps part of a name: {' '.join(t.slice(i, i + 1) for i in cut)}")
        known = {k for text in self.placed for k in Tokens(text).key}  # "सनराइज़ नहीं, सनशाइन" names the old value too
        return [i for i in left if not (chat and t.key[i] in CHAT | known | set().union(*LABELS.values()))]

    def labels(self, t: Tokens, used: set[int], new: dict) -> set[int]:
        """Words that only name a field: 'बिल्डिंग का नाम सनराइज़', 'इलाका कोरमंगला', 'पुणे शहर', 'नंबर 45'."""
        found, small = set(), word_set("का की के है नाम the of is name")
        for field in new:
            for piece in new[field]:
                if spot := self.find(t, piece["value"]):
                    a, b = spot
                    a -= 1
                    while a >= 0 and t.key[a] in small | LABELS[field]:
                        found.add(a)
                        a -= 1
                    while b < len(t) and field in ("city", "state", "flat", "pin_code") and t.key[b] in LABELS[field]:
                        found.add(b)
                        b += 1
        return {i for i in found - used if t.key[i] not in FILLER and not (t.key[i] in NUMBER_WORD and i + 1 < len(t) and is_number(t.key[i + 1]) and i + 1 not in used)}

    def lost(self) -> list[str]:
        """Words the customer said that are in no field and not in also_said. There should be none: this is the last check before a yes counts."""
        have = {k for text in [*self.placed, *self.other, *(p["value"] for pieces in self.fields.values() for p in pieces)] for k in Tokens(text).key}
        digits = {run_digits([k]) for k in have if is_number(k)} | {self.value("pin_code")}
        words = [(k, t.slice(i, i + 1)) for t in map(Tokens, self.said) for i, k in enumerate(t.key) if not is_mark(k) and k != HIDDEN]
        return [word for k, word in words if k not in have | FILLER | NOT | SORRY | TWICE.keys() | HUNDRED | BIG.keys() | JOINS and not (is_number(k) and (run_digits([k]) in digits or self.value("pin_code")))]

    def twice(self, t: Tokens, parts: list) -> None:
        """'पहले फ्लैट 302, अब फ्लैट 405': two different values under one label. The program can't tell which one counts."""
        seen: dict = {}
        for field, kind, a, b in parts:
            if ruled_out(t, b):
                continue
            label = next((k for k in t.key[a:b] if k in FLAT), "") if field == "flat" else kind
            seen.setdefault((field, label), []).append(t.slice(a, b))
        for (field, label), values in seen.items():
            if len({said(v) for v in values}) > 1 and (label or field != "flat"):
                self.notes.append(f"Two answers for {field}: {' / '.join(values)}")

    def known_places(self, t: Tokens, rest: list[int]) -> dict:
        """City and state from the lists, without asking Evon."""
        args, i = {}, 0
        while i < len(t):
            for size in (5, 4, 3, 2, 1):
                name = " ".join(t.key[i:i + size])
                if i + size <= len(t) and name in STATE_OF.keys() | CITY_STATES.keys():
                    field = "state" if name in STATE_OF and (name not in CITY_STATES or "city" in args or self.asked == "ask_state") else "city"
                    args.setdefault(field, t.slice(i, i + size))
                    i += size - 1
                    break
            i += 1
        return args

    @staticmethod
    def find(t: Tokens, value: str) -> tuple[int, int] | None:
        """Where the customer said these words, one after the other. None if they didn't."""
        want = [k for k in Tokens(value).key if not is_mark(k)]
        spots = [i for i, k in enumerate(t.key) if not is_mark(k)]
        bones = lambda k: re.sub("[\u093e-\u094c\u0962\u0963]", "", k)  # Evon may write "कोरामंगला" for "कोरमंगला". The customer's spelling is kept
        same = lambda a, b: a == b or is_number(a) and is_number(b) and run_digits([a]) == run_digits([b]) or len(bones(a)) >= 4 and bones(a) == bones(b)
        for n in range(len(spots) - len(want) + 1):
            if want and all(same(t.key[spots[n + m]], w) for m, w in enumerate(want)):
                return spots[n], spots[n + len(want) - 1] + 1
        return None

    @staticmethod
    def pieces(t: Tokens, start: int, end: int, blocked: set[int]) -> list[tuple[int, int]]:
        """t[start:end] cut at commas and at words that are taken, with small words trimmed from the ends."""
        found, a = [], start
        for i in range(start, end + 1):
            if i == end or i in blocked or t.key[i] in {",", "।", ";"}:
                low, high = a, i
                while low < high and (t.key[low] in FILLER and not (t.key[low] in LETTERS and low + 1 < high and is_number(t.key[low + 1])) or is_mark(t.key[low])):
                    low += 1
                while high > low and (t.key[high - 1] in FILLER and not (t.key[high - 1] in LETTERS and high - 2 >= low and is_number(t.key[high - 2])) or is_mark(t.key[high - 1])):
                    high -= 1
                if low < high:
                    found.append((low, high))
                a = i + 1
        return found

    def landmark(self, t: Tokens, value: str, parts: list, used: set[int], add) -> bool:
        """One landmark Evon suggests. The place word (behind, opposite ...) is always read from the customer's words."""
        refused, spot = False, self.find(t, value)
        if not spot:
            return False
        for a, b in self.pieces(t, *spot, set()):
            # Take in the place word on either side: Evon may give "मंदिर" for "मंदिर के पीछे"
            if not find_positions(t, a, b):
                near = [(s, e) for _, s, e in find_positions(t) if 0 <= s - b <= 1 and all(k in FILLER for k in t.key[b:s]) or 0 <= a - e <= 1 and all(k in FILLER for k in t.key[e:a])]
                if near:
                    after = [p for p in near if p[0] >= b]
                    s, e = (after or near)[0]
                    a, b = min(a, s), max(b, e)
            place_words = {i for _, s, e in find_positions(t) for i in range(s, e)}
            if all(i in place_words or t.key[i] in FILLER for i in range(a, b)):
                continue  # Evon gave "के पास" without the place
            if a > 1 and t.key[a - 1] in NUMBER_WORD and is_number(t.key[a - 2]) and a - 2 not in used:  # "12 नंबर बस स्टॉप के पास"
                a -= 2
            inside = {p for p in parts if a <= p[2] and p[3] <= b}
            if any(p[0] in ("flat", "floor", "sector", "wing") for p in inside) or not inside and set(range(a, b)) & used:
                continue  # a floor or a flat inside a landmark: Evon joined two things
            if any(b > p[2] and a < p[3] and p not in inside for p in parts):
                continue
            if ruled_out(t, b):
                refused = True
                used |= set(range(a, b))
                continue
            places = find_positions(t, a, b)
            names = [n for n, _, _ in places]
            self.in_landmark = self.in_landmark | inside
            self.spots |= set(range(a, b))
            used |= set(range(a, b))
            add("landmark", "landmark", t.slice(a, b), " + ".join(dict.fromkeys(names)))
        return refused

    def missed_landmarks(self, t: Tokens, used: set[int], add) -> None:
        """A landmark Evon left out: words between commas that end with a Hindi place word ("मंदिर के पीछे") or start with an English one ("near SBI ATM")."""
        for a, b in self.pieces(t, 0, len(t), used):
            places = find_positions(t, a, b)
            if len(places) == 1 and 2 <= b - a <= 9 and not ruled_out(t, b):
                name, start, end = places[0]
                if b - end in (1, 2) and t.key[b - 1] in WAY and set(t.key[end:b - 1]) <= word_set("वाला वाली वाले की के"):
                    end = b  # "मंदिर के पीछे वाली गली" is one place
                if a > 1 and t.key[a - 1] in NUMBER_WORD and is_number(t.key[a - 2]) and a - 2 not in used:
                    a -= 2
                if (end == b and start > a if re.search("[\u0900-\u097f]", t.slice(start, end)) else start == a and end < b or end == b and start > a):
                    used |= set(range(a, b))
                    self.spots |= set(range(a, b))
                    add("landmark", "landmark", t.slice(a, b), name)

    @staticmethod
    def villages(t: Tokens, used: set[int], add) -> None:
        """'गाँव रामपुर, पोस्ट बेलवा, ज़िला सीवान': each part with its label, whatever Evon says."""
        for i, k in enumerate(t.key):
            if k not in VILLAGE or i in used:
                continue
            end = i + 1
            while end < len(t) and end not in used and not is_mark(t.key[end]) and t.key[end] not in VILLAGE | SMALL | word_set("ऑफिस office"):
                end += 1
            open_end = end < len(t) and t.key[end] in SMALL  # "गाँव रामपुर स्कूल के सामने": only the first word is surely the name
            end = min(end, i + 2) if open_end or end > i + 4 else end
            if end > i + 1:
                used |= set(range(i, end))
                add("area", k, t.slice(i, end))

    def place(self, t: Tokens, field: str, value: str, used: set[int], add) -> bool:
        """One field Evon suggests, checked against the words that were said."""
        refused, spot = False, self.find(t, value)
        if not spot:
            return False
        if MOVED_RE.search(said(value)):
            return False  # "अब मैं वहाँ नहीं रहती" is no area
        for a, b in self.pieces(t, *spot, used):
            if field in ("city", "state"):  # "पुणे शहर", "राज्य कर्नाटक"
                while a < b - 1 and t.key[a] in LABELS[field] and " ".join(t.key[a:b]) not in CITY_STATES:
                    a += 1
                while b > a + 1 and t.key[b - 1] in LABELS[field] and " ".join(t.key[a:b]) not in CITY_STATES:
                    b -= 1
            if field == "flat":
                a, b = self.whole_flat(t, a, b, used)
            words = " ".join(k for k in t.key[a:b] if not is_mark(k))
            if ruled_out(t, b):
                refused = True
                self.placed.append(t.slice(a, b))
                used |= set(range(a, b))
                continue
            hindi = lambda s, e: bool(re.search("[\u0900-\u097f]", t.slice(s, e)))
            beside = [1 for _, s, e in find_positions(t) if s not in used and
                      (0 <= s - b <= 1 and hindi(s, e) and set(t.key[b:s]) <= word_set("के से") or e <= a <= e + 1 and not hindi(s, e) and set(t.key[e:a]) <= {"the"})]
            if beside and field == "flat" and t.key[a - 1:a] and not is_mark(t.key[a - 1]):
                continue  # "पिलर नंबर 45 के सामने" has no flat in it
            if field == "flat" and b < len(t) and t.key[b] in NUMBER_WORD:  # "12 नंबर बस स्टॉप के पास"
                end = next((i for i in range(b, len(t)) if is_mark(t.key[i])), len(t))
                if any(b < s <= end and s not in used for _, s, _ in find_positions(t)):
                    continue
            if beside and field in ("building", "street", "area"):  # Evon calls the school in "स्कूल के सामने" a building
                refused |= self.landmark(t, t.slice(a, b), [], used, add)
                continue
            if find_positions(t, a, b):
                continue  # "मंदिर के पीछे" is no area. It stays left over, and a person sees it
            if field == "state" and words not in STATE_OF:
                continue
            if field == "flat" and not any(is_number(k) or k in LETTERS for k in t.key[a:b]):
                continue
            if field in ("city", "state") and any(is_number(k) for k in t.key[a:b]):
                continue
            used |= set(range(a, b))
            if field in ("building", "street", "area"):
                self.spots |= set(range(a, b))
            add(field, "name" if field != "flat" else "flat", t.slice(a, b))
        return refused

    def whole_flat(self, t: Tokens, a: int, b: int, used: set[int]) -> tuple[int, int]:
        """The flat with its letter: "के 45" and "12 जी", even if Evon gives only the number. "जी" may also be just "yes"."""
        first = lambda i: i == 0 or is_mark(t.key[i - 1]) or t.key[i - 1] in FLAT | NUMBER_WORD
        at = a - 1
        if at > 0 and t.key[at] in {",", "।", "-"} and t.key[at - 1] == plain("जी") and is_number(t.key[a]):
            at -= 1  # Prisma writes "जी 1503" as "जी, 1503"
        if at >= 0 and at not in used and t.key[at] in LETTERS and is_number(t.key[a]) and first(at):
            if t.key[at] == plain("जी"):
                self.doubt(t.slice(at, b))
            if at == a - 1 or t.key[at + 1] == "-":
                a = at
        elif t.key[a] == plain("जी") and b > a + 1 and first(a) and not (a and t.key[a - 1] in FLAT):
            self.doubt(t.slice(a, b))
        if b < len(t) and b not in used and is_number(t.key[b - 1]) and t.key[b] in LETTERS and (b + 1 == len(t) or is_mark(t.key[b + 1])):
            b += 1
        if b - 1 > a and t.key[b - 1] == plain("जी"):
            self.doubt(t.slice(a, b))
        return a, b

    def doubt(self, flat: str) -> None:
        self.notes.append(f"Is जी the letter G or just polite? {flat}")

    def apply(self, new: dict[str, list[dict]], replace: bool) -> None:
        self.placed += [p["value"] for pieces in new.values() for p in pieces]
        for field, pieces in new.items():
            old = self.fields.get(field, [])
            if not replace:
                same = {said(p["value"]) for p in old}
                fresh = [p for p in pieces if said(p["value"]) not in same]
                if field in ("city", "state", "pin_code", "flat", "floor") and old and fresh:
                    here, there = CITY_STATES.get(said(old[0]["value"])), CITY_STATES.get(said(fresh[-1]["value"]))
                    if field == "city" and here and there and not here & there:  # गांधीनगर, then बेंगलुरु: the first was an area
                        self.fields["area"] = self.fields.get("area", []) + old
                    old = []  # one of each: the last one said counts, and it is read back
                self.fields[field] = old + fresh
            elif field == "landmark":
                for piece in pieces:
                    match = [i for i, p in enumerate(old) if place_of(p["value"]) & place_of(piece["value"])]
                    at = match[0] if match else 0 if len(old) == 1 else None
                    if at is None:
                        old = old + [piece]
                    else:
                        old = old[:at] + [piece] + old[at + 1:]
                self.fields[field] = old
            else:
                kinds = {p["kind"] for p in pieces}
                kept = [p for p in old if p["kind"] not in kinds]
                self.fields[field] = (kept if len(old) > 1 or field == "wing" else []) + pieces

    def move_landmark(self, t: Tokens, at: int, original: str, swaps: list) -> bool:
        """'पीछे नहीं, सामने' changes only the place word of the landmark."""
        places = find_positions(t)
        old = self.fields.get("landmark", [])
        words = {k for i, k in enumerate(t.key) if not any(a <= i < b for _, a, b in places) and k not in FILLER | NOT | SORRY | CHAT and not is_mark(k)}
        if len({p[0] for p in places}) != 1 or ruled_out(t, places[0][2]):
            return False
        match = [p for p in old if words and words <= place_of(p["value"])]
        if not match and not words:
            was = {name for kind, before, _ in swaps if kind == "place" for name, _, _ in find_positions(Tokens(before))}
            match = [p for p in old if p["position"] in was] or (old if len(old) == 1 else [])
        if len(match) != 1:
            return False
        name, a, b = places[0]
        piece, word = match[0], t.slice(a, b)
        there = Tokens(piece["value"])
        spots = find_positions(there)
        hindi = lambda s: bool(re.search("[\u0900-\u097f]", s))
        if len(spots) == 1 and hindi(there.slice(spots[0][1], spots[0][2])) == hindi(word):
            start, end = there.at[spots[0][1]][0], there.at[spots[0][2] - 1][1]
            value = piece["value"][:start] + word + piece["value"][end:]
        elif len(spots) <= 1:
            keep = [i for i in range(len(there)) if not spots or not spots[0][1] <= i < spots[0][2]]
            value = f"{' '.join(there.slice(i, i + 1) for i in keep if there.key[i] not in word_set('के the'))} के {word}"
        else:
            return False
        piece.update(value=value, position=name, words=f"{piece['words']} / {original}")
        return True

    def swap(self, swaps: list, t: Tokens, original: str) -> str:
        """'5 नहीं, 7' without a label: the one field that has a 5."""
        for kind, before, after in swaps:
            if kind == "place":
                continue
            was, spots = Tokens(before).key, []
            for field, pieces in self.fields.items():
                for piece in pieces:
                    there = Tokens(piece["value"])
                    units = [(r.start, r.end) for r in number_runs(there)] if kind == "number" else [(i, i + 1) for i, k in enumerate(there.key) if k in LETTERS]
                    spots += [(field, piece, there, a, b) for a, b in units if there.key[a:b] == was or kind == "number" and run_digits(there.key[a:b]) == run_digits(was) != ""]
            if len(spots) != 1 or spots[0][0] == "pin_code":
                return "unclear"
            _, piece, there, a, b = spots[0]
            piece["value"] = piece["value"][:there.at[a][0]] + after + piece["value"][there.at[b - 1][1]:]
            piece["words"] = f"{piece['words']} / {original}"
            return "done"
        return ""

    def fits_what_they_named(self, t: Tokens, new: dict, used: set[int]) -> bool:
        """'बिल्डिंग का नाम सनराइज़ है' may change the building and nothing else."""
        named = {field for field, words in NAMED_FIELDS.items() if set(t.key) & words}
        return not named or "landmark" in new or bool(set(new) & named) and not set(new) - named - {"city", "state"}

    def changed(self, original: str) -> str:
        self.rounds += 1
        self.misses = 0
        if self.rounds > CORRECTIONS:
            self.notes.append(f"More than {CORRECTIONS} rounds of corrections")
            return self.finish("needs_person")
        return self.next_line()

    def goodbye(self, text: str) -> bool:
        """Something said after the goodbye. Only "don't call me" still counts. True if it changed the result."""
        self.safe, _, _ = self.guard.hide(text, "who")
        self.turns.append(self.safe)
        if self.status != "do_not_call" and refuses_calls(self.safe):
            self.status = "do_not_call"
            return True
        return False


# ---------------------------------------------------------------------------
# Evon: says which of the customer's words belong to which field. It never writes a word the customer hears
# ---------------------------------------------------------------------------
SYSTEM = (
    "A courier's phone assistant asked an Indian customer for a delivery address. Call note_address once and sort the words of the "
    "customer's latest turn into its fields. Copy the words exactly: same script, same order, no added, corrected, translated or joined words. "
    "Leave out every field the customer did not mention in this turn. Never guess a city or state. "
    "landmarks are places used to find the home. Give one entry for each, with its place word (के पीछे, के सामने, के पास, opposite, near, before). "
    "If the customer rules something out (X नहीं, Y), give only Y."
)
TEXT = lambda what: {"type": "string", "description": what}
TOOL = {"type": "function", "function": {
    "name": "note_address", "description": "Sort the customer's own words into address fields.",
    "parameters": {"type": "object", "properties": {
        "flat": TEXT("house, flat or plot number"), "building": TEXT("name of the building or society"),
        "street": TEXT("street, lane, cross, main or road"), "area": TEXT("locality, colony, layout or village"),
        "landmarks": {"type": "array", "items": {"type": "string"}, "description": "each landmark with its place word"},
        "city": TEXT("city or town"), "state": TEXT("state")}}}}
EVON_TRIES = 4
LAST_EVON = [0.0]  # when the last Evon call went out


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
    return TimbreClient().api_key  # the same check, and the same message, as for the voice


def evon_client():
    missing = [k for k in ("LLM_BASE_URL", "LLM_MODEL") if not os.getenv(k, "").strip()]
    if missing:
        raise ValueError(f"Set {', '.join(missing)} in your .env file, or pass --no-llm.")
    import logging

    from openai import OpenAI
    logging.getLogger("httpx").setLevel(logging.WARNING)  # don't log request URLs
    return OpenAI(base_url=os.environ["LLM_BASE_URL"].strip(), api_key=llm_api_key(), max_retries=0, timeout=30)


def ask_evon(llm, usage: dict, question: str, words: str) -> dict:
    """One Evon request, sent again when it is busy. Returns the tool's arguments, or {} if there are none."""
    import openai

    for attempt in range(1, EVON_TRIES + 1):
        wait = LAST_EVON[0] + 1.1 - time.monotonic()  # Evon allows about 1 request per second per key
        if wait > 0:
            time.sleep(wait)
        LAST_EVON[0] = time.monotonic()
        try:
            response = llm.chat.completions.create(
                model=os.environ["LLM_MODEL"].strip(), temperature=0.0, max_tokens=250, **thinking_off(),
                messages=[{"role": "system", "content": SYSTEM},
                          {"role": "user", "content": f"Question asked: {question}\nCustomer's latest turn: {words}"}],
                tools=[TOOL], tool_choice="required")
            break
        except (openai.RateLimitError, openai.InternalServerError, openai.APIConnectionError) as err:
            if attempt == EVON_TRIES:
                raise ValueError(f"Evon is busy ({err.__class__.__name__}) on all {EVON_TRIES} tries. "
                                 "Try again in a minute.") from None
            time.sleep(2 * attempt)
        except openai.APIStatusError as err:
            hint = ("" if err.status_code not in (401, 403)
                    else " Your key needs LLM access." if "scope" in str(err).lower()
                    else " The key is wrong or no longer active. Copy a fresh one from https://app.gnani.ai into .env.")
            raise ValueError(f"Evon returned {err.status_code}.{hint}") from None
    usage["calls"] += 1
    usage["input"] += getattr(response.usage, "prompt_tokens", 0) or 0
    usage["output"] += getattr(response.usage, "completion_tokens", 0) or 0
    calls = response.choices[0].message.tool_calls or []
    try:
        args = json.loads(calls[0].function.arguments) if calls else {}
    except json.JSONDecodeError:  # cut off or malformed: treated as not understood, so the customer is asked again
        return {}
    return args if isinstance(args, dict) else {}


# ---------------------------------------------------------------------------
# Prisma: one REST request per customer turn
# ---------------------------------------------------------------------------
STT_URL = "https://api.vachana.ai/stt/v3"
STT_MODEL = "prisma-v3.0"
STT_TRIES = 6


def read_wav(path: Path) -> bytes:
    data = path.read_bytes()
    try:
        w = wave.open(io.BytesIO(data), "rb")
    except (wave.Error, EOFError) as err:
        why = "is empty (0 bytes)" if not data else f"is not a WAV file ({err})"
        raise ValueError(f"{path} {why}. Record it again as a 16-bit mono WAV at {RATE} Hz.") from None
    with w:
        if (w.getnchannels(), w.getsampwidth(), w.getframerate()) != (1, 2, RATE):
            raise ValueError(f"{path.name} must be a 16-bit mono WAV at {RATE} Hz. Convert it with: "
                             f"ffmpeg -i {path.name} -ac 1 -ar {RATE} -c:a pcm_s16le new.wav")
        return w.readframes(w.getnframes())


def wav_bytes(pcm: bytes) -> bytes:
    made = io.BytesIO()
    with wave.open(made, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(RATE)
        w.writeframes(pcm)
    return made.getvalue()


def seconds_of(pcm: bytes) -> float:
    return len(pcm) / 2 / RATE


def transcribe(path: Path, script: dict, key: str) -> str:
    import requests

    data = {"model": STT_MODEL, "language_code": "hi-IN", "format": "transcribe", "topic": "delivery address",
            "keyterms": json.dumps(script["listen_for"], ensure_ascii=False)}
    for attempt in range(1, STT_TRIES + 1):
        with open(path, "rb") as f:
            try:
                response = requests.post(STT_URL, headers={"X-API-Key-ID": key},
                                         files={"audio_file": (path.name, f)}, data=data, timeout=60)
                problem = "" if response.status_code == 200 else f"Prisma returned {response.status_code}"
            except requests.RequestException as err:  # a dropped connection: send the turn again
                response, problem = None, f"could not reach Prisma ({err.__class__.__name__})"
        if response is not None and response.status_code == 200:
            return (response.json().get("transcript") or "").strip()
        if response is not None and response.status_code != 429 and response.status_code < 500:
            hint = " Check GNANI_API_KEY." if response.status_code in (401, 403) else ""
            raise ValueError(f"Prisma returned {response.status_code}: {response.text[:200]}{hint}")
        if attempt == STT_TRIES:
            raise ValueError(f"{problem[0].upper()}{problem[1:]} on all {STT_TRIES} tries. Try again in a minute.")
        print(f"  Retrying ({attempt} of {STT_TRIES - 1}): {problem}. Waiting {2 * attempt}s.")
        time.sleep(2 * attempt)


# ---------------------------------------------------------------------------
# The results: saved after every call, and nothing paid for twice
# ---------------------------------------------------------------------------
RESULTS = {"confirmed": "confirmed by the customer", "needs_person": "a person must check this", "do_not_call": "never call this number again",
           "wrong_number": "wrong number", "someone_else": "the customer was not there", "call_later": "asked to be called later", "unfinished": "the call ended early"}
BLOCKS = {"do_not_call": "asked not to be called", "wrong_number": "wrong number"}  # never phone these again
CSV_COLUMNS = ("delivery", "result", "for_the_person", *FIELDS, "landmark_position", "pin_check", "also_said", "customer_words")


def hashed(*parts) -> str:
    made = hashlib.sha1()
    for part in parts:
        made.update(part if isinstance(part, bytes) else json.dumps(part, ensure_ascii=False).encode("utf-8"))
    return made.hexdigest()[:16]


class CannotBlock(ValueError):
    """The do-not-call list can't be saved. Then nobody else may be phoned."""


def same_phone(phone: str) -> str:
    """'0000000101' and '+91 00000 00101' are one number: the last ten digits count."""
    return "".join(str(int(d)) for d in phone if d.isdigit())[-10:] or phone


class Results:
    """The files in --out. calls.json holds everything, and addresses.csv is made from it. paid.json keeps what Prisma and Evon
    answered (with secrets hidden), so a rerun after a problem doesn't pay for the same thing twice."""

    def __init__(self, out: Path, ids: list[str]):
        self.out, self.names, self.broken = out, {}, False
        if out.exists() and not out.is_dir():
            raise ValueError(f"--out {out} is a file. Give a folder name.")
        out.mkdir(parents=True, exist_ok=True)
        self.calls, self.turns, self.paid = self.read("calls.json", list), self.read("evon_turns.json", dict), self.read("paid.json", dict)
        self.blocked = {}
        for path in sorted(out.glob("do_not_call*.json")):  # do_not_call_2.json is written when the first is locked
            self.blocked |= load_json(path)  # a broken list stops the run: better no call than a wrong one
        self.save_blocked()  # before anybody is phoned: a list that can't be saved stops the run too
        again = [i for i in ids if i in {c["delivery"] for c in self.calls}]
        try:
            edited = (out / "addresses.csv").exists() and (out / "addresses.csv").read_bytes() != self.csv()
        except PermissionError:
            edited = False  # open in Excel: it won't be replaced either
        if again or edited or self.broken:
            old = [out / name for name in ("addresses.csv", "calls.json", "evon_turns.json", *(f"{i}.wav" for i in again)) if (out / name).exists()]
            self.keep_copy(old)

    def read(self, name: str, kind: type):
        path = self.out / name
        if not path.exists():
            return kind()
        try:
            data = json.loads(path.read_text(encoding="utf-8-sig"))
            if isinstance(data, kind) and (kind is dict or all(isinstance(c, dict) and "delivery" in c and "row" in c for c in data)):
                return data
        except (ValueError, OSError):
            pass
        self.broken = True  # not written by this program, or changed by hand: kept as a copy, not mixed in
        return kind()

    def keep_copy(self, files: list[Path]) -> None:
        n = 1
        while (self.out / f"earlier_{n}").exists():
            n += 1
        folder = self.out / f"earlier_{n}"
        folder.mkdir()
        for path in files:
            try:
                shutil.copy2(path, folder / path.name)
            except PermissionError:
                if path.suffix != ".csv":  # calls.json has everything the CSV has, so a locked CSV can be skipped
                    raise ValueError(f"{path} is open in another program. Close it and run again.") from None
        print(f"Note: {self.out} already has results. A copy of them is now in {folder}.")

    def csv(self) -> bytes:
        text = io.StringIO(newline="")
        writer = csv.DictWriter(text, fieldnames=CSV_COLUMNS, extrasaction="ignore")
        writer.writeheader()
        for call in self.calls:  # a cell that starts with = + - or @ would run as a formula in Excel
            writer.writerow({k: f"'{v}" if str(v)[:1] in ("=", "+", "-", "@", "\t", "\r") else v for k, v in call["row"].items()})
        return text.getvalue().encode("utf-8-sig")  # utf-8-sig: Excel shows Hindi properly

    def write(self, name: str, content: bytes) -> None:
        """Write a new file, then swap it in, so a crash never leaves half a file. If the old one is open in Excel,
        save under the next free name and say so."""
        path, new = self.out / name, self.out / f"{name}.new"
        path.parent.mkdir(exist_ok=True)
        new.write_bytes(content)
        for wait in (0.2, 0.5, 0):  # OneDrive or a virus scanner can hold a file for a moment
            try:
                new.replace(path)
                break
            except PermissionError:
                time.sleep(wait)
        else:
            if name not in self.names:
                n = 2
                while path.with_name(f"{path.stem}_{n}{path.suffix}").exists():
                    n += 1
                self.names[name] = path.with_name(f"{path.stem}_{n}{path.suffix}")
                print(f"  note    {path} is open in another program, such as Excel, so the results are in {self.names[name].name} instead.")
            new.replace(self.names[name])
            return
        if name in self.names:  # it was closed during the run: the usual file is complete again
            self.names.pop(name).unlink(missing_ok=True)
            print(f"  note    {path} is free again and has every call.")

    def write_json(self, name: str, data) -> None:
        self.write(name, (json.dumps(data, ensure_ascii=False, indent=2) + "\n").encode("utf-8"))

    def pay_once(self, key: str, answer=None):
        """What was paid for under this key, or None. With an answer: keep it, on disk, at once."""
        if answer is not None:
            self.paid[key] = answer
            self.write_json("paid.json", self.paid)
        return self.paid.get(key)

    def save_blocked(self) -> None:
        try:
            self.write_json("do_not_call.json", self.blocked)
        except OSError as err:
            raise CannotBlock(f"The do-not-call list in {self.out} can't be saved ({err.strerror or err}), so nobody is phoned. Close any program that has it open, and check the folder.") from None

    def block(self, phone: str, why: str) -> None:
        self.blocked[phone] = {"on": time.strftime("%Y-%m-%d"), "why": why}
        self.save_blocked()

    def is_blocked(self, phone: str) -> str:
        """Why this number must not be phoned, or an empty string."""
        for other, entry in self.blocked.items():
            if same_phone(other) == same_phone(phone):
                return str(entry.get("why") or "asked not to be called") if isinstance(entry, dict) else "asked not to be called"
        return ""

    def add(self, call: dict, turns: list[dict], sound: bytes) -> None:
        self.calls = [c for c in self.calls if c["delivery"] != call["delivery"]] + [call]
        self.turns[call["delivery"]] = turns
        self.write_json("calls.json", self.calls)
        self.write_json("evon_turns.json", self.turns)
        self.write("addresses.csv", self.csv())
        if sound:
            self.write(f"{call['delivery']}.wav", wav_bytes(sound))


def csv_row(delivery: str, call: AddressCall, status: str) -> dict:
    row = {"delivery": delivery, "result": RESULTS[status], "for_the_person": "; ".join(dict.fromkeys(call.notes))}
    if status not in ("wrong_number", "someone_else", "do_not_call"):
        row |= {field: call.value(field) for field in FIELDS}
        row["landmark_position"] = ", ".join(p["position"] or "not said" for p in call.fields.get("landmark", []))
        row["pin_check"] = call.pin_check
    return row | {"also_said": " / ".join(call.other), "customer_words": " / ".join(call.turns)}


# ---------------------------------------------------------------------------
# The commands: pin, make-sample and call
# ---------------------------------------------------------------------------
def shown(text: str) -> str:
    return " ".join(TAG_RE.sub("", text).split())


def make_sample(path: Path, out: Path) -> None:
    client, billable, count = TimbreClient(), 0, 0
    for name, customer in load_customers(path).items():
        for n, text in enumerate(customer["turns"], start=1):
            wav = out / name / f"turn_{n}.wav"
            client.synthesize(text, voice=customer["voice"], language="hi-IN", audio_config=AUDIO, output_file=wav)
            billable, count = billable + len(text), count + 1
            print(f"  {name:<4} turn {n}  {seconds_of(read_wav(wav)):4.1f}s  {shown(text)}")
    print(f"Saved {count} recordings to {out}. Billable characters: {billable}")


def make_calls(args) -> None:
    script, deliveries, customers = load_script(args.script), load_deliveries(args.deliveries, args.only), load_customers(args.customers)
    clips: dict = {}
    for d in deliveries:
        if d["id"] not in customers:
            raise ValueError(f"{args.customers.name} has nobody to answer for delivery '{d['id']}'. Add a customer with that id.")
        for n in range(1, len(customers[d["id"]]["turns"]) + 1):
            if args.text:
                continue
            wav = args.audio / d["id"] / f"turn_{n}.wav"
            if not wav.exists():
                raise ValueError(f"{wav} is missing. Run make-sample first, or pass --text.")
            clips[d["id"], n] = pcm = read_wav(wav)
            if not 0.3 <= seconds_of(pcm) <= 30:
                raise ValueError(f"{wav.name} is {seconds_of(pcm):.1f} s. Each customer turn must be 0.3 to 30 seconds.")
    replay = {} if args.llm else load_json(args.replay)
    for d in deliveries:
        if not args.llm and (not isinstance(replay.get(d["id"]), list) or len(replay[d["id"]]) < len(customers[d["id"]]["turns"])):
            raise ValueError(f"{args.replay.name} has no saved turns for '{d['id']}'. Run without --no-llm.")
    client = None if args.text else TimbreClient()  # first, so a missing key gives its own clear message
    llm = evon_client() if args.llm else None
    results = Results(args.out, [d["id"] for d in deliveries])
    if args.fresh:
        results.paid = {}
    usage, spent = {"calls": 0, "input": 0, "output": 0}, {"characters": 0, "seconds": 0.0, "again": 0}
    kind = "pretend" if os.getenv("TIMBRE_DRY_RUN") else "real"  # the free test's beeps never end up in a real call
    done, failed = 0, []

    def speak(line: str) -> bytes:
        print(f"  bot       {shown(line)}", flush=True)
        if not client:
            return b""
        name = f"voice/{kind}_{hashed(script['voice'], MODEL, RATE, line)}.wav"
        if (args.out / name).exists() and not args.fresh:
            spent["again"] += 1
        else:
            results.write(name, client.synthesize(line, voice=script["voice"], language="hi-IN", audio_config=AUDIO))
            spent["characters"] += len(line)
        return read_wav(args.out / name)

    def one_call(d: dict) -> None:
        call, turns, records = AddressCall(script, d), [], customers[d["id"]]["turns"]
        line = call.greeting()
        sound = [speak(line)]  # bot, customer, bot, customer ...
        keys: list[str] = []
        for n, scripted in enumerate(records, start=1):
            over = bool(call.status)
            text, clip, key = scripted, clips.get((d["id"], n), b""), ""
            if client:
                key = f"heard {kind} {hashed(clip, script['listen_for'], STT_MODEL)}"
                text = results.pay_once(key)
                if text is None:
                    text = transcribe(args.audio / d["id"] / f"turn_{n}.wav", script, client.api_key)
                    spent["seconds"] += seconds_of(clip)
                else:
                    spent["again"] += 1
            noted: list[dict] = []

            def take_notes(question: str, words: str) -> dict:
                if not llm:
                    got = replay[d["id"]][n - 1].get("evon") or {}
                else:
                    saved = f"evon {hashed(SYSTEM, TOOL, os.environ['LLM_MODEL'], question, words)}"
                    got = results.pay_once(saved)
                    if got is None:
                        got = results.pay_once(saved, ask_evon(llm, usage, question, words))
                    else:
                        spent["again"] += 1
                noted.append(got)
                return got

            before = call.status
            if over:
                changed = call.goodbye(text)
                line = call.say["do_not_call"] if changed else ""
            else:
                line = call.hear(text, take_notes)
            if call.status != before and call.status in BLOCKS:  # at once: if the goodbye can't be spoken, the number is still blocked
                results.block(d["phone"], BLOCKS[call.status])
            if key:
                results.pay_once(key, call.safe)  # kept with secrets hidden
            keys.append(key)
            if call.late and turns:  # "4821", then "यह मेरा ओटीपी है": take it out of the turn before, everywhere
                if len(keys) > 1 and keys[-2]:
                    results.pay_once(keys[-2], HIDDEN)
                turns[-1].update(customer=HIDDEN, evon=None, bot=HIDDEN)
                sound[-2:] = [bytes(len(part)) for part in sound[-2:]]
                print("  note      the number in the turn before was a secret. It is taken out of the call and its files.")
            print(f"  customer  {call.safe}")
            if noted:
                print(f"    evon    {json.dumps(noted[0], ensure_ascii=False)}")
            sound.append(bytes(len(clip)) if HIDDEN in call.safe else clip)  # a secret is silent in the recording too
            if line:
                try:
                    sound.append(speak(line))
                except (TimbreError, OSError) as err:
                    if not call.status:
                        raise
                    print(f"  note      the goodbye was not spoken, but the result is saved. {err}")  # the call is over anyway
            turns.append({"customer": call.safe, "evon": noted[0] if noted else None, "bot": shown(line)})
        status = call.status or "unfinished"
        if status == "unfinished" and call.fields:
            call.notes.append("The call ended before the address was confirmed")
        print(f"  result    {RESULTS[status]}" + "".join(f"\n            - {why}" for why in dict.fromkeys(call.notes)))
        for field in FIELDS if status in ("confirmed", "needs_person", "unfinished") else ():
            if call.value(field):
                print(f"    {field:<9} {call.value(field)}" + (f"   [{', '.join(p['position'] or 'not said' for p in call.fields[field])}]" if field == "landmark" else ""))
        gap = bytes(RATE // 2 * 2)
        results.add({"delivery": d["id"], "result": status, "for_the_person": list(dict.fromkeys(call.notes)), "address": call.fields, "pin_check": call.pin_check,
                     "also_said": call.other, "row": csv_row(d["id"], call, status), "greeting": call.greeting(), "turns": turns},
                    [{"heard": t["customer"], "evon": t["evon"]} for t in turns], b"".join(part + gap for part in sound) if client else b"")

    for i, d in enumerate(deliveries):
        print(f"Delivery {d['id']}:")
        if why := results.is_blocked(d["phone"]):
            print(f"  skipped   this number is in do_not_call.json: {why}.")
            continue
        try:
            one_call(d)
            done += 1
        except CannotBlock:
            raise
        except Exception as err:  # one call's problem must not lose the others
            if not isinstance(err, (TimbreError, ValueError, OSError)):
                err = f"{type(err).__name__}: {err}"
            failed.append(d["id"])
            print(f"  failed    {err}")
            if len(failed) > 1 and failed[-2] == deliveries[i - 1]["id"]:  # two in a row: the key or the network, not the customer
                failed += [x["id"] for x in deliveries[i + 1:]]
                break
    print(f"Saved {done} call(s){f' to {args.out}' if done else ''}. Billable characters: {spent['characters']}. Prisma audio: {spent['seconds']:.1f} s. "
          f"Evon: {usage['calls']} call(s), {usage['input'] + usage['output']} tokens ({usage['output']} of them output)."
          + (f" Used again, not paid again: {spent['again']}." if spent["again"] else ""))
    if failed:
        raise ValueError(f"{len(failed)} call(s) not finished: {', '.join(failed)}. The reason is next to 'failed' above. "
                         f"Finished calls are saved. To make one again, add --only {failed[0]}")


def check_pin(words: str, place: str) -> None:
    pin, _, _ = find_pin(Tokens(settle(words)[0]))
    if not pin:
        print("Not one clear PIN code. The bot would ask again. It needs six digits, and the first can't be 0.")
        return
    print(f"PIN code: {pin}")
    if place:
        fits, why = pin_fits(pin, place, place if said(place) in STATE_OF else "")
        print(why + ("" if fits else ". The bot would ask again." if fits is False else ": the program doesn't know this place."))


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = parser.add_subparsers(dest="command", required=True)
    p = sub.add_parser("pin", help="check a spoken PIN code (free, no key)")
    p.add_argument("words", help="the PIN code as someone would say it, in quotes")
    p.add_argument("--place", default="", help="the city or state it should belong to")
    m = sub.add_parser("make-sample", help="voice the sample customers with Timbre 3")
    m.add_argument("--customers", type=Path, default=HERE / "sample_customers.json")
    m.add_argument("--out", type=Path, default=HERE / "sample_customers")
    m.add_argument("--force", action="store_true", help="replace the sample that comes with this cookbook")
    c = sub.add_parser("call", help="make the practice calls. No phone rings")
    c.add_argument("--deliveries", type=Path, default=HERE / "deliveries.json")
    c.add_argument("--customers", type=Path, default=HERE / "sample_customers.json")
    c.add_argument("--audio", type=Path, default=HERE / "sample_customers", help="folder with DELIVERY_ID/turn_N.wav")
    c.add_argument("--script", type=Path, default=HERE / "call_script.json")
    c.add_argument("--only", default="", help="make just this delivery's call")
    c.add_argument("--text", action="store_true", help="use the customers' words as text: no Prisma, no Timbre")
    c.add_argument("--llm", action=argparse.BooleanOptionalAction, default=True,
                   help="--no-llm replays --replay instead of asking Evon (free)")
    c.add_argument("--replay", type=Path, default=HERE / "sample_evon_turns.json")
    c.add_argument("--fresh", action="store_true", help="pay again for answers that an earlier run already saved")
    c.add_argument("--out", type=Path, default=HERE / "out")
    args = parser.parse_args()
    if args.command == "pin":
        check_pin(args.words, args.place)
    elif args.command == "make-sample":
        keep_sample(args.out, HERE / "sample_customers", args.force)
        try:
            make_sample(args.customers, args.out)
        except PermissionError as err:
            raise ValueError(f"{err.filename} is open in another program. Close it and run again.") from None
    else:
        make_calls(args)


if __name__ == "__main__":
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")  # Hindi in a file or a pipe on Windows
    run(main)
```

</details>
