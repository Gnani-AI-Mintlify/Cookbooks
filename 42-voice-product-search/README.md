# Voice search for a product catalogue

> **Reading this in VS Code, Notepad or TextEdit?** You're looking at the raw text, full of symbols like `#`, `**`, `|` and `` ``` ``. In **VS Code**, press **Ctrl + Shift + V** (Mac: **Cmd + Shift + V**) to see the formatted page, with real headings, bold text, tables and clickable links. On GitHub the page is formatted automatically.

Let shoppers say what they want in a shopping app, in Hindi, English or a mix, and find the right product even when the brand name is unusual, misheard or written in the other script, with a spoken answer and the price.

> **Hear the result first:** open [sample.mp3](sample.mp3). It is 47 seconds: Sunita asks for "गरौंदा आटा" and the app answers with the full name, the pack size and "दो सौ पैंतालीस रुपये"; Rohit asks for Krunchoo masala chips; Arjun asks in English for Freshora toothpaste; Sunita says just "ज़ायकेदार मसाला" and the app asks which of the two Zaykedar masalas she means; Rohit asks for a mobile charger, which the shop doesn't sell, and the app says so.

| | |
|---|---|
| **Time needed** | About 20 minutes the first time |
| **Cost** | About ₹0.29 to run the sample (29 seconds of audio listened to, 702 characters spoken). The test in [Step 4](#step-4-test-it-for-free) is free. |
| **Difficulty** | Intermediate. No coding, but you write your products in a settings file. |
| **Language of the sample** | Hindi, written in Hindi script (देवनागरी), with English brand names. One shopper searches in English. See [Which languages does this work with?](#which-languages-does-this-work-with) |
| **What else you need** | Nothing for the first run: it uses ready-made recordings, **no microphone**. For your own recordings: the free tool ffmpeg to convert them ([how](#use-your-own-recordings)). |

## Contents

1. [What this does, in plain words](#what-this-does-in-plain-words)
2. [Which languages does this work with?](#which-languages-does-this-work-with)
3. [What's in this folder](#whats-in-this-folder)
4. [Before you start (one time only)](#before-you-start-one-time-only)
5. [How to copy the commands in this guide](#how-to-copy-the-commands-in-this-guide)
6. [Run it, step by step](#run-it-step-by-step)
7. [Make it your own](#make-it-your-own)
8. [Use it in your app](#use-it-in-your-app)
9. [If something goes wrong](#if-something-goes-wrong)
10. [How it works, in one picture](#how-it-works-in-one-picture)
11. [For developers: how the code works](#for-developers-how-the-code-works)
12. [Privacy](#privacy)
13. [Cost](#cost)
14. [Next steps](#next-steps)

## What this does, in plain words

It is built for a made-up neighbourhood supermarket in Nagpur, Sitabuldi Super Bazaar, which delivers groceries through its own phone app. Many of its customers would rather tap a microphone and say "शुद्धिका घी दिखाइए" ("show me Shuddhika ghee") than type it. The trouble is the brand names. A speech-to-text service has never heard of a local brand like "Shuddhika" or "Krunchoo", so it writes down something close but wrong ("शुद्धी का", "Crunchy"), and a normal search box then finds nothing. This program fixes that in two ways at once.

**You give it two things:**

| What | What's in it | Example |
|---|---|---|
| **The catalogue** ([catalogue.json](catalogue.json)) | Every product: its brand and full name in English letters and in Hindi script, the pack size as it is said aloud, and the price. | `"brand": "Shuddhika", "brand_hi": "शुद्धिका", "name": "Shuddhika Desi Ghee"`, `"price": 615` |
| **The spoken searches** | One short recording per search, like the moment a shopper holds the microphone button and speaks. Ten made-up sample searches are included, so you don't need any for the first run. | `q02.wav` says "शुद्धिका घी दिखाइए" |

**For each search, it:**

| Step | What happens | Which Gnani service does it |
|---|---|---|
| 1. **Listens** | Writes down what the shopper said, as they say it. It is told every brand name in the catalogue in advance as **keyterms** (words to expect), so it spells "Shuddhika" and "Krunchoo" the way your catalogue does. It uses settings made for short commands, so it knows a search is over after a third of a second of quiet. | **Prisma**, Gnani's speech-to-text service (it turns speech into written text), in its live (**realtime**) form |
| 2. **Finds the product** | Compares what was heard with every product name, by sound rather than by spelling, in both Hindi and English script. "Fresho toothpaste", "फ्रेशोरा टूथपेस्ट" and "Freshora toothpaste" all find the same product. | Your computer |
| 3. **Decides** | **Found** one product, **ask which** when two products fit equally well (the shopper said only the brand), or **not found**. | Your computer |
| 4. **Answers aloud** | Says the full product name, the pack size and the price in Hindi words, then asks "कार्ट में डाल दूँ?" ("Shall I add it to the cart?"). | **Timbre 3**, Gnani's text-to-speech service (it turns written text into speech) |

**Two safety nets, not one.** Keyterms make Prisma spell the brand right. The sound-based match finds the product even when it doesn't. On the sample, Prisma spelled every brand right with keyterms; without them it misspelled six of the nine brands, and the match still found all of them ([Step 7](#step-7-optional-compare-without-keyterms) shows this).

**Prices are never guessed.** The price in the answer comes straight from your catalogue and is turned into Hindi words by fixed rules (615 becomes "छह सौ पंद्रह रुपये"), not by an AI model.

**You get:**

| You get | What it is |
|---|---|
| **results.json** | For every search: what was heard, the result, the products that fit best with their scores, and whether it was the expected answer. |
| **The spoken answers** (`replies/`) | One clip per answer. An answer that has been said before is reused, so each product's answer is paid for once. |
| **session.wav** | Every search followed by its answer, as the shoppers would hear it. |

The matching happens on your computer with plain rules, so a search is matched in a few milliseconds and costs nothing beyond listening to it.

## Which languages does this work with?

The words come from your shoppers, and Prisma writes them down in the language you set in [catalogue.json](catalogue.json). The answers are spoken in Hindi, from your catalogue's Hindi names.

| Set `language_code` in [catalogue.json](catalogue.json) to | For shoppers who speak | What to expect |
|---|---|---|
| `hi-IN` | **Hindi, with English brand and product words** | **Recommended.** This is what the sample uses and what was tested. Hindi comes back in Hindi script and English words mostly in English letters ("Sparkleen detergent powder", "mobile का charger"). The match handles both, and the English-only searches in the sample came through too. |
| `en-IN` | **Only English** | **Not tested.** The match works on English letters. The spoken answers are still in Hindi, because the fixed words in them ("कार्ट में डाल दूँ?") are written in Hindi inside the program. |
| `mr-IN` (Marathi) | **Marathi** | **Not tested.** Marathi is written in the same script as Hindi, so the match should work. Add Marathi spellings of your products as `aliases`. The answers stay in Hindi. |
| `ta-IN`, `bn-IN`, `te-IN` and the other Indian languages | **Tamil, Bengali, Telugu and others** | **Not tested, and limited.** The match only turns Hindi script into English letters. Words that Prisma writes in Tamil, Bengali or another script are only matched if you list them exactly as `aliases`. |

Prisma's live service takes **one language per connection**, so `language_code` is a single code. For Hindi-English shoppers, `hi-IN` already handles the mix.

**Why is the sample in Hindi?** Most shoppers in Nagpur speak Hindi or Marathi and say brand names the English way. Hindi with English brand names is how people really search there, and it is the hardest case for a plain search box, because the same product can come back in two scripts.

**Why Hindi script, and not English letters?** Write the Hindi names (`name_hi`, `brand_hi`, `size_hi`) in Hindi script. Timbre 3 reads them aloud in the answers, and Hindi typed in English letters ("Shuddhika Desi Ghee" in `name_hi`) may be read like English and sound wrong. The English names go in `name` and `brand`. **Hindi typed in English letters is not recommended, and not tested.**

> **Tip: typing in Hindi script without a Hindi keyboard.** Use [Google Input Tools](https://www.google.com/inputtools/try/) or the Hindi keyboard built into Windows, Mac or your phone. You type `shuddhika` in English letters and it turns into `शुद्धिका` as you go. Paste the result into [catalogue.json](catalogue.json).

## What's in this folder

| File | What it is | Do you need to change it? |
|---|---|---|
| [search_by_voice.py](search_by_voice.py) | **The program itself.** You run this. | No |
| [dry_run.py](dry_run.py) | **The free tester.** Runs the program against a pretend Gnani service, so nothing is charged ([Step 4](#step-4-test-it-for-free)). | No |
| [catalogue.json](catalogue.json) | **The catalogue:** 24 made-up grocery products with made-up brand names and prices, and the shop's settings. | **Yes**, for your own products ([how](#write-your-own-catalogue)) |
| [sample_searches.json](sample_searches.json) | **The ten sample searches, word for word**, who says each one, and the answer each one should give. | No |
| `sample_recordings/` | **The ten sample searches as recordings**, 16 kHz mono like a phone's microphone, with a little room noise. Sunita, Rohit and Arjun are Timbre 3 voices, not real people. | No. Use your own recordings instead ([how](#use-your-own-recordings)) |
| [.env.example](.env.example) | **A template for your private API key.** You copy it to a file called `.env`. | **Yes, once** ([Step 3](#step-3-add-your-api-key)) |
| [requirements.txt](requirements.txt) | The list of Python add-ons this program needs. | No |
| [sample.mp3](sample.mp3) | What the result sounds like, so you know what to expect. | No |
| `out/` | Appears after your first run. The results, the spoken answers and `session.wav` are saved here. | No |
| `.venv/` | Appears after [Step 1](#step-1-make-a-private-python-space). Python's private copy of the add-ons. | No |

**Everything you need is in this folder.** You don't need any other folder or download besides Python, the add-ons from [Step 2](#step-2-install-the-add-ons) and your API key.

## Before you start (one time only)

You need three things. If you have already done this for another cookbook, skip to [How to copy the commands](#how-to-copy-the-commands-in-this-guide).

### 1. Python 3.11 or newer

Python is the language this program is written in.

- **Windows:** download it from [python.org/downloads](https://www.python.org/downloads/). When the installer opens, **tick "Add python.exe to PATH"** at the bottom before you click **Install**.
- **Mac:** download it from [python.org/downloads](https://www.python.org/downloads/) and run the installer.

### 2. A Gnani API key

This is a password that lets the program use Gnani's services and bills your account. Sign up at [app.gnani.ai](https://app.gnani.ai) and copy your key. It starts with `vach_`.

### 3. A terminal open in this folder

A **terminal** is a window where you type commands.

- **Windows:** open this folder (`42-voice-product-search`) in File Explorer. Click the address bar at the top, type `powershell` and press **Enter**. A blue or black window opens, already inside this folder.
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

### 4. Later: your own search recordings

To try your own voice or your shoppers', you need short recordings of people saying what they want to buy. See [Use your own recordings](#use-your-own-recordings). **You don't need any for the first run.**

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

This runs the whole program against a pretend version of Gnani's services. **Nothing is sent and nothing is charged.** It tells you how many characters and seconds of audio a real run would bill.

**Where to type this:** in the same terminal, with the line starting `(.venv)`. If you closed the window, open a new terminal in this folder ([how](#3-a-terminal-open-in-this-folder)) and run [Step 1b](#step-1-make-a-private-python-space) first.

**Windows:**

```powershell
python dry_run.py search_by_voice.py search --out out/test_search
```

**Mac:**

```bash
python3 dry_run.py search_by_voice.py search --out out/test_search
```

**You should see** a line per search, then a summary. It takes about 40 seconds, because the recordings are played to the pretend service at normal speed, like a real microphone:

```text
Sitabuldi Super Bazaar, Nagpur: 24 products, 41 keyterms. Listening to 10 searches in one prisma-v3.0 session:
  q01   319ms  यह ड्राई रन का नमूना ट्रांसक्र -> not found  -                                            wrong
  q02   334ms  यह ड्राई रन का नमूना ट्रांसक्र -> not found  -                                            wrong
  ...
  q10   287ms  यह ड्राई रन का नमूना ट्रांसक्र -> not found  -                                            right
Saved results.json, session.wav and the replies to out\test_search. 1/10 searches gave the expected result. Median answer time: 319 ms after the shopper stopped. Billable characters: 82. Audio streamed to Prisma: 29.0 s
[dry run] 2 request(s), 82 billable characters, 29.0 s of audio streamed to Prisma
```

(On a Mac the folder is shown as `out/test_search`.)

In a test run, the pretend Prisma hears the same Hindi placeholder sentence for every search (`यह ड्राई रन का नमूना ट्रांसक्रिप्ट है।`, "this is a dry run sample transcript"). No product is called that, so **every search comes out `not found`, and nine are marked `wrong`. That's expected.** The tenth is `right` only because that search (a mobile charger) really should find nothing. The answers in `out/test_search` are beeps. What the test does check is your [catalogue.json](catalogue.json), every recording and the output files. `29.0 s` is what a real run would send to Prisma, and `82 billable characters` is the one "not found" answer the pretend run needed. A real run has more answers to say.

### Step 5: Run the sample searches for real

**Where to type this:** in the same terminal window as Steps 1 to 4. Check the line still starts with `(.venv)`. If you closed the window, open a new terminal in this folder ([how](#3-a-terminal-open-in-this-folder)) and run [Step 1b](#step-1-make-a-private-python-space) first.

The ten sample recordings are already in `sample_recordings/`, so you can go straight to searching:

**Windows:**

```powershell
python search_by_voice.py search
```

**Mac:**

```bash
python3 search_by_voice.py search
```

This takes under a minute and costs about ₹0.29. **You should see** one line per search, with what Prisma heard and what was found:

```text
Sitabuldi Super Bazaar, Nagpur: 24 products, 41 keyterms. Listening to 10 searches in one prisma-v3.0 session:
  q01   614ms  गरौंदा आटा। पाँच किलो वाला।    -> found      atta-gharonda                                right
  q02   644ms  शुद्धिका घी दिखाइए।            -> found      ghee-shuddhika                               right
  q03   683ms  क्रंचू के मसाला वाले chips।    -> found      chips-krunchoo-masala                        right
  q04   641ms  Sparkleen detergent powder।    -> found      detergent-sparkleen                          right
  q05   544ms  Freshora toothpaste।           -> found      toothpaste-freshora                          right
  q06   714ms  Glowmist नीम face wash।        -> found      facewash-glowmist                            right
  q07   860ms  पहाड़ी पत्ती चाय।              -> found      tea-pahadipatti                              right
  q08   603ms  ज़ायकेदार मसाला।               -> ask which  masala-zaykedar-garam, masala-zaykedar-chhol right
  q09   635ms  Biskoot King बिस्कूट।          -> found      biscuit-biskootking                          right
  q10   545ms  mobile का charger।             -> not found  -                                            right
Saved results.json, session.wav and the replies to C:\...\42-voice-product-search\out\search. 10/10 searches gave the expected result. Median answer time: 641 ms after the shopper stopped. Billable characters: 702. Audio streamed to Prisma: 29.0 s
```

**How to read a search line:**

| Part | What it means |
|---|---|
| `q02` | The search: the recording's file name. |
| `644ms` | How long after the shopper stopped speaking the words came back from Prisma. |
| `शुद्धिका घी दिखाइए।` | What Prisma heard (the start of it). |
| `found` | One product fits. `ask which` means two or three fit equally well, and the answer asks the shopper to choose. `not found` means nothing fits well enough. |
| `ghee-shuddhika` | The product's `id` in [catalogue.json](catalogue.json). |
| `right` | The result is the one [sample_searches.json](sample_searches.json) expects. Only shown for the sample searches. |

All ten searches gave the expected result. With the keyterms, Prisma spelled every brand exactly as the catalogue does: the Hindi ones in Hindi script (गरौंदा, शुद्धिका, क्रंचू, ज़ायकेदार) and Sparkleen, Freshora, Glowmist and Biskoot King in English letters, even though Rohit said "Sparkleen" and "Biskoot King" in a Hindi sentence. Words came back about two thirds of a second after each shopper stopped speaking. "ज़ायकेदार मसाला" names a brand with two masalas, so the answer lists both and asks which one. The answer to the mobile charger asks the shopper to say the brand name again, because the program can't tell a product the shop doesn't sell from a brand it didn't catch.

### Step 6: Listen to the answers and read the results

Open the `out` folder inside this folder, then the `search` folder. You'll find:

| File | What it is | How to open it |
|---|---|---|
| **session.wav** | All ten searches, each followed by the app's spoken answer. 90 seconds. | Double-click to play. It should sound like [sample.mp3](sample.mp3). |
| **replies/** | One clip per answer (`reply_001.wav` …), each about 5 seconds, and `manifest.json`, which remembers which words each clip says. | Double-click any clip to play. |
| **results.json** | Every search in full: what was heard, the result, the three best-fitting products with their scores, the answer, and how fast it was. | Any text editor. |
| **heard.json** | Just what Prisma heard, so you can match again for free ([Step 8](#step-8-optional-match-again-for-free)). | Any text editor. |

Here is one search from `results.json`:

```text
{
  "id": "q01",
  "heard": "गरौंदा आटा। पाँच किलो वाला।",
  "answer_ms": 614,
  "result": "found",
  "products": ["atta-gharonda"],
  "top": [[0.82, "atta-gharonda"], [0.0, "toothpaste-freshora"], [0.0, "tea-pahadipatti"]],
  "expected": "atta-gharonda",
  "right": true,
  "reply": "गरौंदा चक्की आटा, पाँच किलो, दो सौ पैंतालीस रुपये। कार्ट में डाल दूँ?",
  "reply_file": "reply_001.wav"
}
```

`top` is each product's score from 0 to 1. Sunita said the brand and "आटा" but not "चक्की", so the atta scores 0.82, not 1. "पाँच किलो वाला" (the five-kilo one) is left out of the score, because sizes and words like "वाला" don't name a product. A size is only used to choose between products that match equally well, such as the 5 kg and 10 kg packs of one atta. Every other product scores 0, so there is no doubt. A product needs 0.6 to be offered.

> If the Hindi text looks like strange symbols in Notepad, open the file in VS Code instead. The file itself is fine.

### Step 7 (optional): Compare without keyterms

To see what the keyterms do, run the same searches without them. The `--replies` part reuses the answers from Step 5, so this costs only the listening, about ₹0.16:

**Windows:**

```powershell
python search_by_voice.py search --no-keyterms --out out/no_keyterms --replies out/search/replies
```

**Mac:**

```bash
python3 search_by_voice.py search --no-keyterms --out out/no_keyterms --replies out/search/replies
```

**You should see:**

```text
Sitabuldi Super Bazaar, Nagpur: 24 products, no keyterms. Listening to 10 searches in one prisma-v3.0 session:
  q01   639ms  गरौंदा आटा। पाँच किलो वाला।    -> found      atta-gharonda                                right
  q02   639ms  शुद्धी का घी दिखाइए।           -> found      ghee-shuddhika                               right
  q03   661ms  Crunchy के मसाला वाले chips।   -> found      chips-krunchoo-masala                        right
  q04   644ms  Sparkleen detergent powder।    -> found      detergent-sparkleen                          right
  q05   577ms  Fresho toothpaste।             -> found      toothpaste-freshora                          right
  q06   632ms  Glow Mist नीम face wash।       -> found      facewash-glowmist                            right
  q07   634ms  पहाड़ी पत्ती चाय।              -> found      tea-pahadipatti                              right
  q08   617ms  जायकेदार मसाला।                -> ask which  masala-zaykedar-garam, masala-zaykedar-chhol right
  q09   666ms  Biscuit King biscuit।          -> found      biscuit-biskootking                          right
  q10   634ms  मोबाइल का चार्जर।              -> not found  -                                            right
Saved results.json, session.wav and the replies to out\no_keyterms. 10/10 searches gave the expected result. Median answer time: 639 ms after the shopper stopped. Billable characters: 0. Audio streamed to Prisma: 29.0 s
```

Without keyterms, Prisma wrote six of the nine brands differently from the catalogue: "शुद्धी का" for Shuddhika, "Crunchy", "Fresho", "Glow Mist", "जायकेदार" (without the dot) and "Biscuit King". A plain text search would have found none of those six. The sound-based match found all ten anyway, because it compares how words sound, joins split words ("Glow Mist") and ignores small spelling slips. Keyterms are still worth sending: they keep the scores higher ("शुद्धी का घी" scored 0.72 against 0.82 for "शुद्धिका घी") and keep the brand spelled the way your catalogue and your sales reports spell it. Keyterms made no difference to speed.

### Step 8 (optional): Match again for free

If you change the catalogue, for example to add an alias, you don't need to send the audio again. This matches what Prisma already heard (saved in `out/search/heard.json`) against your new catalogue, and only pays for answers that have changed:

**Windows:**

```powershell
python search_by_voice.py search --reuse-heard
```

**Mac:**

```bash
python3 search_by_voice.py search --reuse-heard
```

**You should see** `Reusing what Prisma heard from heard.json (no audio streamed).`, then the same search lines as Step 5, ending with `Audio streamed to Prisma: 0.0 s`.

### Step 9 (optional): Make the sample searches again

You only need this if you change [sample_searches.json](sample_searches.json). Timbre 3 speaks every search in the shopper's voice, adds a little quiet before and after, and adds light room noise. It costs about ₹0.04 (205 characters). Save them to a new folder, so the recordings that come with this cookbook in `sample_recordings/` stay as they are.

**9a. Make the recordings:**

**Windows:**

```powershell
python search_by_voice.py make-sample --out out/sample_recordings
```

**Mac:**

```bash
python3 search_by_voice.py make-sample --out out/sample_recordings
```

**You should see:**

```text
  q01  sunita   3.4s  गरौंदा आटा, पाँच किलो वाला
  q02  sunita   2.9s  शुद्धिका घी दिखाइए
  ...
  q10  rohit    2.7s  मोबाइल का चार्जर
Saved 10 searches to out\sample_recordings. Billable characters: 205
```

If you leave out `--out`, the program stops before it sends anything and says `sample_recordings is the sample that comes with this cookbook, so it was not replaced`. To replace the sample on purpose, add `--force`.

**9b. Search with the new recordings:**

**Windows:**

```powershell
python search_by_voice.py search --audio out/sample_recordings --out out/search_new
```

**Mac:**

```bash
python3 search_by_voice.py search --audio out/sample_recordings --out out/search_new
```

## Make it your own

### Write your own catalogue

Open [catalogue.json](catalogue.json) in any text editor (Notepad, TextEdit, VS Code) and change it to your products.

> **Save it as plain text, UTF-8.** Notepad and VS Code do this by default. **In TextEdit (Mac), first choose Format > Make Plain Text**, or the program can't read the file.

The file has two parts: **the settings at the top**, and **the products** (`products`), one entry per product.

#### The settings at the top

| Setting | What it means | Example from the sample |
|---|---|---|
| `store` | The shop's name. Shown when the program starts. | `"Sitabuldi Super Bazaar, Nagpur"` |
| `language_code` | The language your shoppers speak. One code only. | `"hi-IN"`. See [Which languages does this work with?](#which-languages-does-this-work-with) |
| `reply_voice` | The voice that answers. | `"Shivani"`. See [the 13 voices](#the-13-voices) |
| `reply_language` | The language Timbre 3 speaks the answers in. Leave it as `hi-IN`, because the answers are written in Hindi. | `"hi-IN"` |
| `keyterms` | Extra words for Prisma to expect, like your shop's own name. Every brand in the catalogue is added for you, in both scripts. Up to 200 in all. Optional. | `["सीताबर्डी सुपर बाज़ार"]` |

#### Each product

| Field | What it means | Rules |
|---|---|---|
| `id` | A short name for the product, like your stock code. It is what `results.json` reports. | **Needed.** Every product needs a different one. |
| `brand` | The brand in English letters. | **Needed.** It becomes a keyterm. |
| `brand_hi` | The brand in Hindi script, as people say it. | Optional, but recommended. It becomes a keyterm too. |
| `name` | The full product name in English letters, brand first. | **Needed.** It is matched against what was heard. |
| `name_hi` | The full product name in Hindi script. | **Needed.** It is matched against what was heard, and it is what the answer says aloud. |
| `size_hi` | The pack size as it is said aloud, in words. | Optional. Write it in words ("पाँच किलो", "डेढ़ सौ ग्राम"), because it is read out as written. |
| `price` | The price in rupees. | **Needed.** A number without quotes, like `245`. Prices up to ₹999 are said in Hindi words; bigger ones are read as digits. |
| `aliases` | Other names people use for it, in any script. | Optional. A list in square brackets, like `["Daily Dhaara Curd"]`. |

#### Example: one product, explained

The left side is exactly what's in [catalogue.json](catalogue.json). The right side (after `->`) is an explanation and is **not** part of the file. In the real file each product is on one line; here it is spread out so there is room to explain.

```text
{"id": "curd-dailydhaara",                   -> what results.json calls it
 "brand": "Daily Dhaara",                    -> a keyterm, and how it's written in English
 "brand_hi": "डेली धारा",                     -> a keyterm, and how it's written in Hindi
 "name": "Daily Dhaara Dahi",                -> matched against what was heard
 "name_hi": "डेली धारा दही",                  -> matched, and said in the answer
 "size_hi": "चार सौ ग्राम",                   -> said in the answer: "four hundred grams"
 "price": 45,                                -> said as "पैंतालीस रुपये"
 "aliases": ["Daily Dhaara Curd"]},          -> someone who says "curd" finds it too
```

Because the shop also sells Daily Dhaara milk, a shopper who says just "डेली धारा" gets "दो चीज़ें मिलीं: डेली धारा टोंड दूध और डेली धारा दही। कौन सी चाहिए?" ("Found two things: ... Which one do you want?").

#### A blank template to start from

Copy this into [catalogue.json](catalogue.json) (replacing everything), then replace each part in capitals. To add a product, copy a line from `{"id": ...` to its closing `}`, put a comma after the previous one, and give it a new `id`.

```json
{
  "store": "YOUR SHOP NAME",
  "language_code": "hi-IN",
  "reply_language": "hi-IN",
  "reply_voice": "Shivani",
  "keyterms": ["YOUR SHOP NAME"],
  "products": [
    {"id": "PRODUCT-1", "brand": "BRAND", "brand_hi": "BRAND IN HINDI", "name": "BRAND PRODUCT NAME", "name_hi": "PRODUCT NAME IN HINDI", "size_hi": "PACK SIZE IN WORDS", "price": 100},
    {"id": "PRODUCT-2", "brand": "BRAND", "brand_hi": "BRAND IN HINDI", "name": "BRAND PRODUCT NAME", "name_hi": "PRODUCT NAME IN HINDI", "size_hi": "PACK SIZE IN WORDS", "price": 100, "aliases": ["ANOTHER NAME"]}
  ]
}
```

**Keep the punctuation exactly like the example:** quotes around every piece of text, a comma between items, and no comma after the last item in a list. If you break this, the program stops with a message like `Expecting ',' delimiter: line 12 column 5`, which tells you the line to look at.

#### Check your catalogue for free

Run the free test from [Step 4](#step-4-test-it-for-free) again. It reads and checks every product before anything else, and stops with a clear message if something is wrong.

#### Try a search on your catalogue

The sample searches ask for the sample products, so with your own catalogue they will mostly say `not found` (the `right`/`wrong` marks are only for the sample). Record a few searches of your own products ([how](#use-your-own-recordings)), then run:

**Windows:**

```powershell
python search_by_voice.py search --audio my_searches --out out/my_search
```

**Mac:**

```bash
python3 search_by_voice.py search --audio my_searches --out out/my_search
```

Then open `out/my_search/results.json` and look at `heard` and `top` for any search that went wrong. If Prisma wrote a product a way the match didn't expect, add that spelling to the product's `aliases`, and match again for free with `--reuse-heard --out out/my_search` ([Step 8](#step-8-optional-match-again-for-free)).

### Use your own recordings

1. **Record one short search per file**, the way a shopper would: tap, say the product, stop. The phone's voice recorder is fine.
2. **Convert each one** to the format below.
3. **Put them all in one folder** inside this folder, for example `my_searches/`.
4. **Run** the command in [Try a search on your catalogue](#try-a-search-on-your-catalogue).

| Rule | Example |
|---|---|
| **File type** | WAV |
| **Channels** | Mono (one channel) |
| **Sound quality** | 16-bit, at 16,000 Hz (16 kHz) |
| **Name** | Anything ending in `.wav`, like `atta_sunita.wav`. The name is how the search is reported. |
| **Length** | A few seconds. Each search is a separate short recording. |

To convert a phone recording, install the free tool [ffmpeg](https://ffmpeg.org/download.html) and run this (the same command on Windows and Mac, in the folder where the recording is):

```bash
ffmpeg -i search1.m4a -ac 1 -ar 16000 search1.wav
```

### Change the sample searches

[sample_searches.json](sample_searches.json) is what the made-up shoppers say. `make-sample` voices it ([Step 9](#step-9-optional-make-the-sample-searches-again)), and `search` checks its results against `expect`.

| Field | What it means |
|---|---|
| `noise_db` | How loud the room noise is, from -80 (almost silent) to -20 (very noisy). The sample uses -46, a quiet room with a fan. |
| `shoppers` | Each shopper's `voice` (one of [the 13 voices](#the-13-voices)) and `language` (`hi-IN` or `en-IN`). |
| `searches` | Each search: `id` (the recording's name), `shopper`, `text` (exactly what they say) and `expect`. |
| `expect` | The right result: a product `id`, a list of ids when the app should ask which one, or `null` when the shop doesn't sell it. |

What the sample searches test:

| Search | Shopper (voice) | What it tests |
|---|---|---|
| **q01** "गरौंदा आटा, पाँच किलो वाला" | Sunita (Kalpana) | A made-up brand, plus a pack size that must not confuse the match. |
| **q02** "शुद्धिका घी दिखाइए" | Sunita | A brand that sounds like two Hindi words ("शुद्धी का"). |
| **q03** "क्रंचू के मसाला वाले चिप्स" | Rohit (Harshad) | Two products of one brand; the flavour decides. |
| **q04** "स्पार्कलीन डिटर्जेंट पाउडर" | Rohit | An English-style brand said in Hindi; the shop also sells Sparkleen floor cleaner. |
| **q05** "Freshora toothpaste" | Arjun (Devansh) | A search in English. |
| **q06** "Glowmist neem face wash" | Arjun | A brand that is easy to split ("Glow Mist") and a name that is easy to join ("facewash"). |
| **q07** "पहाड़ी पत्ती चाय" | Sunita | A Hindi brand with a dotted letter (ड़). |
| **q08** "ज़ायकेदार मसाला" | Sunita | Only the brand: the app should ask which of two masalas. |
| **q09** "बिस्कूट किंग बिस्कुट" | Rohit | A brand that is a misspelling of a common word ("biscuit"). |
| **q10** "मोबाइल का चार्जर" | Rohit | Something the shop doesn't sell: the app should say so, not guess. |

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

You can listen to the voices in the Gnani docs at [docs.gnani.ai](https://docs.gnani.ai). For the app's answers, pick a calm, clear voice: the shopper hears it after every search.

### Add feelings with audio tags

The answers use one tag: "माफ़ कीजिए, यह सामान हमारे पास नहीं मिला। `<pauses>` ब्रांड का नाम एक बार फिर बोलिए।" gives the shopper a moment before the request to try again. You can also use tags in [sample_searches.json](sample_searches.json) to change how a shopper speaks. The effect lasts until the next tag or the end of the line.

**Only these 13 tags work:**

| Kind | Tags |
|---|---|
| Laughter | `<giggle>` `<laugh>` |
| Breath | `<sigh>` `<exhales>` `<sniffles>` `<yawns>` `<coughs>` `<clears throat>` |
| Voice | `<whispers>` `<shouting>` `<excited>` |
| Pace | `<slow>` |
| Silence | `<pauses>` (about half a second) |

If you make a typo like `<wisper>`, the program stops and tells you **before anything is charged**. Tags count as characters you pay for, angle brackets included.

### Prisma tips for voice search

- **Send every brand as a keyterm, in both scripts.** With them, Prisma spelled all nine sample brands exactly as the catalogue does; without them, six came back different. Common words like "आटा", "चाय" or "toothpaste" don't need to be keyterms: Prisma knows them.
- **Keep the short-command settings.** A search is two to five words. Ending a search after 300 milliseconds of quiet (`x-min-silence-ms`) gave words back about 0.64 seconds after each shopper stopped. The default, 500 milliseconds, waits a fifth of a second longer before it closes each search.
- **Expect English words in English letters, and sometimes not.** In `codemix`, "Sparkleen detergent powder" and "mobile का charger" came back in English letters, but without keyterms the same charger search came back as "मोबाइल का चार्जर". The match handles both, so you don't need to list both spellings.
- **Brands that sound like Hindi words get split.** "Shuddhika" came back as "शुद्धी का" (Shuddhi's) without keyterms. The match joins neighbouring words to catch this, but a keyterm prevents it.
- **Searches without a brand are normal too.** For "आटा", "साबुन", "बर्तन धोने का साबुन" or "toothpaste", the app offers what the shop sells of that kind, and asks which one if there are several. "Colgate toothpaste" stays `not found`, because another brand is not what the shopper asked for, and so does "आलू", because aloo bhujia is not potatoes.
- **Brand-only searches are normal.** People say "ज़ायकेदार मसाला" without the flavour. Asking which one is better than guessing; the sample's answer lists both.
- **The live service takes one language per connection.** `hi-IN` with `codemix` already covers shoppers who mix Hindi and English.

## Use it in your app

- **Record while the shopper holds the microphone button**, at 16 kHz mono, and send the sound to Prisma as it is recorded, in 32-millisecond pieces (1,024 bytes). When they let go, send `{"type": "commit"}`, which tells Prisma the search is over without waiting for silence. `listen()` in [search_by_voice.py](search_by_voice.py) does exactly this with recordings. Your app server should open the connection, so your Gnani key never goes onto shoppers' phones.
- **Keep one connection open per shopper session**, not one per search. The sample's ten searches went through one connection. A connection lasts up to 15 minutes.
- **Make the spoken answers ahead of time.** Each product's "found" answer is always the same words, so render them once for your whole catalogue (the 24 sample products are 1,570 characters, about ₹0.28) and play the file from your app. Only "ask which" answers depend on the search.
- **More than about 100 brands?** Prisma takes up to 200 keyterms per connection. Send the brands of the section the shopper is browsing (groceries, personal care), and change them during the session with an `update_settings` message, as the **Hands-free data entry for field agents** cookbook does. This cookbook doesn't do that, and it is not tested here.

The matching itself is plain Python with no add-ons, so you can call it from your server for every search:

```python
cat = load_catalogue(Path("catalogue.json"))
keys = product_keys(cat)                      # once, when the catalogue changes
result = find("Fresho toothpaste", cat, keys) # for every search
# {'result': 'found', 'products': ['toothpaste-freshora'], 'top': [(1.0, 'toothpaste-freshora'), ...]}
```

## If something goes wrong

The program checks your files before it sends anything, so most mistakes cost nothing. Find the message you see:

| You see | What it means | How to fix it |
|---|---|---|
| `running scripts is disabled on this system` (Windows) | Windows blocks the activate command by default. | Run `Set-ExecutionPolicy -Scope Process Bypass`, answer `Y`, then run `.venv\Scripts\activate` again. This only affects the window you have open. |
| `python is not recognized` or the Microsoft Store opens (Windows) | Python isn't installed, or "Add python.exe to PATH" wasn't ticked. | Run the Python installer again, choose **Modify**, and tick **Add Python to environment variables**. Then close and reopen the terminal. |
| `command not found: python` (Mac) | A Mac calls it `python3`. | Use the **Mac** boxes in this guide, which all say `python3`. |
| `No module named 'dotenv'`, `No module named 'requests'` or `No module named 'websockets'` | The add-ons aren't installed, or `(.venv)` isn't active. | Run [Step 1b](#step-1-make-a-private-python-space), then [Step 2](#step-2-install-the-add-ons) again. |
| `Error: Set GNANI_API_KEY in your environment or in a .env file.` | The program can't find your key. | Check there is a file named exactly `.env` (not `.env.txt`) in this folder, with your key in it. See [Step 3](#step-3-add-your-api-key). |
| `Error: GNANI_API_KEY should start with vach_...` | The key was pasted with extra characters. | Open `.env` and make sure the line is `GNANI_API_KEY=vach_...` with no quotes or spaces. |
| `Timbre API returned 401` or `403` | The key is wrong or has expired. | Copy a fresh key from [app.gnani.ai](https://app.gnani.ai). |
| `Error: Prisma refused the stream with HTTP 401. Check GNANI_API_KEY.` (or `403`) | Prisma did not accept the key. | Check the key in `.env`, or copy a fresh one from [app.gnani.ai](https://app.gnani.ai). |
| `Error: Could not open the Prisma stream: ...` | The program couldn't reach Prisma. | Check your internet connection and try again. A company network may block live connections (WebSockets); try another network. |
| `Error: Prisma did not accept the stream: ...` or `Error: Prisma: ...` | Prisma turned down a setting or had a problem. The rest of the line says what. | If it mentions `language_code`, see [Which languages does this work with?](#which-languages-does-this-work-with). Otherwise wait a minute and try again. |
| `Error: Prisma closed the stream: ...` | The connection dropped part-way. | Run it again. |
| `Error: Missing field 'name_hi' in an input file. Check that file for a missing or misspelled name.` | A field the program needs is missing from [catalogue.json](catalogue.json) or [sample_searches.json](sample_searches.json), or is misspelled. | Compare your file with [Each product](#each-product) or [Change the sample searches](#change-the-sample-searches). |
| `Error: catalogue.json has no products. Add at least one under "products".` | The `products` list is empty. | Add a product, using the [blank template](#a-blank-template-to-start-from). |
| `Error: Product id 'atta-gharonda' is used twice in catalogue.json. Every product needs its own id.` | Two products have the same `id`. | Give each product a different `id`. |
| `Error: Product atta-gharonda: 'name_hi' is empty.` (or `'brand'`, `'name'`) | A needed name is `""`. | Fill it in. |
| `Error: Product atta-gharonda: 'price' must be a number in rupees, without quotes, like 245.` | The price is in quotes, zero or missing. | Write it as `"price": 245`. |
| `Error: Product curd-dailydhaara: 'aliases' must be a list of words in square brackets, ...` (or `'keyterms' in catalogue.json`) | The list is missing its square brackets, or has an empty `""` in it. | Write it as `"aliases": ["Daily Dhaara Curd"]`. |
| `Error: language_code 'hindi' in catalogue.json must be one language code: ...` | The language code is wrong, or lists two languages. | Use one code, like `hi-IN`. See [Which languages does this work with?](#which-languages-does-this-work-with) |
| `Error: reply_language in catalogue.json must be one of: ...` | `reply_language` is misspelled. | Use `hi-IN`. |
| `Error: 'Shivanee' (reply_voice in catalogue.json) is not a voice this cookbook uses. Choose one of: ...` | A voice is misspelled (in `reply_voice`, or a shopper's `voice`). | Use a name from [the 13 voices](#the-13-voices), exactly as written. |
| `Error: catalogue.json gives 205 keyterms (every brand in both scripts, plus 'keyterms'); Prisma takes up to 200. ...` | Too many brands for one connection. | Remove some `keyterms`, or see "More than about 100 brands?" in [Use it in your app](#use-it-in-your-app). |
| `Error: Search q05: shopper 'Arjun' is not in 'shoppers'. Use one of: sunita, rohit, arjun.` | A search names a shopper that isn't listed (capitals matter). | Use a name from `shoppers` in [sample_searches.json](sample_searches.json). |
| `Note: search q01 expects atta-gharunda, which is not in the catalogue, so it won't be marked right or wrong.` | A sample search expects a product that isn't in your catalogue. This is normal when you use your own catalogue with the sample searches. | Nothing. If you wrote the search yourself, check the spelling of the id, or use `null`. |
| `Error: Search id 'q01' is used twice in sample_searches.json.` or `Error: Search q01: 'text' is empty.` | A sample search is repeated or has no words. | Give each search its own `id` and some `text`. |
| `Error: 'noise_db' in sample_searches.json must be from -80 (almost silent) to -20 (very noisy).` | The noise level is out of range. | Use a number like `-46`. |
| `Error: Unknown audio tag(s) [...]` | A tag is misspelled or not supported. | Use only the [13 tags](#add-feelings-with-audio-tags). |
| `Error: Expecting ',' delimiter: line 12 column 5 ...` (or another `Expecting ...` message) | [catalogue.json](catalogue.json) or [sample_searches.json](sample_searches.json) has a punctuation mistake near that line: a missing comma or quote, or an extra comma after the last item. | Compare that line with the [blank template](#a-blank-template-to-start-from). |
| `'utf-8' codec can't decode byte` | The file was saved in another format. | Save it as UTF-8 (see the note in [Write your own catalogue](#write-your-own-catalogue)). |
| `Error: ...sample_recordings is missing. Run make-sample first, or pass --audio with your own folder.` | The recordings folder isn't there. | Check the folder name after `--audio`. |
| `Error: There are no .wav searches in ...my_searches. ...` | The folder has no `.wav` files. | Convert your recordings to WAV ([how](#use-your-own-recordings)). |
| `Error: search1.wav must be a 16-bit mono WAV at 16000 Hz. Convert it with ffmpeg first.` | The recording is stereo, or at another quality. | Convert it with the ffmpeg line in [Use your own recordings](#use-your-own-recordings). |
| `Error: could not read a WAV file (...). Use a 16-bit PCM .wav file.` | A file named `.wav` isn't really a WAV, for example a renamed M4A. | Convert it with ffmpeg ([how](#use-your-own-recordings)). |
| `Error: ...out\search\heard.json is missing. Run search once without --reuse-heard first.` | There is nothing saved to match again yet. | Run [Step 5](#step-5-run-the-sample-searches-for-real) first, or use the same `--out` as that run. |
| `Error: sample_recordings is the sample that comes with this cookbook, so it was not replaced. ...` | You ran `make-sample` without `--out`, and the sample recordings are already there. Nothing was sent or charged. | Add `--out out/sample_recordings` ([Step 9](#step-9-optional-make-the-sample-searches-again)). To replace the sample on purpose, add `--force`. |
| `Retrying (1 of 3): the API sent back empty audio` or `the API returned 429` | A temporary hiccup at Gnani's end while making an answer, or your key is busy with another program. | Nothing. The program tries again by itself. If all four tries fail, wait a minute and run it again: answers already made are kept and not paid for again. |
| `.env.txt` instead of `.env` (Windows) | Notepad added `.txt` when saving. | Run `ren .env.txt .env` in the terminal. |
| Every search says `not found` in a real run | Prisma's words don't look like any product, often because `language_code` doesn't match how shoppers speak. | Open `results.json` and read `heard`. See [Which languages does this work with?](#which-languages-does-this-work-with) |
| A search finds the wrong product, or says `ask which` when it shouldn't | Two products sound alike, or Prisma wrote the product in a way the match didn't expect. | Look at `heard` and `top` in `results.json`. Add Prisma's spelling to the right product's `aliases`, then match again for free ([Step 8](#step-8-optional-match-again-for-free)). |
| The answers sound wrong, or read Hindi like English | `name_hi` or `size_hi` is typed in English letters. | Write them in Hindi script. See [Which languages does this work with?](#which-languages-does-this-work-with) |

## How it works, in one picture

```mermaid
flowchart LR
  C[catalogue.json] --> K[keyterms:<br/>every brand,<br/>both scripts]
  A[a spoken search] --> P[Prisma realtime<br/>short-command<br/>settings]
  K --> P
  P --> T[the words heard]
  T --> S[sound keys:<br/>Hindi to English letters,<br/>consonants only]
  C --> S
  S --> M{best score}
  M -- one product --> F[found]
  M -- two fit equally --> W[ask which]
  M -- under 0.6 --> N[not found]
  F --> R[Timbre 3:<br/>name, size, price<br/>in Hindi words]
  W --> R
  N --> R
  R --> O[replies/<br/>session.wav<br/>results.json]
```

Reading it left to right:

1. **catalogue.json** holds every product, in English letters and Hindi script.
2. **Keyterms: every brand, both scripts.** The brands are sent to Prisma when the connection opens, so it expects them.
3. **A spoken search** is sent to Prisma as it is spoken.
4. **Prisma realtime, short-command settings.** Prisma decides the search is over after 300 milliseconds of quiet, or when the app says so.
5. **The words heard** come back about two thirds of a second after the shopper stops.
6. **Sound keys.** Every word, heard or in the catalogue, is turned into a rough "how it sounds" key: Hindi script becomes English letters, and only the consonants are kept. "Freshora", "Fresho" and "फ्रेशोरा" all come out close.
7. **Best score.** Each product gets a score from 0 to 1, mostly from its brand and then from the rest of its name.
8. **Found, ask which or not found.** One clear winner is found. Products that score within 0.1 of each other are offered as a choice, unless the shopper said a pack size that only one of them has. A search with no brand, like "आटा", offers every product of that kind. Otherwise, under 0.6, nothing is offered.
9. **Timbre 3** speaks the answer: the product's Hindi name, size and price, or the choice, or a request to try again.
10. **replies/, session.wav, results.json** are saved in `out/search/`.

## For developers: how the code works

Everything is in one file, [search_by_voice.py](search_by_voice.py). The main pieces:

| Part of the file | What it does |
|---|---|
| `timbre-client` block (top) | A small client for the Timbre 3 REST API, shared by every cookbook. It retries empty audio and fixes the WAV header. The same block is used in the other Timbre cookbooks, so if you change it, change it there too. Its `run()` and key checks are reused for Prisma. |
| [dry_run.py](dry_run.py) (separate file) | Swaps `requests.post` for a fake that returns a beep as long as the text, and `websockets.connect` for a fake Prisma stream with a simple loudness-based VAD that answers every segment with a fixed Hindi sentence. Runs `search_by_voice.py` unchanged, logs every request to `out/dry_run_requests.json` and prints the billable characters and seconds. |
| `ALLOWED_TAGS`, `check_tags()`, `check_voice()` | The 13 supported tags and the 13 voices, checked before any paid request. |
| `load_catalogue()`, `build_keyterms()`, `load_searches()` | Read and check both JSON files; build the keyterm list. |
| `make_sample()` | Voice each sample search with Timbre 3 at 16 kHz, pad it and add Gaussian noise. |
| `stream_headers()`, `listen()` | One Prisma realtime session for every search, at real-time pace, with timing per search. |
| `transliterate()`, `sound_key()`, `score()`, `product_keys()`, `find()` | The cross-script fuzzy match. |
| `rupees()`, `reply_text()`, `render()` | The answer text, with prices in Hindi words, and a cache of answer clips. |
| `search()`, `main()` | The commands, outputs and options. |

### The input

`catalogue.json` holds the settings and one entry per product:

```json catalogue.json
{"id": "ghee-shuddhika", "brand": "Shuddhika", "brand_hi": "शुद्धिका", "name": "Shuddhika Desi Ghee", "name_hi": "शुद्धिका देसी घी", "size_hi": "एक लीटर", "price": 615}
```

`sample_searches.json` is both the script `make-sample` voices and the ground truth `search` scores against: per search, `id`, `shopper`, `text` and `expect` (an id, a list of ids for "ask which", or `null`).

### The Prisma stream

```python
headers = {
    "x-api-key-id": key,
    "model": STT_MODEL,
    "language_code": cat["language_code"],
    "format": "codemix",            # English words stay in English letters; the match handles both scripts
    "x-sample-rate": str(RATE),
    # The docs' "IVR / short commands" preset ...
    "x-min-silence-ms": "300",
    "x-min-speech-ms": "100",
    "x-min-segment-ms": "100",
    "x-vad-threshold": "0.5",       # a phone held close in a quiet room: catch a soft voice
    "x-idle-timeout-sec": "60",
}
if keyterms:
    headers["keyterms"] = json.dumps(cat["all_keyterms"])  # JSON with non-ASCII escaped, as the docs ask
```

- `language_code` must be a single code. The realtime endpoint answers a comma-separated list with `Invalid language_code: exactly one locale is required`, so `load_catalogue()` rejects a list before connecting.
- Keyterms are the brands only (`brand` and `brand_hi`, de-duplicated, 41 for the sample), plus the catalogue's own `keyterms`. Generic words don't need biasing, and brands are what Prisma can't guess.
- `listen()` sends 1,024-byte frames on a 32 ms clock, so Prisma sees the same pacing as a live microphone, then `{"type": "commit"}` at the end of each clip. It waits for the transcript, plus 1 s of quiet, before the next search, so every transcript belongs to the search being streamed.
- `answer_ms` is measured from the moment the last loud frame (RMS over 400) is sent to the moment the transcript arrives. On the sample it is 544 to 860 ms, median 641 ms with keyterms and 639 ms without.

### The match

`sound_key()` turns one word into a spelling-proof key:

```python
w = re.sub(r"[^a-z]", "", transliterate(word).lower())
for old, new in (("x", "ks"), ("ph", "f"), ("q", "k"), ("ck", "k"), ("ch", "1"), (r"c(?=[eiy])", "s"),
                 ("c", "k"), ("1", "c"), ("sh", "s"), ("w", "v"), ("z", "s"), ("y", "i"), ("h", "")):
    w = re.sub(old, new, w)
skeleton = re.sub(r"(.)\1+", r"\1", re.sub(r"[aeiou]", "", w))
```

- `transliterate()` maps Devanagari to Latin letters with the inherent vowel, matras, virama, anusvara and nukta (ज़ is z, फ़ is f, ड़ is d). Input is NFD-normalised so precomposed and combining nukta forms are the same.
- The key drops vowels (Indian brand names are spelled with every vowel variant) and aspiration, and merges sounds that Hindi and English spell differently (`z`/`s`, `w`/`v`). Keys shorter than two letters keep their vowels, so "आटा" (`ata`) and "चाय" (`cai`) still mean something.
- `take_sizes()` takes pack sizes out of the search first ("दस किलो", "10kg", "ढाई सौ ग्राम"), in grams or millilitres. Stop words (Hindi and English fillers, units, common number words) and digits are dropped before scoring. So are the `ASKING_WORDS` ("दे दो", "लाओ", "can I get"), unless a product has the word in its name. If a search fails because of a word that isn't a product, add it there. The Hindi full stop `।`, which Prisma ends each search with, is not part of a word.

`score()` gives each written form of a product (`name`, `name_hi`, each alias) a score, and the product keeps its best:

```python
return 0.45 * brand_part + 0.35 * rest_part + 0.2 * covered
```

- `brand_part` and `rest_part`: the share of the name's brand words and other words that match a word said (`difflib` ratio of the keys of at least 0.75, exact for two-letter keys, 0.9 when one key contains the other).
- `covered`: the share of words said that are in the name, so extra words count against a product a little.
- Splits and joins: neighbouring words said are also tried joined ("शुद्धी का" as one word, "tooth paste" as "toothpaste"), and neighbouring name words are tried joined against a single word said ("face wash" against "facewash"), at a stricter 0.9, so "masala" alone doesn't match "chhole masala".
- `of_that_kind()` finds products when only the kind was said ("आटा"): every word said must match a name word after the brand, and one of them must be the word that says what the product is. That is the last word of the name, or the one before it when the last is in `FORM_WORDS` ("Haldi Powder" is haldi).
- `find()` returns `found` for one product at 0.6 or more (or the only one of its kind), `ask which` for all within 0.1 of the best, and `not found` otherwise. If the shopper said a size, only the packs of that size stay in the choice.

### The answers

`reply_text()` builds the answer from catalogue fields only. An "ask which" answer names up to three products, and adds the size, or the price, when two have the same name. `products` in results.json lists them all. `rupees()` says prices up to ₹999 with a fixed table of Hindi number words. `render()` keeps `manifest.json`, keyed by voice, language and text, and writes it after every clip, so an interrupted run never pays for a clip twice. All audio is 16 kHz mono, so `session.wav` joins searches and answers without resampling.

You get:

- `out/search/results.json`: per search `heard`, `answer_ms`, `result`, `products`, `top`, `expected`, `right`, `reply`, `reply_file`, plus the totals.
- `out/search/heard.json`: Prisma's transcripts per search, for `--reuse-heard`.
- `out/search/replies/`: the answer clips and `manifest.json`.
- `out/search/session.wav`: every search followed by its answer.

### Commands and options

The program has two commands. Type the command name right after `search_by_voice.py`.

`search`: hear each search, find the product and speak the answer.

| Option | Default | Meaning |
|---|---|---|
| `--catalogue` | `catalogue.json` | The products and settings |
| `--audio` | `sample_recordings` | Folder with one 16 kHz mono WAV per search |
| `--expected` | `sample_searches.json` | The right answers, to score the sample searches. Searches not in it are not scored |
| `--out` | `out/search` | Where to save everything |
| `--replies` | `OUT/replies` | Where to keep the answer clips. Point two runs at one folder to pay for each answer once |
| `--no-keyterms` | off | Listen without the brand names, to compare |
| `--reuse-heard` | off | Match the transcripts saved in `OUT/heard.json` again, without sending audio |

`make-sample`: voice the sample searches with Timbre 3.

| Option | Default | Meaning |
|---|---|---|
| `--sample` | `sample_searches.json` | What the sample shoppers say |
| `--catalogue` | `catalogue.json` | Used to tell you if `expect` names a product that isn't there |
| `--out` | `sample_recordings` | Where to save the recordings. If `sample_recordings` is already there, the program stops instead of replacing it, so pass a new folder |
| `--force` | off | Replace the sample that comes with this cookbook |

Defaults are found next to the script, so it runs from any folder.

## Privacy

A voice search is a recording of a customer's voice, and what people search for can say a lot about them. Tell shoppers that the microphone sends their voice to be turned into text, and only record while they hold the button. The recordings go to Gnani's Prisma service; check that your data agreement with Gnani covers that. Don't keep the recordings once the search is done, and keep `results.json` and any logs on your own systems, under your company's data-protection policy and India's Digital Personal Data Protection Act. The sample shoppers are Timbre 3 voices, and the shop, brands and prices are made up.

## Cost

You pay for two things in each run:

- **Prisma: the length of every search.** The ten sample searches are 29.0 s in all, including the quiet before and after each one.
- **Timbre 3: every new answer.** The sample's ten answers are 702 billable characters. An answer that is the same as one already made is reused for free, so a product's "found" answer is paid for only once.

Matching happens on your computer and costs nothing.

The rates:

| Service | What it does here | Price |
|---|---|---|
| Prisma (`prisma-v3.0`, realtime) | Hearing the searches | ₹20 per hour of audio (about ₹0.33 a minute) |
| Timbre 3 (`timbre-v3.0`) | Speaking the answers, and voicing the sample searches | ₹18 per 10,000 characters (₹1.80 per 1,000) |

At these rates, the sample run in [Step 5](#step-5-run-the-sample-searches-for-real) is about ₹0.29: ₹0.16 Prisma and ₹0.13 Timbre. The comparison in [Step 7](#step-7-optional-compare-without-keyterms) is about ₹0.16, and `make-sample` about ₹0.04 (205 characters). An app with 1,000 voice searches a day, about 3 seconds each, sends 50 minutes of audio, about ₹17 a day. If the answers are made ahead of time for the whole catalogue, Timbre adds almost nothing after that.

[Step 4](#step-4-test-it-for-free) tells you the characters and seconds before you spend anything.

Rates are from [app.gnani.ai](https://app.gnani.ai) as of 25 Nov 2026 and can change, so check there before you plan a budget.

> **Last tested:** 3 Dec 2026 with `prisma-v3.0` and `timbre-v3.0`, Python 3.14. The shoppers are Timbre 3 voices, and the shop, brands and prices are made up.

## Next steps

Other Gnani cookbooks that build on this one:

- **Product catalogue audio for online stores**, to give every product in the same kind of catalogue a spoken description in four languages
- **Hands-free data entry for field agents**, for changing keyterms during a live Prisma session, one form field (or one shop section) at a time
- **Front-desk phrasebook**, another way to match what was heard against a fixed list, with Evon and with keyterms

<details>
<summary><strong>Full script</strong> (the whole of search_by_voice.py, for reading on the web)</summary>

```python search_by_voice.py
"""Voice search for a shop's product catalogue: Prisma realtime hears short spoken searches with the catalogue's brand names as keyterms, a fuzzy match finds the product across Hindi and English script, and Timbre 3 speaks the answer.

Make the sample searches once (Timbre 3 voices three shoppers):
    python3 search_by_voice.py make-sample

Search the catalogue with them, as if the shoppers were speaking into the app now:
    python3 search_by_voice.py search
"""

from __future__ import annotations

import argparse
import asyncio
import difflib
import json
import math
import os
import random
import re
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

RATE = 16000  # a phone mic records 16 kHz mono; the searches, the stream and the replies all use it, so they join without resampling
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
# The catalogue and the sample searches, checked before anything is paid for
# ---------------------------------------------------------------------------
LANGUAGES = ("hi-IN", "en-IN", "mr-IN", "bn-IN", "gu-IN", "kn-IN", "ml-IN", "pa-IN", "ta-IN", "te-IN")
MAX_KEYTERMS = 200  # Prisma takes up to 200


def load_json(path: Path) -> dict:
    return json.loads(Path(path).read_text(encoding="utf-8"))


def text_list(value, where: str) -> list[str]:
    if not isinstance(value, list) or any(not isinstance(t, str) or not t.strip() for t in value):
        raise ValueError(f"{where} must be a list of words in square brackets, like [\"गरौंदा\"], with no empty entries.")
    return [t.strip() for t in value]


def load_catalogue(path: Path) -> dict:
    cat = load_json(path)
    # The realtime stream takes exactly one language. 'codemix' still writes English brand words in English letters.
    if str(cat.get("language_code", "hi-IN")).strip() not in LANGUAGES:
        raise ValueError(f"language_code {cat.get('language_code')!r} in {path.name} must be one language code: "
                         f"{', '.join(LANGUAGES)}. The live stream takes one at a time.")
    cat["language_code"] = str(cat.get("language_code", "hi-IN")).strip()
    check_voice(cat["reply_voice"], f"reply_voice in {path.name}")
    if cat.get("reply_language", "hi-IN") not in LANGUAGES:
        raise ValueError(f"reply_language in {path.name} must be one of: {', '.join(LANGUAGES)}.")
    products = cat["products"]
    if not isinstance(products, list) or not products:
        raise ValueError(f"{path.name} has no products. Add at least one under \"products\".")
    seen = set()
    for p in products:
        pid = p["id"]
        if pid in seen:
            raise ValueError(f"Product id {pid!r} is used twice in {path.name}. Every product needs its own id.")
        seen.add(pid)
        for field in ("brand", "name", "name_hi"):
            if not str(p[field]).strip():
                raise ValueError(f"Product {pid}: '{field}' is empty.")
        if not isinstance(p["price"], (int, float)) or isinstance(p["price"], bool) or p["price"] <= 0:
            raise ValueError(f"Product {pid}: 'price' must be a number in rupees, without quotes, like 245.")
        p["aliases"] = text_list(p.get("aliases", []), f"Product {pid}: 'aliases'")
        check_tags(p["name_hi"] + p.get("size_hi", ""))
    cat["keyterms"] = text_list(cat.get("keyterms", []), f"'keyterms' in {path.name}")
    cat["all_keyterms"] = build_keyterms(cat)
    if len(cat["all_keyterms"]) > MAX_KEYTERMS:
        raise ValueError(f"{path.name} gives {len(cat['all_keyterms'])} keyterms (every brand in both scripts, plus "
                         f"'keyterms'); Prisma takes up to {MAX_KEYTERMS}. Remove some, or split the catalogue.")
    return cat


def build_keyterms(cat: dict) -> list[str]:
    """Each brand in both scripts, then the store's own words. Prisma knows 'आटा' and 'toothpaste' already;
    it is the made-up brand names it can't guess, so those are what it is told to expect."""
    terms = list(cat["keyterms"])
    for p in cat["products"]:
        terms += [p["brand"], p.get("brand_hi", "")]
    terms = [t.strip() for t in terms if t and t.strip() and "<|" not in t and "|>" not in t]
    return list(dict.fromkeys(terms))


def load_searches(path: Path, cat: dict) -> dict:
    sample = load_json(path)
    shoppers = sample["shoppers"]
    for name, s in shoppers.items():
        check_voice(s["voice"], f"shopper {name}")
        if s.get("language", "hi-IN") not in LANGUAGES:
            raise ValueError(f"Shopper {name}: 'language' must be one of: {', '.join(LANGUAGES)}.")
    ids = {p["id"] for p in cat["products"]}
    seen = set()
    for q in sample["searches"]:
        if q["id"] in seen:
            raise ValueError(f"Search id {q['id']!r} is used twice in {path.name}.")
        seen.add(q["id"])
        if q["shopper"] not in shoppers:
            raise ValueError(f"Search {q['id']}: shopper {q['shopper']!r} is not in 'shoppers'. "
                             f"Use one of: {', '.join(shoppers)}.")
        if not q["text"].strip():
            raise ValueError(f"Search {q['id']}: 'text' is empty.")
        check_tags(q["text"])
        expect = q.get("expect")
        wanted = expect if isinstance(expect, list) else [expect] if expect else []
        unknown = [e for e in wanted if e not in ids]
        if unknown:  # your own catalogue with the sample searches: there is no right answer to compare with
            print(f"  Note: search {q['id']} expects {', '.join(unknown)}, which is not in the catalogue, "
                  "so it won't be marked right or wrong.")
            q["unchecked"] = True
    if any(q.get("unchecked") for q in sample["searches"]):  # another shop may well sell what this one doesn't
        for q in sample["searches"]:
            q["unchecked"] = q.get("unchecked") or q.get("expect") is None
    if not -80 <= sample.get("noise_db", -46) <= -20:
        raise ValueError(f"'noise_db' in {path.name} must be from -80 (almost silent) to -20 (very noisy).")
    return sample


# ---------------------------------------------------------------------------
# Audio helpers: 16-bit mono WAV at 16 kHz
# ---------------------------------------------------------------------------

def read_pcm(path: Path) -> bytes:
    with wave.open(str(path)) as w:
        if w.getframerate() != RATE or w.getsampwidth() != 2 or w.getnchannels() != 1:
            raise ValueError(f"{path.name} must be a 16-bit mono WAV at {RATE} Hz. Convert it with ffmpeg first.")
        return w.readframes(w.getnframes())


def write_wav(path: Path, pcm: bytes) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(path), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(RATE)
        w.writeframes(pcm)


def wav_pcm(audio: bytes) -> bytes:
    import io

    with wave.open(io.BytesIO(audio)) as w:
        if w.getframerate() != RATE or w.getsampwidth() != 2:
            raise ValueError(f"Expected {RATE} Hz 16-bit audio, got {w.getframerate()} Hz.")
        return w.readframes(w.getnframes())


def silence(seconds: float) -> bytes:
    return bytes(int(seconds * RATE) * 2)


# ---------------------------------------------------------------------------
# make-sample: each search as its own short recording, with light room noise
# ---------------------------------------------------------------------------

def make_sample(sample_path: Path, catalogue_path: Path, out: Path) -> None:
    cat = load_catalogue(catalogue_path)
    sample = load_searches(sample_path, cat)
    client, billable = TimbreClient(), 0
    rng, sigma = random.Random(41), 32768 * 10 ** (sample.get("noise_db", -46) / 20)
    for q in sample["searches"]:
        shopper = sample["shoppers"][q["shopper"]]
        clip = array("h", wav_pcm(client.synthesize(q["text"], voice=shopper["voice"], model=MODEL,
                                                    language=shopper.get("language", "hi-IN"), audio_config=AUDIO)))
        billable += len(q["text"])
        # A shopper taps the mic, waits a moment, speaks, and stops: quiet before and after, like a real search.
        clip = array("h", silence(0.4)) + clip + array("h", silence(0.8))
        noisy = array("h", (max(-32768, min(32767, s + int(rng.gauss(0, sigma)))) for s in clip))  # fan, TV
        write_wav(out / f"{q['id']}.wav", noisy.tobytes())
        print(f"  {q['id']}  {q['shopper']:<7} {len(noisy) / RATE:4.1f}s  {q['text']}")
    print(f"Saved {len(sample['searches'])} searches to {out}. Billable characters: {billable}")


# ---------------------------------------------------------------------------
# search, part 1: one Prisma realtime session with short-command settings
# ---------------------------------------------------------------------------
STT_STREAM_URL = "wss://api.vachana.ai/stt/v3/stream"
STT_MODEL = "prisma-v3.0"
FRAME_BYTES = 1024  # 512 samples of 16-bit PCM: 32 ms at 16 kHz, the frame size Prisma asks for
FRAME_S = 512 / RATE
SPEECH_RMS = 400    # a frame louder than this counts as the shopper speaking, for the timing only
SETTLE_S = 1.0      # after a search, how long the line must stay quiet before the next one


def stream_headers(cat: dict, key: str, keyterms: bool) -> dict:
    headers = {
        "x-api-key-id": key,
        "model": STT_MODEL,
        "language_code": cat["language_code"],
        "format": "codemix",            # English words stay in English letters; the match handles both scripts
        "x-sample-rate": str(RATE),
        # The docs' "IVR / short commands" preset: a search is two to five words, so end it after 300 ms of
        # quiet instead of the default 500, and keep a short word like "घी" (100 ms is the floor).
        "x-min-silence-ms": "300",
        "x-min-speech-ms": "100",
        "x-min-segment-ms": "100",
        "x-vad-threshold": "0.5",       # a phone held close in a quiet room: catch a soft voice
        "x-idle-timeout-sec": "60",
    }
    if keyterms:
        headers["keyterms"] = json.dumps(cat["all_keyterms"])  # JSON with non-ASCII escaped, as the docs ask
    return headers


def last_speech_frame(pcm: bytes) -> int:
    """Index of the last frame with speech in it, so timing starts when the shopper stops, not when the clip ends."""
    last = 0
    for i in range(0, len(pcm) - FRAME_BYTES + 1, FRAME_BYTES):
        samples = array("h", pcm[i:i + FRAME_BYTES])
        if math.sqrt(sum(s * s for s in samples) / len(samples)) > SPEECH_RMS:
            last = i // FRAME_BYTES
    return last


async def listen(cat: dict, clips: dict[str, bytes], key: str, keyterms: bool) -> tuple[dict, float]:
    """Stream every search through one session, at real-time pace, and return what Prisma heard for each."""
    import websockets.exceptions

    try:
        ws = await websockets.connect(STT_STREAM_URL, additional_headers=stream_headers(cat, key, keyterms),
                                      open_timeout=15, max_size=2**20)
    except websockets.exceptions.InvalidStatus as err:
        code = err.response.status_code
        hint = " Check GNANI_API_KEY." if code in (401, 403) else ""
        raise ValueError(f"Prisma refused the stream with HTTP {code}.{hint}") from None
    except (websockets.exceptions.WebSocketException, TimeoutError, OSError) as err:
        raise ValueError(f"Could not open the Prisma stream: {err}") from None

    loop = asyncio.get_running_loop()
    inbox: asyncio.Queue = asyncio.Queue()
    heard: dict[str, dict] = {}
    open_ids: set = set()
    current = [""]
    spoke_at = [0.0]  # loop time when the current search's last speech frame was sent

    def handle(msg: dict) -> None:
        kind = msg.get("type")
        if kind == "speech_start":
            open_ids.add(msg.get("utterance_id"))
        elif kind == "transcript":
            open_ids.discard(msg.get("utterance_id"))
            h = heard[current[0]]
            if msg.get("text", "").strip():
                h["texts"].append(msg["text"].strip())
                h["answer_ms"] = max(0, round((loop.time() - spoke_at[0]) * 1000))
                h["prisma_ms"].append(msg.get("latency"))
                if msg.get("detected_language_code"):
                    h["language"] = msg["detected_language_code"]
        elif kind == "error":
            raise ValueError(f"Prisma: {msg.get('message', msg)}")

    async def drain(quiet_s: float) -> None:
        """Read until every open utterance has its transcript and the line has been quiet for quiet_s."""
        deadline = loop.time() + 10
        while loop.time() < deadline:
            try:
                msg = await asyncio.wait_for(inbox.get(), 0.05 if open_ids or inbox.qsize() else quiet_s)
            except TimeoutError:
                if not open_ids:
                    return
                continue
            handle(msg)

    async def receive() -> None:  # the only reader of the socket; everything goes through the inbox
        async for raw in ws:
            if isinstance(raw, str):
                await inbox.put(json.loads(raw))

    seconds, receiver = 0.0, None
    try:
        hello = json.loads(await asyncio.wait_for(ws.recv(), 15))  # read the greeting before the reader starts
        if hello.get("type") != "connected":
            raise ValueError(f"Prisma did not accept the stream: {hello.get('message', hello)}")
        receiver = asyncio.create_task(receive())
        for qid, pcm in clips.items():
            current[0] = qid
            heard[qid] = {"texts": [], "answer_ms": None, "prisma_ms": [], "language": None}
            audio = pcm + bytes(-len(pcm) % FRAME_BYTES)
            last = last_speech_frame(audio)
            t0 = loop.time()
            for n, i in enumerate(range(0, len(audio), FRAME_BYTES)):  # real-time pace, like a live microphone
                delay = t0 + n * FRAME_S - loop.time()
                if delay > 0:
                    await asyncio.sleep(delay)
                await ws.send(audio[i:i + FRAME_BYTES])
                if n == last:
                    spoke_at[0] = loop.time()
                while not inbox.empty():  # handle transcripts as they arrive, so the timing is real
                    handle(inbox.get_nowait())
            await ws.send(json.dumps({"type": "commit"}))  # the shopper let go of the mic button
            seconds += len(audio) / 2 / RATE
            await drain(SETTLE_S)
    except websockets.exceptions.ConnectionClosed as err:
        raise ValueError(f"Prisma closed the stream: {err}") from None
    finally:
        await ws.close()
        if receiver:
            receiver.cancel()
    return heard, seconds


# ---------------------------------------------------------------------------
# search, part 2: fuzzy match across Hindi and English script (free, on your computer)
# ---------------------------------------------------------------------------
CONSONANTS = {
    "क": "k", "ख": "kh", "ग": "g", "घ": "gh", "ङ": "n", "च": "ch", "छ": "chh", "ज": "j", "झ": "jh", "ञ": "n",
    "ट": "t", "ठ": "th", "ड": "d", "ढ": "dh", "ण": "n", "त": "t", "थ": "th", "द": "d", "ध": "dh", "न": "n",
    "प": "p", "फ": "ph", "ब": "b", "भ": "bh", "म": "m", "य": "y", "र": "r", "ल": "l", "व": "v", "श": "sh",
    "ष": "sh", "स": "s", "ह": "h", "ळ": "l",
}
NUKTA = {"क": "k", "ख": "kh", "ग": "g", "ज": "z", "ड": "d", "ढ": "d", "फ": "f", "य": "y"}  # ड़ is written d in brand names (Pahadi)
VOWELS = {"अ": "a", "आ": "aa", "इ": "i", "ई": "ii", "उ": "u", "ऊ": "uu", "ऋ": "ri", "ए": "e", "ऐ": "ai",
          "ओ": "o", "औ": "au", "ऑ": "o", "ऍ": "e"}
MATRAS = {"ा": "aa", "ि": "i", "ी": "ii", "ु": "u", "ू": "uu", "ृ": "ri", "े": "e", "ै": "ai", "ो": "o",
          "ौ": "au", "ॉ": "o", "ॅ": "e"}
VIRAMA, NUKTA_SIGN = "्", "़"
SIGNS = {"ं": "n", "ँ": "n", "ः": "h"}

# Words that say how, not what: dropped before matching. Hindi and English, in both scripts where people use both.
STOP_WORDS = set("""
का की के को में से पर वाला वाली वाले दो दीजिए दिखाइए दिखाओ दिखा चाहिए मुझे हमें एक भैया जी ज़रा थोड़ा और है हैं
वो ये यह वह कोई कुछ पैकेट डिब्बा बड़ा बड़े छोटा छोटे किलो ग्राम लीटर एमएल पाव आधा डेढ़ ढाई सवा साढ़े सौ हज़ार
तीन चार पाँच पांच छह सात आठ नौ दस बीस पचास
ka ki ke ko me mein se wala wali wale do dijiye dikhao dikhaiye chahiye mujhe bhaiya ji aur hai
the a an of and please for show me i want need some get find search pack packet big small kg g gm gram
grams ml litre liter l one two three four five half
""".split())

# How people ask for things. Dropped from a search, unless a product in the catalogue has the word in its name.
ASKING_WORDS = set("""
क्या मिलेगा मिलेगी मिलेंगे मिलता मिलती मिलते मिल जाएगा जाएगी सकता सकती सकते है हो होगा होगी लेना लेनी लेने लूँगा लूँगी लेंगे ले लो
दे दें देना देनी देंगे दीजिये दीजियेगा दीजिएगा दो भेज भेजो भेजना भेजिए भेजिये ला लाओ लाना लाइए लाइये लाकर डाल डालो डालिए डालना कर करो
करना कीजिए करिए ऑर्डर आर्डर कार्ट दिखाना दिखाइये दिखाएँ बताओ बताइए बताना रखा रखते रखे रहा रही खरीदना खरीदनी चाहता चाहती चाहिये
मैं मुझको मेरे मेरा हम हमको हमारे आप आपके आपका पास यहाँ यहां इधर घर लिए लिये भाई भईया दीदी बहन अंकल आंटी साहब सेठ बेटा सुनो सुनिए
अरे अच्छा अच्छी अच्छे बढ़िया सस्ता सस्ती सस्ते ताज़ा ताज़ी नया नई थोड़ी थोड़े कितने कितना कितनी दाम कीमत रेट भी तो बस अभी आज फिर नमस्ते हेलो
हैलो प्लीज़ प्लीज कृपया वाले पैकिट पैकेट्स पाउच थैली थैला बोतल बोतलें शीशी डिब्बी डब्बा धोने धोना माँजने मांजने वाला वाली दर्जन नग पीस टिकिया सामान चीज़ कौन कौनसा कौनसी इस उस
kya milega milegi milta lena leni dena de dedo bhej bhejo lao la do you have any is there price can could would will like get
give us we our to buy order add cart my the some more also hi hello bro sir madam sell stock want looking take let bring send
bottle bottles packets pouch bag box piece pieces kilo kilos litres liters it in on at with fresh good best cheap one
""".split())


def transliterate(text: str) -> str:
    """Devanagari to rough English letters ('गरौंदा' -> 'garaundaa'), so both scripts can be compared."""
    text = unicodedata.normalize("NFD", text)  # ज़ becomes ज + nukta, so one table covers both spellings
    out, i = [], 0
    while i < len(text):
        c = text[i]
        if c in CONSONANTS:
            sound = CONSONANTS[c]
            if i + 1 < len(text) and text[i + 1] == NUKTA_SIGN:
                sound, i = NUKTA.get(c, sound), i + 1
            nxt = text[i + 1] if i + 1 < len(text) else ""
            if nxt in MATRAS:
                out.append(sound + MATRAS[nxt])
                i += 1
            elif nxt == VIRAMA:
                out.append(sound)
                i += 1
            else:
                out.append(sound + "a")  # the vowel every Hindi consonant carries unless told otherwise
        elif c in VOWELS:
            out.append(VOWELS[c])
        elif c in SIGNS:
            out.append(SIGNS[c])
        elif c != NUKTA_SIGN:
            out.append(c)
        i += 1
    return "".join(out)


def sound_key(word: str) -> str:
    """A spelling-proof key for one word: the consonants as they sound. 'Gharonda', 'गरौंदा' and 'Garonda' all give 'grnd'."""
    w = re.sub(r"[^a-z]", "", transliterate(word).lower())
    for old, new in (("x", "ks"), ("ph", "f"), ("q", "k"), ("ck", "k"), ("ch", "1"), (r"c(?=[eiy])", "s"),
                     ("c", "k"), ("1", "c"), ("sh", "s"), ("w", "v"), ("z", "s"), ("y", "i"), ("h", "")):
        w = re.sub(old, new, w)
    skeleton = re.sub(r"(.)\1+", r"\1", re.sub(r"[aeiou]", "", w))
    # Very short words ('atta', 'chai') have almost no consonants left, so keep their vowels instead.
    return skeleton if len(skeleton) >= 2 else re.sub(r"(.)\1+", r"\1", w)


def all_words(text: str) -> list[str]:
    # Every Devanagari letter and sign, but not the full stops । and ॥ that Prisma ends a Hindi sentence with.
    return re.findall(r"[\wऀ-ॣ०-ॿ]+", unicodedata.normalize("NFC", text.lower()))


def content_words(text: str) -> list[str]:
    return [w for w in all_words(text) if w not in STOP_WORDS and not w.isdigit()]


# Pack sizes, so "दस किलो", "10 kg" and "10kg" are the same size. Weights in grams, liquids in millilitres.
SIZE_UNITS = {word: (kind, times) for kind, times, words in (
    ("g", 1, "ग्राम gram grams gm gms g"), ("g", 1000, "किलो किलोग्राम kilo kilos kg kgs kilogram"),
    ("ml", 1, "एमएल मिलीलीटर मिली ml"), ("ml", 1000, "लीटर litre litres liter liters ltr l")) for word in words.split()}
FRACTIONS = {"आधा": 0.5, "आधी": 0.5, "half": 0.5, "पाव": 0.25, "डेढ़": 1.5, "ढाई": 2.5}
PLUS_PART = {"सवा": 0.25, "साढ़े": 0.5, "पौने": -0.25}  # "साढ़े सात सौ" is 750
TIMES = {"सौ": 100, "hundred": 100, "हज़ार": 1000, "हजार": 1000}
SIZE_WORD_RE = re.compile(r"\d+(?:\.\d+)?|[a-z]+|[ऀ-ॣॱ-ॿ]+")


def same_spelling(table: dict) -> dict:
    return {unicodedata.normalize("NFC", word): value for word, value in table.items()}  # ढ़ can be typed in two ways


def number_table() -> dict[str, float]:
    english = "zero one two three four five six seven eight nine ten".split()
    other = {"पांच": 5, "छः": 6, "छे": 6, "पन्द्रह": 15}
    return same_spelling({**{w: n for n, w in enumerate(HINDI_0_99)}, **{w: n for n, w in enumerate(english)},
                          **other, **FRACTIONS})


def take_sizes(text: str) -> tuple[set, str]:
    """The pack sizes in a sentence, and the sentence without them: 'आटा दस किलो' -> {('g', 10000)}, 'आटा'."""
    text = unicodedata.normalize("NFC", text.lower())
    numbers, plus, times_of = number_table(), same_spelling(PLUS_PART), same_spelling(TIMES)
    sizes, rest, last, start, total, part = set(), "", 0, None, None, 0.0
    for match in SIZE_WORD_RE.finditer(text):
        word = match.group()
        value = float(word) if word[0].isdigit() and word.isascii() else numbers.get(word)
        if value is not None or word in plus or word in times_of:
            start = match.start() if start is None else start
            if value is not None:
                total, part = (total or 0) + value + part, 0.0
            elif word in plus:
                part = plus[word]
            else:  # "सौ" alone is 100, "सवा सौ" 125, "ढाई सौ" 250
                total, part = (total if total is not None else 1 + part) * times_of[word], 0.0
        else:
            if start is not None and word in SIZE_UNITS:
                kind, times = SIZE_UNITS[word]
                sizes.add((kind, round((total if total is not None else 1 + part) * times)))
                rest, last = rest + text[last:start] + " ", match.end()
            start, total, part = None, None, 0.0
    return sizes, rest + text[last:]


def similar(a: str, b: str, loose: bool = True) -> float:
    if len(a) <= 2 or len(b) <= 2:
        return 1.0 if a == b else 0.0  # two-letter keys only count when they are the same
    score = difflib.SequenceMatcher(None, a, b).ratio()
    if loose and (a in b or b in a):  # 'Sparkleen' heard as one word with the next one still matches
        score = max(score, 0.9)
    return score


MATCH = 0.75     # two words count as the same when their keys are at least this similar
JOINED = 0.9     # two name words said as one must be closer, or 'masala' alone would match 'chhole masala'
FOUND = 0.6      # a product needs at least this score to be offered
AMBIGUOUS = 0.1  # if the second product is this close to the first, ask which one


def joined(keys: list[str]) -> list[str]:
    """Each pair of neighbouring words as one: Prisma may write 'tooth paste' for 'toothpaste', or the reverse."""
    return [a + b for a, b in zip(keys, keys[1:])]


# The last word of a name says what the product is ("Aloo Bhujia" is bhujia), unless it is one of these.
FORM_WORDS = {sound_key(w) for w in "powder bar wash paste liquid pack पाउडर बार वॉश पेस्ट लिक्विड पैक".split()}


def score(query: dict, name_keys: list[str], brand: set) -> float:
    """How well a search fits one way of writing a product's name, from 0 to 1.

    The brand counts most (0.45), then the rest of the name (0.35), then how many words said are in the name (0.2).
    So 'क्रंचू' alone scores the same for every Krunchoo product, and the app asks which one.
    """
    words, pairs = query["words"], query["pairs"]
    if not words or not name_keys:
        return 0.0
    # Joined pairs are compared strictly: 'msl' sits inside 'krncmsl', but 'masala' alone is not 'Krunchoo Masala'.
    got = {i: max([similar(n, q) for q in words] + [similar(n, q, loose=False) for q in pairs])
           for i, n in enumerate(name_keys)}
    for i, pair in enumerate(joined(name_keys)):  # a name split in two, said as one word ('facewash')
        hit = max(similar(pair, q, loose=False) for q in words)
        if hit >= JOINED:
            got[i], got[i + 1] = max(got[i], hit), max(got[i + 1], hit)
    found = {i for i, s in got.items() if s >= MATCH}
    brand_idx = [i for i, n in enumerate(name_keys) if n in brand] or [0]
    rest_idx = [i for i in range(len(name_keys)) if i not in brand_idx]
    brand_part = sum(i in found for i in brand_idx) / len(brand_idx)
    rest_part = sum(i in found for i in rest_idx) / len(rest_idx) if rest_idx else brand_part
    covered = sum(max(similar(q, n) for n in name_keys) >= MATCH
                  or max([similar(q, n, loose=False) for n in joined(name_keys)] or [0]) >= JOINED
                  for q in words) / len(words)
    return 0.45 * brand_part + 0.35 * rest_part + 0.2 * covered


def product_keys(cat: dict) -> dict[str, dict]:
    """Every way each product can be written (English name, Hindi name, aliases), and its brand in both scripts."""
    keys = {}
    for p in cat["products"]:
        brand = {sound_key(w) for name in (p["brand"], p.get("brand_hi", "")) for w in content_words(name)}
        names = [[sound_key(w) for w in content_words(name)] for name in [p["name"], p["name_hi"], *p["aliases"]]]
        keys[p["id"]] = {"brand": brand, "names": names}
    return keys


def other_forms(word: str) -> set[str]:
    """The sound keys of a word as said, and of its plain form: आटे -> आटा, बिस्कुटों -> बिस्कुट, biscuits -> biscuit."""
    word = unicodedata.normalize("NFC", word)
    plain = re.sub(r"(?<=[a-z]{3})s$", "", re.sub(r"(?:ों|ें)$", "", re.sub(r"े$", "ा", word)))
    return {sound_key(word), sound_key(plain)}


def of_that_kind(words: list[str], keys: dict) -> bool:
    """True if the words name this kind of product ('आटा', 'toothpaste', 'masala chips'), with no brand.

    Every word must fit: 'Colgate toothpaste' must not be answered with another brand. And one must be the word that
    says what the product is: 'आलू' must not be answered with aloo bhujia."""
    said = [other_forms(w) for w in words]
    pairs = [{a + b for a in one for b in two} for one, two in zip(said, said[1:])]  # 'face wash' and 'facewash' are the same

    def fits(forms: set[str], names: list[str]) -> bool:
        return any(similar(f, n, loose=False) >= JOINED for f in forms for n in names)

    for name_keys in keys["names"]:
        start = 0
        while start < len(name_keys) - 1 and name_keys[start] in keys["brand"]:
            start += 1  # only at the start: in 'Biskoot King Glucose Biscuit' the last word is not the brand
        kind = name_keys[start:]
        at = max((i for i, n in enumerate(kind) if n not in FORM_WORDS), default=-1)
        main = kind[at:at + 1] + joined(kind[max(at - 1, 0):at + 2])
        for heard in (said, pairs):
            if heard and all(fits(w, kind + joined(kind)) for w in heard) and any(fits(w, main) for w in heard):
                return True
    return False


def find(text: str, cat: dict, keys: dict) -> dict:
    if not text.strip():
        return {"result": "not heard", "products": [], "top": []}
    sizes, text = take_sizes(text)
    in_names = {w for p in cat["products"] for name in (p["name"], p["name_hi"], *p["aliases"]) for w in all_words(name)}
    said = [w for w in content_words(text) if w not in ASKING_WORDS or w in in_names]
    words = [sound_key(w) for w in said]
    # Joined pairs come from every word, so a brand split around a filler word still matches ('शुद्धि का' = 'शुद्धिका').
    query = {"words": words, "pairs": joined([sound_key(w) for w in all_words(text)])}
    ranked = sorted(((max(score(query, n, keys[p["id"]]["brand"]) for n in keys[p["id"]]["names"]), p["id"])
                     for p in cat["products"]), reverse=True)
    top = [(round(s, 2), pid) for s, pid in ranked[:3]]
    # Only the kind was said ("आटा", "toothpaste"), with no brand: offer what the shop sells of that kind.
    kind = [p for p in cat["products"] if of_that_kind(said, keys[p["id"]])]
    exact = [p for p in kind if any(set(said) <= set(content_words(name))
                                    for name in (p["name"], p["name_hi"], *p["aliases"]))]  # साबुन, not सोयाबीन
    close = [p["id"] for p in exact or kind]
    if not close:
        close = [pid for s, pid in ranked if s >= FOUND and s >= top[0][0] - AMBIGUOUS]
    if not close:
        return {"result": "not found", "products": [], "top": top}
    if sizes and len(close) > 1:  # "दस किलो वाला" picks the pack, if one of these has that size
        size_of = {p["id"]: take_sizes(p.get("size_hi", ""))[0] for p in cat["products"]}
        close = [pid for pid in close if size_of[pid] & sizes] or close
    if len(close) > 1:
        return {"result": "ask which", "products": close, "top": top}
    return {"result": "found", "products": close, "top": top}


def is_right(found: dict, expect) -> bool:
    if expect is None:
        return found["result"] in ("not found", "not heard")
    if isinstance(expect, list):
        return found["result"] == "ask which" and sorted(found["products"]) == sorted(expect)
    return found["result"] == "found" and found["products"] == [expect]


# ---------------------------------------------------------------------------
# search, part 3: the spoken reply. Prices are said by fixed rules, so they are always exact.
# ---------------------------------------------------------------------------
HINDI_0_99 = [
    "शून्य", "एक", "दो", "तीन", "चार", "पाँच", "छह", "सात", "आठ", "नौ",
    "दस", "ग्यारह", "बारह", "तेरह", "चौदह", "पंद्रह", "सोलह", "सत्रह", "अठारह", "उन्नीस",
    "बीस", "इक्कीस", "बाईस", "तेईस", "चौबीस", "पच्चीस", "छब्बीस", "सत्ताईस", "अट्ठाईस", "उनतीस",
    "तीस", "इकतीस", "बत्तीस", "तैंतीस", "चौंतीस", "पैंतीस", "छत्तीस", "सैंतीस", "अड़तीस", "उनतालीस",
    "चालीस", "इकतालीस", "बयालीस", "तैंतालीस", "चवालीस", "पैंतालीस", "छियालीस", "सैंतालीस", "अड़तालीस", "उनचास",
    "पचास", "इक्यावन", "बावन", "तिरपन", "चौवन", "पचपन", "छप्पन", "सत्तावन", "अट्ठावन", "उनसठ",
    "साठ", "इकसठ", "बासठ", "तिरसठ", "चौंसठ", "पैंसठ", "छियासठ", "सड़सठ", "अड़सठ", "उनहत्तर",
    "सत्तर", "इकहत्तर", "बहत्तर", "तिहत्तर", "चौहत्तर", "पचहत्तर", "छिहत्तर", "सतहत्तर", "अठहत्तर", "उनासी",
    "अस्सी", "इक्यासी", "बयासी", "तिरासी", "चौरासी", "पचासी", "छियासी", "सत्तासी", "अट्ठासी", "नवासी",
    "नब्बे", "इक्यानवे", "बानवे", "तिरानवे", "चौरानवे", "पचानवे", "छियानवे", "सत्तानवे", "अट्ठानवे", "निन्यानवे",
]


def rupees(price) -> str:
    """615 -> 'छह सौ पंद्रह रुपये'. Above 999, or with paise, digits are kept and Timbre reads them."""
    n = int(price)
    if n != price or not 0 < n <= 999:
        return f"{price} रुपये"
    hundreds, rest = divmod(n, 100)
    words = [HINDI_0_99[hundreds], "सौ"] if hundreds else []
    if rest:
        words.append(HINDI_0_99[rest])
    return " ".join(words) + " रुपये"


MAX_NAMED = 3  # a shopper can't keep more names than this in mind


def spoken_names(chosen: list[dict]) -> list[str]:
    """Product names for a question. Two packs of one product get their size, or their price if that is the same too."""
    names = [p["name_hi"] for p in chosen]
    for extra in (lambda p: p.get("size_hi", ""), lambda p: rupees(p["price"])):
        names = [f"{n} {extra(p)}".strip() if names.count(n) > 1 else n for n, p in zip(names, chosen)]
    return names


def reply_text(found: dict, products: dict) -> str:
    if found["result"] == "found":
        p = products[found["products"][0]]
        size = f", {p['size_hi']}" if p.get("size_hi") else ""
        return f"{p['name_hi']}{size}, {rupees(p['price'])}। कार्ट में डाल दूँ?"
    if found["result"] == "ask which":
        names = spoken_names([products[pid] for pid in found["products"]])
        if len(names) > MAX_NAMED:
            names = names[:MAX_NAMED]
            return "कई चीज़ें मिलीं, जैसे " + ", ".join(names[:-1]) + f" और {names[-1]}। कौन सी चाहिए?"
        return f"{HINDI_0_99[len(names)]} चीज़ें मिलीं: " + ", ".join(names[:-1]) + f" और {names[-1]}। कौन सी चाहिए?"
    if found["result"] == "not heard":
        return "माफ़ कीजिए, आवाज़ नहीं आई। <pauses> फिर से बोलिए।"
    return "माफ़ कीजिए, यह सामान हमारे पास नहीं मिला। <pauses> ब्रांड का नाम एक बार फिर बोलिए।"


def render(texts: dict[str, str], cat: dict, out: Path, client: TimbreClient) -> tuple[dict, int]:
    """One clip per reply. A reply said before (same words, same voice) is reused from manifest.json, so it is
    paid for once, across every run that shares this folder."""
    manifest_path = out / "manifest.json"
    manifest = load_json(manifest_path) if manifest_path.exists() else {}
    voice, language = cat["reply_voice"], cat.get("reply_language", "hi-IN")
    billable = 0
    for text in dict.fromkeys(texts.values()):
        key = f"{voice}|{language}|{text}"
        name = manifest.get(key)
        if name and (out / name).exists():
            continue
        name = f"reply_{len(manifest) + 1:03d}.wav"
        client.synthesize(text, voice=voice, model=MODEL, language=language, audio_config=AUDIO, output_file=out / name)
        manifest[key] = name
        billable += len(text)
        # Saved after every clip, so a run stopped half-way never pays for the same reply twice.
        manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return {qid: out / manifest[f"{voice}|{language}|{text}"] for qid, text in texts.items()}, billable


# ---------------------------------------------------------------------------
# search: listen, match, reply, save
# ---------------------------------------------------------------------------

def search(catalogue_path: Path, audio_dir: Path, sample_path: Path, out: Path, replies_dir: Path,
           keyterms: bool, reuse_heard: bool) -> None:
    import websockets  # noqa: F401  (fail here, before anything is spent, if it is not installed)

    cat = load_catalogue(catalogue_path)
    products = {p["id"]: p for p in cat["products"]}
    if not audio_dir.is_dir():
        raise ValueError(f"{audio_dir} is missing. Run make-sample first, or pass --audio with your own folder.")
    files = sorted(audio_dir.glob("*.wav"))
    if not files:
        raise ValueError(f"There are no .wav searches in {audio_dir}. Run make-sample, or record one WAV per search.")
    clips = {f.stem: read_pcm(f) for f in files}
    expect = {}
    if sample_path.exists():  # the right answers, for the sample's own searches
        expect = {q["id"]: q.get("expect") for q in load_searches(sample_path, cat)["searches"]
                  if not q.get("unchecked")}
    keys = product_keys(cat)
    heard_path = out / "heard.json"
    if reuse_heard and not heard_path.exists():
        raise ValueError(f"{heard_path} is missing. Run search once without --reuse-heard first.")

    client = TimbreClient()
    if reuse_heard:
        heard, seconds = load_json(heard_path), 0.0
        print(f"Reusing what Prisma heard from {heard_path.name} (no audio streamed).")
    else:
        print(f"{cat['store']}: {len(cat['products'])} products, "
              f"{len(cat['all_keyterms']) if keyterms else 'no'} keyterms. "
              f"Listening to {len(clips)} searches in one {STT_MODEL} session:")
        heard, seconds = asyncio.run(listen(cat, clips, client.api_key, keyterms))
        out.mkdir(parents=True, exist_ok=True)
        heard_path.write_text(json.dumps(heard, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    rows, texts = [], {}
    for qid in clips:
        h = heard.get(qid, {"texts": [], "answer_ms": None})
        text = " ".join(h["texts"])
        found = find(text, cat, keys)
        texts[qid] = reply_text(found, products)
        check_tags(texts[qid])
        right = is_right(found, expect[qid]) if qid in expect else None
        rows.append({"id": qid, "heard": text, "answer_ms": h.get("answer_ms"), **found,
                     "expected": expect.get(qid), "right": right, "reply": texts[qid]})
        what = ", ".join(found["products"]) or "-"
        mark = "" if right is None else ("right" if right else "wrong")
        ms = f"{h['answer_ms']}ms" if h.get("answer_ms") is not None else "-"
        print(f"  {qid}  {ms:>6}  {text[:30]:<30} -> {found['result']:<10} {what[:44]:<44} {mark}")

    files, billable = render(texts, cat, replies_dir, client)

    # What the shoppers heard, end to end: search, reply, search, reply. For demos and checking by ear.
    session = b"".join(clips[r["id"]] + silence(0.3) + read_pcm(files[r["id"]]) + silence(0.6) for r in rows)
    write_wav(out / "session.wav", session)
    for r in rows:
        r["reply_file"] = files[r["id"]].name
    times = sorted(r["answer_ms"] for r in rows if r["answer_ms"] is not None)
    summary = {"store": cat["store"], "keyterms": len(cat["all_keyterms"]) if keyterms else 0,
               "searches": len(rows), "right": sum(bool(r["right"]) for r in rows),
               "checked": sum(r["right"] is not None for r in rows),
               "median_answer_ms": times[len(times) // 2] if times else None, "results": rows}
    (out / "results.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    right = f"{summary['right']}/{summary['checked']} searches gave the expected result. " if summary["checked"] else ""
    middle = f"Median answer time: {summary['median_answer_ms']} ms after the shopper stopped. " if times else ""
    print(f"Saved results.json, session.wav and the replies to {out}. {right}{middle}"
          f"Billable characters: {billable}. Audio streamed to Prisma: {seconds:.1f} s")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = parser.add_subparsers(dest="command", required=True)
    m = sub.add_parser("make-sample", help="voice the sample searches with Timbre 3")
    m.add_argument("--sample", type=Path, default=HERE / "sample_searches.json")
    m.add_argument("--catalogue", type=Path, default=HERE / "catalogue.json")
    m.add_argument("--out", type=Path, default=HERE / "sample_recordings")
    m.add_argument("--force", action="store_true", help="replace the sample that comes with this cookbook")
    s = sub.add_parser("search", help="hear each search, find the product and speak the answer")
    s.add_argument("--catalogue", type=Path, default=HERE / "catalogue.json")
    s.add_argument("--audio", type=Path, default=HERE / "sample_recordings",
                   help="folder with one 16 kHz mono WAV per search")
    s.add_argument("--expected", type=Path, default=HERE / "sample_searches.json",
                   help="the right answers, to score the sample searches (skipped if the file is missing)")
    s.add_argument("--out", type=Path, default=HERE / "out" / "search")
    s.add_argument("--replies", type=Path, default=None,
                   help="folder for the spoken replies (default: OUT/replies). Point two runs at one folder to pay once")
    s.add_argument("--keyterms", action=argparse.BooleanOptionalAction, default=True,
                   help="--no-keyterms listens without the brand names, to compare")
    s.add_argument("--reuse-heard", action="store_true",
                   help="match the transcripts saved in OUT/heard.json again, without streaming to Prisma")
    args = parser.parse_args()

    if args.command == "make-sample":
        keep_sample(args.out, HERE / "sample_recordings", args.force)
        make_sample(args.sample, args.catalogue, args.out)
    else:
        replies = args.replies or args.out / "replies"  # inside OUT, so a dry run's beeps never mix with real replies
        search(args.catalogue, args.audio, args.expected, args.out, replies, args.keyterms, args.reuse_heard)


if __name__ == "__main__":
    run(main)
```

</details>
