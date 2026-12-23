# Make product audio in Hindi, Marathi and Tamil with Gnani Timbre 3

> **Reading this in VS Code, Notepad or TextEdit?** You're looking at the raw text, full of symbols like `#`, `**`, `|` and `` ``` ``. In **VS Code**, press **Ctrl + Shift + V** (Mac: **Cmd + Shift + V**) to see the formatted page, with real headings, bold text, tables and clickable links. On GitHub the page is formatted automatically.

Turn an online store's product spreadsheet into spoken product descriptions in Hindi, English, Marathi and Tamil with Gnani Timbre 3 text-to-speech, so shoppers can listen in their own language. Gnani's Evon translates, and only changed products are made again.

> **Hear the result first:** open [sample.mp3](sample.mp3). It is 49 seconds: one product, the Tri-ply Steel Pressure Cooker, described in Hindi, then English, then Marathi, then Tamil. All of it is made from one row of [catalogue.csv](catalogue.csv).

| | |
|---|---|
| **Time needed** | About 20 minutes the first time |
| **Cost** | About ₹4 for the sample catalogue: about 2,165 characters of Gnani Timbre 3 speech, plus about 1,900 tokens for Evon, Gnani's AI writing model (tokens are the small pieces of text an AI model is billed by). Then about ₹1.95 for the next week's update. The test in [Step 4](#step-4-test-it-for-free) is free. |
| **Difficulty** | Intermediate. No coding, but you export your products to a spreadsheet file and edit a small settings file. |
| **Language of the sample** | Product details written in English. The program speaks them in English, and in Hindi and Marathi (written in देवनागरी) and Tamil (written in தமிழ்). See [Which languages does Gnani Timbre 3 speak in this cookbook?](#which-languages-does-gnani-timbre-3-speak-in-this-cookbook) |
| **What else you need** | Nothing for the first run. For your own store: your product list as a CSV file (every shop platform and Excel can make one). |

## Contents

1. [What this does, in plain words](#what-this-does-in-plain-words)
2. [Which languages does Gnani Timbre 3 speak in this cookbook?](#which-languages-does-gnani-timbre-3-speak-in-this-cookbook)
3. [What's in this folder](#whats-in-this-folder)
4. [Before you start (one time only)](#before-you-start-one-time-only)
5. [How to copy the commands in this guide](#how-to-copy-the-commands-in-this-guide)
6. [Run it, step by step](#run-it-step-by-step)
7. [Make it your own](#make-it-your-own)
8. [Use it on your website](#use-it-on-your-website)
9. [If something goes wrong](#if-something-goes-wrong)
10. [How it works, in one picture](#how-it-works-in-one-picture)
11. [For developers: how the code works](#for-developers-how-the-code-works)
12. [Before it goes live](#before-it-goes-live)
13. [Cost](#cost)
14. [Next steps](#next-steps)
15. [FAQ](#faq)

## What this does, in plain words

It is built for Annapurna Kitchenware, a made-up online kitchenware store in Pune that sells across India. Many of its buyers are older shoppers, or first-time online shoppers, who would rather **hear** about a pressure cooker in Hindi, Marathi or Tamil than read a paragraph of English. The store wants a small **play button** on every product page that reads the product's name and description aloud in the shopper's language. A real store has thousands of products, and the list changes every week: new products, edited descriptions, products that are sold out for good. Making all the audio again every week would cost money for nothing. So this program **remembers what it made last time** and only pays for what changed.

**You give it two small files:**

| File | What's in it | Example |
|---|---|---|
| **Your products** ([catalogue.csv](catalogue.csv)) | One row per product: a product code (the **SKU**), its name and its description. This is the spreadsheet your shop platform exports. Other columns, like the price, are ignored. | `AK-305`, `Copper Water Bottle, 1 Litre`, `Pure copper with a leak-proof cap. Fill it at night and drink the water in the morning.` |
| **Your settings** ([store.json](store.json)) | The language your products are written in, the languages to speak, and the voice for each. | Hindi in the `Shivani` voice, Tamil in the `Lakshmi` voice |

**For each product, it:**

| Step | What happens | Which Gnani service does it |
|---|---|---|
| 1. **Checks** | Compares the product with last time: is it new, changed, or the same? A product that hasn't changed is skipped, and costs nothing. | None. The program does this itself. |
| 2. **Translates** | Writes the name and description in Hindi, Marathi and Tamil, in everyday shop words. Then checks every number is still the same (3 litre must stay 3) and every language is in its own script. | **Evon**, Gnani's AI writing model (also called an **LLM**, short for "large language model") |
| 3. **Speaks** | Reads the name and description aloud in each language, and saves one small audio file per language. | **Timbre 3**, Gnani's text-to-speech service (it turns written text into speech) |

**Prices are left out of the audio on purpose.** Prices change far more often than descriptions. If the audio said the price, every sale or price change would mean paying for new audio, and an old clip could tell a shopper the wrong price. The page shows the price; the audio describes the product.

**You get:**

| You get | What it is |
|---|---|
| **One audio file per product per language** | Like `hi-IN/AK-305.ogg`: product AK-305 in Hindi. Small enough for a product page. |
| **A list for your website** (`catalogue_audio.json`) | For every product and language: the audio file, its length and the words spoken. Your website reads this to find the right clip. |
| **A report** (`report.csv`) | One line per clip, saying whether it was `new`, `changed`, `unchanged`, `removed` or `needs review` (no clip yet, because a translation failed the checks). Opens in Excel. |
| **The translations** (`translations.json`) | Everything Evon wrote, so it is never paid for twice and a person can check and correct it. |

You run it once for the whole catalogue, then again whenever your product list changes. Each run only pays for the difference.

## Which languages does Gnani Timbre 3 speak in this cookbook?

Gnani Timbre 3 text-to-speech speaks the sample products in Hindi, Indian English, Marathi and Tamil, the four tested languages. Six more Indian languages are allowed but not tested. You write your products in **one** language (the sample uses English, because most Indian shop platforms keep their catalogue in English). The program speaks that language as it is, and asks Evon to translate into every other language you list.

| Languages in [store.json](store.json) | Your catalogue is written in | What to expect |
|---|---|---|
| **Hindi (`hi-IN`), English (`en-IN`), Marathi (`mr-IN`) and Tamil (`ta-IN`)** | English (`"source_language": "en-IN"`) | **Recommended.** This is what the sample uses and what was tested. Evon's wording is understandable but sometimes stiff, and it can get a word wrong: have a native speaker check before you publish (see [Before it goes live](#before-it-goes-live)). |
| **Other Indian languages**: Bengali `bn-IN`, Telugu `te-IN`, Kannada `kn-IN`, Malayalam `ml-IN`, Gujarati `gu-IN`, Punjabi `pa-IN` | English | **Not tested.** The program knows these languages and checks that Evon writes them in the right script. Try a few products first and have them checked. |
| **Any of the above** | Hindi in Hindi script (`"source_language": "hi-IN"`) | **Not tested.** The Hindi is spoken as written, and Evon translates into the others. |

**Why Hindi script and not English letters?** The voice reads exactly what is written. In Hindi script (देवनागरी) every letter says how the word sounds; the same words typed in English letters ("dhakkan") can be read more than one way, so the voice may guess wrong. Evon writes each language in its own script, and the program checks this before anything is spoken. **Hindi typed in English letters is not recommended, and not tested.**

## What's in this folder

| File | What it is | Do you need to change it? |
|---|---|---|
| [voice_catalogue.py](voice_catalogue.py) | **The program itself.** You run this. | No |
| [dry_run.py](dry_run.py) | **The free tester.** Runs the program against a pretend Gnani service, so nothing is charged ([Step 4](#step-4-test-it-for-free)). | No |
| [catalogue.csv](catalogue.csv) | **The sample products:** four kitchen products from the made-up Annapurna Kitchenware store, as a shop platform would export them. | **Yes**, swap in your own ([how](#use-your-own-catalogue)) |
| [catalogue_week2.csv](catalogue_week2.csv) | **The same store a week later:** one description edited, one product added, one removed, and one price changed. Used in [Step 7](#step-7-run-next-weeks-catalogue). | No |
| [store.json](store.json) | **The settings:** the store's name, the language the products are written in, and the voice for each language. | **Yes**, for your languages and voices ([how](#change-the-languages-and-voices)) |
| [sample_translations.json](sample_translations.json) | What Evon wrote for the sample products on a real run, checked and corrected, saved so you can replay it for free. | No |
| [.env.example](.env.example) | **A template for your private API key** and the Evon settings. You copy it to a file called `.env`. | **Yes, once** ([Step 3](#step-3-add-your-api-key)) |
| [requirements.txt](requirements.txt) | The list of Python add-ons this program needs. | No |
| [sample.mp3](sample.mp3) | What the result sounds like, so you know what to expect. | No |
| `out/` | Appears after your first run. The audio, the list for your website, the translations and the report are saved here. **Keep it**: it is how the program remembers what it already made. | No |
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

Your key needs **LLM access**: permission to use Evon, Gnani's AI writing model, on top of the voices. If you're not sure, the program tells you on the first real run (see [If something goes wrong](#if-something-goes-wrong)). The free test in [Step 4](#step-4-test-it-for-free) doesn't need LLM access, or even a real key.

### 3. A terminal open in this folder

A **terminal** is a window where you type commands.

- **Windows:** open this folder (`38-catalogue-audio`, the one you can see `voice_catalogue.py` in) in File Explorer. Click the address bar at the top, type `powershell` and press **Enter**. A blue or black window opens, already inside this folder.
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

**You should see** a last line starting with `Successfully installed`. A notice after it about a new release of pip is harmless; you can ignore it.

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

No quotes and no spaces. Leave the lines starting with `#` as they are: they are notes for you. The file also has two lines for Evon, `LLM_BASE_URL` and `LLM_MODEL`, already filled in. **Leave them as they are.** Evon uses the same Gnani key, so **leave `LLM_API_KEY` empty**. **Save the file and close the editor.**

> **No key yet?** **The free test in Step 4 doesn't need a real key.** Leave `GNANI_API_KEY=` empty for now and go on to Step 4. You need your real key only from Step 5.

> **Mac:** files that start with a dot are hidden. Press **Cmd + Shift + .** in Finder to see them.

### Step 4: Test it for free

This runs the whole program against a pretend version of Gnani's service. **Nothing is sent and nothing is charged.** It tells you how many characters a real run would bill. Type it in the same terminal, with the line starting `(.venv)`.

The `--no-llm` at the end of the command is an extra setting for this run: it means "don't ask Evon (the LLM)". The program replays the translations saved in [sample_translations.json](sample_translations.json) instead, so Evon isn't billed either.

**Windows:**

```powershell
python dry_run.py voice_catalogue.py --no-llm --out out/test
```

**Mac:**

```bash
python3 dry_run.py voice_catalogue.py --no-llm --out out/test
```

**You should see** the plan, one line per product, then a summary:

```text
Annapurna Kitchenware, Pune: 4 products, 4 languages (hi-IN, en-IN, mr-IN, ta-IN)
Plan: 4 new, 0 changed, 0 unchanged, 0 removed. Evon: 0 product(s) to translate.
  AK-101   new       hi-IN   --  en-IN   --  mr-IN   --  ta-IN   --  Tri-ply Steel Pressure Cooker, 3 Litre
  AK-214   new       hi-IN   --  en-IN   --  mr-IN   --  ta-IN   --  Cast Iron Dosa Tawa, 12 Inch
  ...
Saved catalogue_audio.json, translations.json and report.csv to out\test. Made 16 clips, reused 0, removed 0 product(s). Billable characters: 2165. Evon: 0 call(s), 0 tokens.
[dry run] 16 request(s), 2165 billable characters
```

(On a Mac the folder is shown as `out/test`.) **Billable characters** are the letters, spaces and punctuation that Gnani Timbre 3 charges for: 2,165 here, about ₹3.90.

In a test run the pretend service sends back placeholder bytes instead of a voice, so **the audio files won't play and every length shows as `--`. That's expected.** The test still checks your products, your settings, every voice and which products are new or changed.

> **Always keep `--no-llm` in a test run.** Without it, the test asks the real Evon, and Evon is billed.

### Step 5: Run it for real

**Where to type this:** in the same terminal window as Steps 1 to 4. Check the line still starts with `(.venv)`. If you closed the window, open a new terminal in this folder ([how](#3-a-terminal-open-in-this-folder)) and run [Step 1b](#step-1-make-a-private-python-space) first.

**Windows:**

```powershell
python voice_catalogue.py
```

**Mac:**

```bash
python3 voice_catalogue.py
```

This needs your real key in `.env` ([Step 3](#step-3-add-your-api-key)). It takes about 30 seconds and costs about ₹4. **You should see:**

```text
Annapurna Kitchenware, Pune: 4 products, 4 languages (hi-IN, en-IN, mr-IN, ta-IN)
Plan: 4 new, 0 changed, 0 unchanged, 0 removed. Evon: 4 product(s) to translate.
  AK-101   new       hi-IN 11.8s  en-IN  9.7s  mr-IN 13.0s  ta-IN 14.1s  Tri-ply Steel Pressure Cooker, 3 Litre
  AK-214   new       hi-IN 10.4s  en-IN  8.6s  mr-IN 11.7s  ta-IN 12.6s  Cast Iron Dosa Tawa, 12 Inch
  AK-305   new       hi-IN  8.8s  en-IN  7.1s  mr-IN 10.5s  ta-IN  9.0s  Copper Water Bottle, 1 Litre
  AK-412   new       hi-IN 10.4s  en-IN  7.3s  mr-IN 10.8s  ta-IN 11.6s  Sheesham Wood Spice Box
Saved catalogue_audio.json, translations.json and report.csv to C:\...\38-catalogue-audio\out. Made 16 clips, reused 0, removed 0 product(s). Billable characters: 2167. Evon: 4 call(s), 1941 tokens.
```

**How to read a product line:**

| Part | What it means |
|---|---|
| `AK-101` | The product's SKU, from your spreadsheet. |
| `new` | What happened to this product: `new`, `changed` (made again) or `unchanged` (nothing paid for). |
| `hi-IN 11.8s` | The Hindi clip is 11.8 seconds long. Every language has its own clip. |
| `mr-IN  review` | (Only if something went wrong.) Evon's Marathi failed the checks twice, so **no Marathi clip was made** for this product, and `report.csv` marks it `needs review`. The reason is printed at the end, and the next run asks Evon again. |

All 16 clips were made, and every translation passed the checks. The billable characters (2,167) differ by a few from Step 4's 2,165, because Step 4 replays saved translations and this run used Evon's fresh wording. The clips are 7 to 14 seconds; English is the shortest. Evon's wording is understandable but not always natural, and this run has one mistake the checks can't catch: the Marathi for AK-101 says the handles stay "उबदार" (warm) instead of cool. [Step 8](#step-8-optional-fix-a-translation-by-hand) shows how to fix it. Evon's wording varies between runs, so yours may differ.

### Step 6: Listen to your result

After Step 5, open the `out` folder inside this folder. If you only did the free test in Step 4, open `out`, then `test` instead: it has the same files, but the audio won't play. You'll find:

| File | What it is | How to open it |
|---|---|---|
| **hi-IN**, **en-IN**, **mr-IN**, **ta-IN** (folders) | One audio file per product, named by SKU, like `AK-305.ogg`. **OGG** is a compact audio format browsers play directly: a 10-second clip is about 100 KB, about a tenth of the same clip as a WAV file, which matters when you have thousands. | Drag one into a Chrome, Edge or Firefox window, or open it with the free [VLC player](https://www.videolan.org/vlc/). The Hindi one for AK-101 should sound like the start of [sample.mp3](sample.mp3). |
| **catalogue_audio.json** | The list your website reads: for each product and language, the file, its length in seconds and the words spoken. | Any text editor. |
| **report.csv** | One line per clip: SKU, language, `new`/`changed`/`unchanged`/`removed`/`needs review`, length, file and words. | Double-click to open in Excel. |
| **translations.json** | Every translation Evon wrote, kept so it is never paid for twice. You can correct it ([Step 8](#step-8-optional-fix-a-translation-by-hand)). | Any text editor. It looks best in VS Code. |

> If the Hindi text looks like strange symbols in Notepad, open the file in VS Code instead. The file itself is fine.

### Step 7: Run next week's catalogue

This is the part that saves you money. [catalogue_week2.csv](catalogue_week2.csv) is the same store one week later:

| Product | What changed |
|---|---|
| AK-101 Pressure Cooker | Only the **price** (2,499 to 2,299). Prices aren't spoken, so nothing needs making. |
| AK-214 Dosa Tawa | The **description**: "Now with a longer handle that stays cool." |
| AK-305 Copper Bottle | Nothing. |
| AK-412 Spice Box | **Removed**: it is no longer sold. |
| AK-518 Lunch Box | **New** product. |

Run it into the **same** `out` folder (the program does this by default), so it can compare:

**Windows:**

```powershell
python voice_catalogue.py --catalogue catalogue_week2.csv
```

**Mac:**

```bash
python3 voice_catalogue.py --catalogue catalogue_week2.csv
```

This takes about 15 seconds and costs about ₹1.95. **You should see:**

```text
Annapurna Kitchenware, Pune: 4 products, 4 languages (hi-IN, en-IN, mr-IN, ta-IN)
Plan: 1 new, 1 changed, 2 unchanged, 1 removed. Evon: 2 product(s) to translate.
  AK-101   unchanged hi-IN 11.8s  en-IN  9.7s  mr-IN 13.0s  ta-IN 14.1s  Tri-ply Steel Pressure Cooker, 3 Litre
  AK-214   changed   hi-IN 11.0s  en-IN  9.8s  mr-IN 12.1s  ta-IN 14.0s  Cast Iron Dosa Tawa, 12 Inch
  AK-305   unchanged hi-IN  8.8s  en-IN  7.1s  mr-IN 10.5s  ta-IN  9.0s  Copper Water Bottle, 1 Litre
  AK-518   new       hi-IN  8.7s  en-IN  7.7s  mr-IN  8.6s  ta-IN  9.4s  Steel Lunch Box, 3 Tier
  AK-412   removed
Saved catalogue_audio.json, translations.json and report.csv to C:\...\38-catalogue-audio\out. Made 8 clips, reused 8, removed 1 product(s). Billable characters: 1056. Evon: 2 call(s), 964 tokens.
```

Only the two products that changed went to Evon and Timbre: 8 clips instead of 16, about half the cost. AK-412's four clips were deleted, so your website can't play audio for a product you no longer sell. On a real store, where a few dozen of thousands of products change in a week, the saving is much bigger.

### Step 8 (optional): Fix a translation by hand

Do this after Step 7, in the same `out` folder. Evon's translations are good enough to understand, but not always right, like the "warm" for "cool" in Step 5. **Have someone who speaks each language listen to, or read, every translation before you publish.** When they find a mistake:

1. Open `out/translations.json` in VS Code or Notepad.
2. Search for the SKU (`AK-101`). Under it, find the language (`"mr-IN"`). If a SKU appears more than once (its description changed between runs), edit the entry whose `"source"` matches the description in your spreadsheet now.
3. Correct the words between the quotes. Here, `हँडल उबदार राहतात` becomes `हँडल थंड राहतात`. Save the file.
4. Run the [Step 7](#step-7-run-next-weeks-catalogue) command again (`python voice_catalogue.py --catalogue catalogue_week2.csv`, or `python3` on a Mac).

> **Tip: typing in Hindi script without a Hindi keyboard.** Use [Google Input Tools](https://www.google.com/inputtools/try/) or the Hindi keyboard built into Windows, Mac or your phone. You type `thand` in English letters and it turns into `थंड` as you go.

**You should see** only the corrected clip made again:

```text
Annapurna Kitchenware, Pune: 4 products, 4 languages (hi-IN, en-IN, mr-IN, ta-IN)
Plan: 0 new, 0 changed, 4 unchanged, 0 removed. Evon: 0 product(s) to translate.
  AK-101   changed   hi-IN 11.8s  en-IN  9.7s  mr-IN 12.2s  ta-IN 14.1s  Tri-ply Steel Pressure Cooker, 3 Litre
  AK-214   unchanged hi-IN 11.0s  en-IN  9.8s  mr-IN 12.1s  ta-IN 14.0s  Cast Iron Dosa Tawa, 12 Inch
  AK-305   unchanged hi-IN  8.8s  en-IN  7.1s  mr-IN 10.5s  ta-IN  9.0s  Copper Water Bottle, 1 Litre
  AK-518   unchanged hi-IN  8.7s  en-IN  7.7s  mr-IN  8.6s  ta-IN  9.4s  Steel Lunch Box, 3 Tier
Saved catalogue_audio.json, translations.json and report.csv to C:\...\38-catalogue-audio\out. Made 1 clips, reused 15, removed 0 product(s). Billable characters: 139. Evon: 0 call(s), 0 tokens.
```

The plan says `unchanged` because the products in the spreadsheet didn't change; the AK-101 line then says `changed` because its Marathi audio was made again. Evon isn't asked again, and only the corrected clip is paid for (139 characters, about ₹0.25). Your correction is kept: as long as the product's English stays the same, the program uses your words.

### Step 9 (optional): Run it without Evon

To hear the sample products without paying for Evon, add `--no-llm`. Timbre runs for real, but the translations come from [sample_translations.json](sample_translations.json), which already has the AK-101 Marathi correction from Step 8. Use a new `--out` folder, so it doesn't mix with your own run. This needs your real key, because Timbre 3 is used for real.

**Windows:**

```powershell
python voice_catalogue.py --no-llm --out out/replay
```

**Mac:**

```bash
python3 voice_catalogue.py --no-llm --out out/replay
```

This costs about ₹3.90 (2,165 characters). It only works for the sample products: for any product that isn't in the saved file, the program stops with `sample_translations.json has no saved translation for ...`.

## Make it your own

### Use your own catalogue

**1. Export your products as a CSV file.** Every shop platform can do this (in Shopify: **Products > Export**; in WooCommerce: **Products > Export**). In Excel or Google Sheets, use **File > Save As** (or **Download**) and choose **CSV UTF-8**.

**2. Make sure it has these three columns.** Rename the column headings if your platform calls them something else. Any other columns are ignored.

| Column | What it means | Rules |
|---|---|---|
| `sku` | The product's code. | **Needed.** Every product needs a different one. Letters, digits, `-`, `_` or `.` only, **no spaces**, because it becomes the audio file's name (`AK-305.ogg`). |
| `name` | The product's name. | **Needed.** Spoken first. |
| `description` | What you want said about the product. | **Needed.** Keep it short: two or three sentences a shopper wants to hear. With the name, it must fit in `max_chars` (400 by default). Simple HTML from a shop export, like `<br>` or `<p>`, is removed before anything is spoken. |

> **Save it as UTF-8.** Notepad and VS Code do this by default. **In Excel, choose "CSV UTF-8 (Comma delimited)"**, not plain "CSV", or Hindi and other scripts are lost and the program stops.

#### Example: one row, explained

The left side is exactly what's in [catalogue.csv](catalogue.csv). The right side (after `->`) is an explanation and is **not** part of the file.

```text
sku,name,description,price                                          -> the headings, once at the top
AK-214,"Cast Iron Dosa Tawa, 12 Inch","Pre-seasoned and ready to use.<br>Makes crisp dosas with very little oil, and lasts for years.",1299
                                                                    -> saved as AK-214.ogg in every language folder
                                                                    -> quotes are needed because the text has commas in it
                                                                    -> <br> is removed; the price is ignored
```

What is spoken in English: "Cast Iron Dosa Tawa, 12 Inch. Pre-seasoned and ready to use. Makes crisp dosas with very little oil, and lasts for years."

#### Write the descriptions for listening

- **Two or three short sentences.** A shopper listens on a product page, not to a full spec sheet. Long descriptions cost more in every language.
- **Write units in words:** "3 Litre", "12 Inch", "4 hours", not "3L", "12in", "4h". Letters like "L" may be read as letters.
- **Leave out the price, delivery dates and offers.** They change often and are on the page anyway.

#### Run your own catalogue

Save your file in this folder, for example as `my_products.csv`. **Check it for free first:**

**Windows:**

```powershell
python dry_run.py voice_catalogue.py --catalogue my_products.csv --no-llm --out out/test_mine
```

**Mac:**

```bash
python3 dry_run.py voice_catalogue.py --catalogue my_products.csv --no-llm --out out/test_mine
```

If it ends with `sample_translations.json has no saved translation for ...`, **your file passed every check**: the saved translations only cover the sample products. Any other `Error:` is something in your file to fix ([how](#if-something-goes-wrong)).

**Try a few products first.** Copy the heading line and five rows into a new file, run it for real, and listen. Then run the whole catalogue:

**Windows:**

```powershell
python voice_catalogue.py --catalogue my_products.csv --out out/my_store
```

**Mac:**

```bash
python3 voice_catalogue.py --catalogue my_products.csv --out out/my_store
```

**Use the same `--out` folder every time** for the same store. That folder is how the program remembers what it already made. With a new folder, it makes everything again and you pay again.

If the run stops part-way (you press **Ctrl + C**, the internet drops, or Evon is busy), just run the same command again. Every product finished before the stop is saved, and the next run picks up from there.

### Change the languages and voices

Open [store.json](store.json) in any text editor.

> **Save it as plain text, UTF-8.** Notepad and VS Code do this by default. **In TextEdit (Mac), first choose Format > Make Plain Text**, or the program can't read the file.

| Setting | What it means | Example from the sample |
|---|---|---|
| `store` | Your store's name. Only shown on screen. Optional. | `"Annapurna Kitchenware, Pune"` |
| `source_language` | **Needed.** The language your catalogue is written in. It is spoken as it is; every other language is translated by Evon. | `"en-IN"` |
| `voices` | **Needed.** Each language to speak, and the voice for it. The order here is the order on screen. | `"hi-IN": "Shivani"` |
| `max_chars` | The longest name plus description allowed, in characters. A longer product stops the run before anything is paid for, so one huge description can't blow your budget. Optional. | `400` |

Language codes: `hi-IN` Hindi, `en-IN` Indian English, `mr-IN` Marathi, `ta-IN` Tamil, `te-IN` Telugu, `kn-IN` Kannada, `ml-IN` Malayalam, `bn-IN` Bengali, `gu-IN` Gujarati, `pa-IN` Punjabi. See [Which languages does Gnani Timbre 3 speak in this cookbook?](#which-languages-does-gnani-timbre-3-speak-in-this-cookbook) for what was tested.

A blank template to start from:

```json
{
  "store": "YOUR STORE NAME",
  "source_language": "en-IN",
  "voices": {
    "hi-IN": "Shivani",
    "en-IN": "Riyaa"
  },
  "max_chars": 400
}
```

**Keep the punctuation exactly like the example:** quotes around every piece of text, a comma between items, and no comma after the last item in a list. If you break this, the program stops with a message like `Expecting ',' delimiter: line 2 column 2`, which tells you the line to look at.

**Changing a voice re-makes only that language.** If you switch Tamil from `Lakshmi` to `Tarika`, the next run makes every Tamil clip again (and pays for them) but leaves the other languages alone. Adding a language translates and voices just that language.

#### The 13 voices (7 female, 6 male)

Write the name exactly as shown, with a capital first letter. If you use a name that isn't on this list, the program stops before sending anything and shows you the list. Voices are not tied to a language: any voice can speak any language above, though how natural it sounds varies.

| Voice | | Voice | |
|---|---|---|---|
| Avinash | male | Chetana | female |
| Shivani | female | Vasudha | female |
| Lakshmi | female | Harshad | male |
| Kalpana | female | Riyaa | female |
| Shubham | male | Tarika | female |
| Prakash | male | Devansh | male |
| Yashraj | male | | |

You can listen to the voices in the Gnani docs at [docs.gnani.ai](https://docs.gnani.ai). Play one product in two or three voices to a few of your customers before you voice the whole catalogue.

### Add feelings with audio tags

The sample products use no tags, because a calm, even voice suits a product description. If you want one, put it in the description, like `Pre-seasoned and ready to use. <pauses> Makes crisp dosas...`. The effect lasts until the next tag or the end of the clip. Evon is told to copy every tag into each translation, and the program checks it did.

**Only these 13 tags work:**

| Kind | Tags |
|---|---|
| Laughter | `<giggle>` `<laugh>` |
| Breath | `<sigh>` `<exhales>` `<sniffles>` `<yawns>` `<coughs>` `<clears throat>` |
| Voice | `<whispers>` `<shouting>` `<excited>` |
| Pace | `<slow>` |
| Silence | `<pauses>` (about half a second) |

If you make a typo like `<pause>`, the program stops and tells you **before anything is charged**. Tags count as characters you pay for, angle brackets included, in every language.

### Translation tips for a product catalogue

- **Check every language with a native speaker before you publish.** The program catches changed numbers, a wrong script, missing tags and letters from another script, but not a wrong meaning, such as Tamil "வாயு" (gas, as in vapour) where a shopper says "கேஸ்" (gas, the stove).
- **Evon keeps everyday English shop words** like steel, cooker, handle and induction, written in each script ("प्रेशर कूकर", "ஸ்டீல்"), because that is how people say them. It still picks some formal words ("दैनिक", "समान रूप से"). Correct the ones that matter in `translations.json` ([Step 8](#step-8-optional-fix-a-translation-by-hand)).
- **Numbers must survive translation.** Each translation must have the same numbers as your English (3 litre, 12 inch, 4 hours), written 0 to 9. Marathi and Hindi digits like ३ are turned into 3 by the program first. If Evon writes a number as a word or changes it twice in a row, that language is marked for review and no clip is made.
- **Write "Tri-ply", not "Triply".** Evon writes names as they sound, so a joined-up word can be read as a made-up brand. Spell things the way you'd say them.

## Use it on your website

- Upload the language folders and `catalogue_audio.json` to the same place as your product images (your shop's file storage or a CDN). After each run, upload only the files that `report.csv` marks `new` or `changed`, and delete the ones marked `removed`.
- On a product page, look up the product's SKU and the shopper's language, and play that clip:

```javascript
const audio = await fetch("/audio/catalogue_audio.json").then(r => r.json());
const clip = audio[sku]?.clips[lang];          // lang like "hi-IN", from the site's language switch
if (clip) {
  player.src = `/audio/${clip.file}`;           // e.g. /audio/hi-IN/AK-305.ogg
  playButton.title = `${clip.name} (${clip.seconds} s)`;
}
```

- Show `clip.text` under the button too. It helps shoppers who are hard of hearing, and search engines can read it.
- Run the program after each catalogue export, for example once a week. A product with no clip for a language (marked `needs review`) shows no button for that language.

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
| `Error: Set LLM_BASE_URL, LLM_MODEL in your .env file, or pass --no-llm.` | The two Evon lines are missing from `.env`. | Copy them from [.env.example](.env.example) into `.env`: `LLM_BASE_URL=https://api.vachana.ai/v1` and `LLM_MODEL=evon-v3.5`. |
| `Error: Evon returned 403. Your key needs LLM access.` | Your Gnani key can't use Evon yet. | Ask Gnani to turn on LLM access for your key at [app.gnani.ai](https://app.gnani.ai), or use `--no-llm` for the sample ([Step 9](#step-9-optional-run-it-without-evon)). |
| `Error: Evon returned 403. The key is wrong or no longer active. ...` (or `401`) | The key was mistyped, deleted or switched off. | Copy a fresh key from [app.gnani.ai](https://app.gnani.ai) into `.env`. |
| `Error: Evon is busy (RateLimitError) on all 4 tries. Try again in a minute. Products already done are kept.` | Evon was busy, or your key used up its daily Evon tokens (100,000 a day on Free and Pay-as-you-go plans, reset at midnight IST). | Wait and run the same command again. It carries on from where it stopped. For a big catalogue, see [Cost](#cost). |
| `Needs review (no audio made, Evon asks again on the next run):` then a line like `AK-101 mr-IN: mr-IN must keep the numbers 3 in digits 0-9 (it has none)` | Evon's translation failed a check twice: a changed number, the wrong script, letters from another script, or a missing tag. `needs a name and a description` means Evon's reply couldn't be read at all. That language has no clip for that product yet (`needs review` in `report.csv`); everything else was made. | Run the same command again; only that translation is asked for again. If it keeps failing, reword your English (for example, write "3 Litre", not "three litre"). |
| `Error: Set LLM_API_KEY in your .env file to your key for ...` | `LLM_BASE_URL` points at another AI provider, and your Gnani key is never sent there. | Put that provider's key in `LLM_API_KEY`, or set `LLM_BASE_URL` back to `https://api.vachana.ai/v1`. |
| `Error from the LLM (Evon or the model in LLM_BASE_URL): ...` | Evon, or the AI service in `LLM_BASE_URL`, refused the request. The rest of the line says why. | Check `GNANI_API_KEY`, or `LLM_API_KEY` and `LLM_BASE_URL`, in `.env`. |
| `Error: Missing field 'X' in an input file. Check that file for a missing or misspelled name.` | A name the program needs is missing from [store.json](store.json) or `translations.json`, or is misspelled. | Compare your file with [Change the languages and voices](#change-the-languages-and-voices). |
| `Error: File not found: ...my_products.csv` | The file name or folder is wrong. | Check the spelling, and that the file is in this folder. |
| `Error: my_products.csv is not saved as UTF-8. In Excel, use File > Save As > "CSV UTF-8 (Comma delimited)".` | The file was saved in an older format. | Save it again as **CSV UTF-8**. |
| `Error: my_products.csv needs a column called 'name'. Its columns are: sku, title, description.` | A heading is missing or named differently. | Rename the heading in the first row to `sku`, `name` or `description`. See [Use your own catalogue](#use-your-own-catalogue). |
| `Error: my_products.csv has no products in it.` | The file has only a heading row, or is empty. | Check you exported the products. |
| `Error: Line 3 of my_products.csv: the SKU X-1 appears twice. Every SKU must be different.` | Two rows share a SKU. | Give each product its own SKU. |
| `Error: Line 2 of my_products.csv: the SKU 'X 1' must be letters, digits, '-', '_' or '.', with no spaces, ...` | The SKU has a space or another character that can't be in a file name. | Change it, or replace the space with `-`. |
| `Error: Line 2 of my_products.csv: X-1 has an empty name or description.` | A row is missing its name or description. | Fill it in, or delete the row. |
| `Error: Line 2 of my_products.csv: X-1 is 547 characters, over max_chars (400). ...` | That product's name and description are too long to speak. Nothing was charged. | Shorten the description, or raise `max_chars` in [store.json](store.json). |
| `Error: 'Shivanee' (hi-IN) is not a voice this cookbook uses. Choose one of: ...` | A voice in [store.json](store.json) is misspelled. | Use a name from [the 13 voices](#the-13-voices-7-female-6-male), exactly as written. |
| `Error: 'hindi' in store.json is not a language this program knows. Use one of: hi-IN, en-IN, ...` | A language in [store.json](store.json) isn't written as a code. | Use a code like `hi-IN`. |
| `Error: store.json needs a 'source_language' field.` | A required setting is missing. | Add it. See [Change the languages and voices](#change-the-languages-and-voices). |
| `Error: "voices" in store.json must list at least one language and its voice, like {"hi-IN": "Shivani"}.` | The `voices` setting is empty, or isn't written as `{ ... }` pairs. | Copy the `voices` part of the [blank template](#change-the-languages-and-voices). |
| `Error: Expecting ',' delimiter: line 2 column 2 ...` (or another `Expecting ...` message) | [store.json](store.json) (or `translations.json`, if you edited it) has a punctuation mistake near that line: a missing comma or quote, or an extra comma after the last item. | Compare that line with the [blank template](#change-the-languages-and-voices). |
| `Error: Unknown audio tag(s) ['chuckle'] in X-1: ...` | A tag in a description is misspelled or not supported. | Use only the [13 tags](#add-feelings-with-audio-tags). |
| `Error: sample_translations.json has no saved translation for X-9 as written now. ...` | You used `--no-llm` with a product that has no saved translation. In a free check of your own file, this means everything else passed. | For a real run, leave out `--no-llm`, so Evon translates it. |
| `Error: The clip for AK-101 hi-IN came back silent. ...` | Timbre sent back audio with no sound in it. | Run the same command again. Everything already made is kept. |
| `Retrying (1 of 3): the API sent back empty audio` | A temporary hiccup at Gnani's end. | Nothing. The program tries again by itself. |
| `.env.txt` instead of `.env` (Windows) | Notepad added `.txt` when saving. | Run `ren .env.txt .env` in the terminal. |
| Everything is made again, and paid for again | You used a different `--out` folder, or deleted `out`. | Use the same `--out` folder every time for the same store. |
| A translation sounds wrong, or is read like English | Evon chose an odd word, or the text is in English letters. | Correct it in `translations.json` ([Step 8](#step-8-optional-fix-a-translation-by-hand)). See [Which languages does Gnani Timbre 3 speak in this cookbook?](#which-languages-does-gnani-timbre-3-speak-in-this-cookbook) |

## How it works, in one picture

```mermaid
flowchart LR
  A[catalogue.csv<br/>sku, name,<br/>description] --> B[compare with<br/>last run]
  S[store.json<br/>languages, voices] --> B
  B -->|unchanged| R[reuse the<br/>old clips]
  B -->|new text, no<br/>translation yet| E[Evon translates<br/>all languages<br/>in one request]
  B -->|translation saved,<br/>voice changed| T
  E --> C[check numbers,<br/>script, tags]
  C -->|fails twice| V[needs review,<br/>no clip]
  C --> T[Timbre 3 speaks<br/>each language]
  T --> O[out/lang/SKU.ogg<br/>catalogue_audio.json<br/>report.csv]
  R --> O
  B -->|gone from the CSV| D[delete its clips]
```

Reading it left to right: **compare with last run** checks each product against `out/catalogue_audio.json`; unchanged products **reuse the old clips** for free. **Evon** is asked only when a product's words have no saved translation in `out/translations.json`; a translation that **fails twice** gets no clip until the next run. **Timbre 3** then speaks each language that changed, and products **gone from the CSV** have their clips deleted.

## For developers: how the code works

Everything is in one file, [voice_catalogue.py](voice_catalogue.py). The main pieces:

| Part of the file | What it does |
|---|---|
| `timbre-client` block (top) | A small client for the Timbre 3 REST API, shared by every cookbook. It retries empty audio and temporary 429 or 5xx errors (up to 3 retries) and fixes the 44-byte WAV header. The same block is used in the other Timbre cookbooks, so if you change it, change it there too. `keep_sample()` in it is not used here. |
| [dry_run.py](dry_run.py) (separate file) | Swaps `requests.post` for a fake that returns placeholder bytes instead of OGG audio. Runs `voice_catalogue.py` unchanged, logs every request to `out/dry_run_requests.json` under the folder you run it from (not under `--out`) and prints the billable character count. Evon is not faked, so use `--no-llm`. |
| `ALLOWED_TAGS`, `check_tags()`, `check_voice()` | The 13 supported tags and the 13 voices, checked before any paid request. |
| `load_store()`, `load_catalogue()`, `clean_html()` | Read and check [store.json](store.json) and the CSV: columns, SKUs, empty rows, `max_chars`, HTML from shop exports, tags. **The input format changes in `load_catalogue()`; voices and languages change in `store.json`** ([how](#change-the-input-format-the-voices-or-the-languages)). |
| `AUDIO`, `EXT` (just under the client block) | The output format and file extension, in one place. See [Timbre](#timbre-one-paced-request-per-clip) below. |
| `spoken()` | Builds the words said for a product, `"{name}. {description}"`, in every language. Change it here to add a column (a brand, say). |
| `source_key()`, `clip_key()` | Content hashes that decide what has changed. |
| `SYSTEM`, `ask_evon()`, `translate()`, `check_translation()`, `tidy()`, `plain_digits()`, `parse_json()` | One JSON request per product for all target languages, checked per language, with one retry that says what to fix. `ask_evon()` waits 1.1 s between calls (Evon takes about 1 request a second per key) and tries up to `EVON_TRIES` (4) times when Evon is busy; `temperature` is 0.2, low so the wording stays close between runs. |
| `llm_api_key()`, `thinking_off()` | Which key goes to the LLM (`LLM_API_KEY`, else the Gnani key, but only to a Gnani host), and `LLM_REASONING_EFFORT`. Reads `LLM_BASE_URL` and `LLM_MODEL` from `.env`. |
| `speak()`, `seconds_of()` | One paced Timbre request per clip (1.05 s apart), and the clip's length read from the Ogg or WAV file. |
| `voice_catalogue()`, `main()` | The plan, the loop over products, removals, the output files and the command-line options. |

### Change the input format, the voices or the languages

- **Input format: `load_catalogue()`.** It reads [catalogue.csv](catalogue.csv) (see [Example: one row, explained](#example-one-row-explained)) with `csv.DictReader`, as `utf-8-sig` so Excel's byte-order mark is fine. To read JSON, a database or a shop API instead, replace the line `rows = list(csv.DictReader(f))` (and the `open()` around it) so `rows` is a list of dicts with `sku`, `name` and `description` keys. Values may be numbers; they are turned into text. The checks below that line (SKU, duplicates, empty fields, HTML, `max_chars`, tags) still apply.
- **Voices and languages: [store.json](store.json).** `voices` maps a language code to a Timbre 3 voice, and `source_language` is the language the input is written in. `load_store()` checks both against `LANGUAGE_NAMES` and `VOICES`. To add a language the program doesn't know yet, add it to `LANGUAGE_NAMES` and its Unicode block to `SCRIPTS`.
- **The words spoken: `spoken()`.** `"{name}. {description}"` in every language; add a column (a brand, say) here.
- Headings are matched case-insensitively, extra columns are ignored, and a small set of HTML tags (`p`, `br`, `li`, `strong` and so on) is stripped and entities unescaped, because shop exports carry them and Timbre would read them out. Anything else in angle brackets must be one of the 13 audio tags.

### Two caches decide what is paid for

Translations are keyed by the **source text** (`source_key()`, a SHA-1 of the name and description), clips by **everything that changes the sound** (`clip_key()`, a SHA-1 of `[MODEL, voice, language, text, AUDIO]`):

- `translations.json` maps `source_key` to the translations. A price change, a reordered CSV or a renamed SKU with the same words never calls Evon again; two SKUs with the same words share one translation. Old entries are kept, so going back to an earlier description is free. Any edit to a name or description, even one word, gives a new `source_key`, so that product is translated again (and the hand corrections in its old entry no longer apply).
- `catalogue_audio.json` stores each clip's `clip_key`. A clip is made again only when its spoken text, voice, language, the Timbre model or `AUDIO` changes, which also covers hand-edited translations and voice changes in `store.json`.
- SKUs in the manifest but not in the CSV are removed, and their files deleted.
- Both files are written after every product, so `Ctrl + C`, a dropped connection or Evon's daily limit loses nothing that was paid for.

### Evon: one request per product, checked per language

Evon gets the English name and description as JSON and, with `response_format: json_object`, returns one object with a key per language code, like `{"hi-IN": {"name": "तांबे की पानी की बोतल, 1 लीटर", "description": "..."}, "mr-IN": {...}, "ta-IN": {...}}`. Each language is checked on its own; good ones are kept, and only the failures go into the retry message:

```python
if numbers(text) != numbers(source):
    return (f"{language} must keep the numbers {', '.join(numbers(source)) or '(none)'} in digits 0-9 "
            f"(it has {', '.join(numbers(text)) or 'none'})")
if TAG_RE.findall(text) != TAG_RE.findall(source):
    return f"{language} must keep the audio tags exactly as in the source"
if language in SCRIPTS:
    ...
    others = sorted({c for c in letters if 0x0900 <= ord(c) <= 0x0DFF and not low <= ord(c) <= high})
```

- **Numbers** are compared as sorted lists of `[0-9]+`, so word order can change but values can't. `tidy()` first turns script digits (३) into ASCII, because Marathi translations often use them, and replaces the Devanagari danda (।) with a full stop in non-Devanagari languages, because Evon sometimes ends Tamil sentences with it.
- **Script**: at least half the letters must be in the language's Unicode block, and none may come from another Indic block. Evon can slip a single Telugu letter into a Tamil word; this catches it.
- A language that fails twice gets no clip, is listed as `needs review`, and isn't cached, so the next run asks again. Meaning errors ("warm" for "cool") pass every check, which is why a human review step matters.

### Timbre: one paced request per clip

Each clip is one `POST` to the Timbre 3 REST API. This is the request `speak()` sends, through the client's `synthesize()`:

```python
requests.post(
    "https://api.vachana.ai/api/v1/tts/inference",
    headers={"X-API-Key-ID": os.environ["GNANI_API_KEY"], "Content-Type": "application/json"},
    json={"text": "तांबे की पानी की बोतल, 1 लीटर. शुद्ध तांबे से बनी, ...",
          "model": "timbre-v3.0", "voice": "Shivani", "language": "hi-IN",
          "audio_config": {"sample_rate": 48000, "encoding": "oggopus", "container": "ogg",
                           "num_channels": 1, "sample_width": 2}},
    timeout=60,
)  # the response body is the audio file
```

- **To change the format**, edit the one line `AUDIO = AudioConfig(sample_rate=48000, encoding="oggopus", container="ogg")` just under the client block. With Ogg Opus (`encoding="oggopus"`, `container="ogg"`), `sample_rate` 48000, 24000, 16000 and 8000 are all accepted. For WAV use `AudioConfig(sample_rate=24000)` (16-bit PCM; 48000, 44100, 24000, 22050, 16000 and 8000 are used across the cookbooks). File names follow `EXT`, `seconds_of()` reads both Ogg and WAV, and `AUDIO` is part of `clip_key`, so the next run re-makes every clip in the new format and deletes the old files. Use the same `--out` folder.
- Ogg Opus keeps a 10-second clip to about 100 KB (the sample clips are 84 to 139 KB), about a tenth of 48 kHz WAV. 40,000 clips is still about 4 GB, so serve them from file storage or a CDN. The Ogg length is the last page's granule position minus the Opus pre-skip, with no decoder needed.
- Requests are spaced 1.05 s apart, because Timbre takes 60 requests a minute per key (skipped in a dry run). A 10,000-product, 4-language catalogue is about 40,000 requests, so the first full run takes about 12 hours; later runs take minutes.
- `out/catalogue_audio.json` has the shape `{sku: {"source": key, "clips": {lang: {file, seconds, voice, key, name, text}}}}`. The other outputs are listed in [Step 6](#step-6-listen-to-your-result).

### Command-line options

| Option | Default | Meaning |
|---|---|---|
| `--catalogue` | `catalogue.csv` | The product CSV, with `sku`, `name` and `description` columns |
| `--store` | `store.json` | Languages, voices and `max_chars` |
| `--out` | `out` | Where everything is saved. Use the same folder every time, so unchanged products are reused |
| `--llm` / `--no-llm` | `--llm` | `--no-llm` uses the translations saved in `--replay` instead of asking Evon (free) |
| `--replay` | `sample_translations.json` | The saved translations used by `--no-llm` |

Defaults are found next to the script, so it runs from any folder.

## Before it goes live

- **Have a native speaker check every language** before the audio goes on your site. Evon can change the meaning of a word without breaking any check. For safety instructions, food claims or anything a shopper relies on, a person must approve the words.
- **The audio says exactly what your description says.** Claims like "leak-proof" or "pure copper" are yours, in four languages.
- **Show the text with the audio,** so shoppers who can't hear it still get it.
- The store, the products and the voices in the sample are made up. Shivani, Riyaa, Vasudha and Lakshmi are Timbre 3 voices, not real people.

## Cost

You pay for two things, and only for products that are new or changed:

- **Evon: one request per new or changed product.** 4 requests and 1,941 tokens (tokens are the small pieces of text an AI model is billed by) for the sample, about 485 tokens a product for three languages. The week-2 update used 2 requests and 964 tokens.
- **Timbre 3: every clip it makes.** About 2,165 billable characters for the 16 sample clips (exactly 2,165 with the saved translations; 2,167 with Evon's fresh wording in Step 5), about 540 characters a product for four languages. The week-2 update made 8 clips for 1,056 characters, and correcting one translation by hand cost 139.

The rates:

| Service | What it does here | Price |
|---|---|---|
| Evon (`evon-v3.5`) | Translating each product | Per 1 million tokens: ₹14 input, ₹55 output, ₹4 cached input |
| Timbre 3 (`timbre-v3.0`) | Speaking each product in each language | ₹18 per 10,000 characters (₹1.80 per 1,000) |

At these rates, the sample catalogue is about ₹4: ₹3.90 Timbre and under ₹0.11 Evon. The week-2 update is about ₹1.95 (₹1.90 Timbre, about ₹0.05 Evon), and the hand correction about ₹0.25.

**For a whole store**, the sample suggests about ₹1 a product for four languages. 10,000 products come to roughly ₹9,750 of Timbre and up to about ₹270 of Evon, once. After that, you pay only for what changes: 200 changed products in a week is about ₹200. Two limits matter at this size:

- **Evon's daily limit.** On Free and Pay-as-you-go plans, Evon takes 100,000 tokens a day, which is about 200 products. The program stops with `Evon is busy` when the limit is reached; run it again the next day and it carries on. For a big first run, ask Gnani about a higher limit, or point `LLM_BASE_URL` at another model (see "Use another AI model instead of Evon" in the main cookbooks README).
- **Timbre's speed limit.** 60 requests a minute means about 12 hours for 40,000 clips. Run it overnight; it picks up where it stopped.

[Step 4](#step-4-test-it-for-free) tells you the characters before you spend anything. Without `--no-llm`, a test run calls Evon for real, and Evon is billed.

Rates are from [app.gnani.ai](https://app.gnani.ai) as of 25 Nov 2026 and can change, so check there before you plan a budget.

> **Last tested:** 3 Dec 2026 with `evon-v3.5` and `timbre-v3.0`, Python 3.14. Hindi, English, Marathi and Tamil were tested; the store and products are made up.

## Next steps

Other Gnani cookbooks that build on this one:

- **Game localisation pipeline**, the same translate-then-voice idea for game dialogue, with a voice per character
- **Smart-home announcements**, for keeping a cache of clips that play without making them again
- **Brand pronunciation management**, to control how Timbre says your brand and product names
- **Voice search for a product catalogue**, to let shoppers find the same products by saying their names

## FAQ

- **How much does Gnani Timbre 3 cost, and can I try it free?** Gnani Timbre 3 costs ₹18 per 10,000 characters (₹0.0018 each); with Evon, about ₹1 a product for four languages ([Cost](#cost)). The test in [Step 4](#step-4-test-it-for-free) is free and needs no real key.
- **Which voices can I use, and which are female?** Any of the 13 voices in any language: 7 female, 6 male ([the list](#the-13-voices-7-female-6-male)).
- **Which languages does Gnani Timbre 3 speak for product audio?** In this cookbook, Gnani Timbre 3 speaks Hindi, English, Marathi and Tamil (tested); Bengali, Telugu, Kannada, Malayalam, Gujarati and Punjabi are allowed but not tested. Evon translates the English catalogue into each.
- **Does this cookbook pay Gnani Timbre 3 again for unchanged products?** No. Clips and translations are kept in `out/`, so Gnani Timbre 3 and Evon are paid only for new or edited products, and a price change costs nothing.
- **Do I need to code to make product audio with Gnani Timbre 3?** No. You export a CSV, edit `store.json` and paste the commands; adding the play button to your website needs a web developer.
- **What audio format does Gnani Timbre 3 make here?** Ogg Opus, about 100 KB per 10 seconds, which Chrome, Edge and Firefox play. WAV is a one-line change ([how](#timbre-one-paced-request-per-clip)).

<details>
<summary><strong>Full script</strong> (the whole of voice_catalogue.py, for reading on the web)</summary>

```python voice_catalogue.py
"""Turn a product catalogue CSV into spoken product descriptions in four languages: Evon translates, Timbre 3 speaks.

Re-runs compare every row with the last run, so only new or changed products are translated and voiced again.

Voice the sample catalogue (4 products, Hindi, English, Marathi and Tamil):
    python3 voice_catalogue.py
Next week's export, with one product changed, one added and one removed:
    python3 voice_catalogue.py --catalogue catalogue_week2.csv
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import html
import json
import os
import re
import struct
import time
import unicodedata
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

# The output format, in one place. Ogg Opus keeps files small for a product page. For WAV instead, use
# AudioConfig(sample_rate=24000): files are named .wav and lengths are still read. A change here re-makes every clip.
AUDIO = AudioConfig(sample_rate=48000, encoding="oggopus", container="ogg")
EXT = "." + AUDIO["container"]  # .ogg, or .wav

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


def check_tags(text: str, where: str) -> None:
    """Fail fast on tags the API would silently drop."""
    unknown = sorted({t for t in TAG_RE.findall(text) if t not in ALLOWED_TAGS})
    if unknown:
        raise ValueError(
            f"Unknown audio tag(s) {unknown} in {where}: {text[:60]!r}. "
            "The API strips unknown tags without an error, so fix them first."
        )


def check_voice(voice: str, where: str) -> None:
    if voice not in VOICES:
        raise ValueError(f"'{voice}' ({where}) is not a voice this cookbook uses. Choose one of: {', '.join(VOICES)}.")


LANGUAGE_NAMES = {
    "hi-IN": "Hindi", "en-IN": "Indian English", "mr-IN": "Marathi", "ta-IN": "Tamil", "te-IN": "Telugu",
    "kn-IN": "Kannada", "ml-IN": "Malayalam", "bn-IN": "Bengali", "gu-IN": "Gujarati", "pa-IN": "Punjabi",
}
# The Unicode block each language is written in, to catch a "translation" that came back in English.
SCRIPTS = {
    "hi-IN": (0x0900, 0x097F), "mr-IN": (0x0900, 0x097F), "bn-IN": (0x0980, 0x09FF), "pa-IN": (0x0A00, 0x0A7F),
    "gu-IN": (0x0A80, 0x0AFF), "ta-IN": (0x0B80, 0x0BFF), "te-IN": (0x0C00, 0x0C7F), "kn-IN": (0x0C80, 0x0CFF),
    "ml-IN": (0x0D00, 0x0D7F),
}
SKU_RE = re.compile(r"^[A-Za-z0-9._-]+$")  # the SKU becomes the file name, so keep it file-safe
# Shop exports (Shopify, WooCommerce) put HTML in descriptions. These are removed before anything is spoken.
HTML_RE = re.compile(r"</?(p|br|b|strong|i|em|u|span|div|ul|ol|li|h[1-6]|a)(\s[^<>]*)?/?>", re.I)
NUMBER_RE = re.compile(r"[0-9]+")  # 0-9 only: a Hindi digit like ३ counts as a changed number


# ---------------------------------------------------------------------------
# Read and check the settings and the catalogue, before anything is paid for
# ---------------------------------------------------------------------------

def load_store(path: Path) -> dict:
    store = json.loads(path.read_text(encoding="utf-8-sig"))  # -sig: Notepad may add an invisible mark at the start
    for key in ("source_language", "voices"):
        if key not in store:
            raise ValueError(f"{path.name} needs a {key!r} field.")
    voices = store["voices"]
    if not isinstance(voices, dict) or not voices:
        raise ValueError(f"\"voices\" in {path.name} must list at least one language and its voice, "
                         "like {\"hi-IN\": \"Shivani\"}.")
    for language, voice in voices.items():
        if language not in LANGUAGE_NAMES:
            raise ValueError(f"'{language}' in {path.name} is not a language this program knows. "
                             f"Use one of: {', '.join(LANGUAGE_NAMES)}.")
        check_voice(voice, language)
    if store["source_language"] not in LANGUAGE_NAMES:
        raise ValueError(f"source_language '{store['source_language']}' is not a language this program knows. "
                         f"Use one of: {', '.join(LANGUAGE_NAMES)}.")
    store.setdefault("max_chars", 400)
    return store


def clean_html(text: str) -> str:
    """Drop HTML tags and entities from a shop export, keep Timbre's audio tags."""
    return " ".join(html.unescape(HTML_RE.sub(" ", text)).split())


def load_catalogue(path: Path, max_chars: int) -> list[dict]:
    """The products, checked. To read another format, change only how `rows` is made: a list of dicts
    with sku, name and description keys. Everything below it stays the same."""
    try:
        with open(path, encoding="utf-8-sig", newline="") as f:  # -sig: Excel adds an invisible mark at the start
            rows = list(csv.DictReader(f))
    except UnicodeDecodeError:
        raise ValueError(f"{path.name} is not saved as UTF-8. In Excel, use File > Save As > "
                         "\"CSV UTF-8 (Comma delimited)\".") from None
    if not rows:
        raise ValueError(f"{path.name} has no products in it.")
    columns = [c.strip().lower() for c in rows[0].keys() if c]
    for needed in ("sku", "name", "description"):
        if needed not in columns:
            raise ValueError(f"{path.name} needs a column called {needed!r}. Its columns are: {', '.join(columns)}.")
    products, seen = [], set()
    for line, row in enumerate(rows, start=2):  # line 1 is the header
        # Skip cells past the last heading (key None); numbers from a JSON or database source become text.
        row = {k.strip().lower(): ("" if v is None else str(v)).strip() for k, v in row.items() if k}
        sku = row["sku"]
        if not SKU_RE.match(sku):
            raise ValueError(f"Line {line} of {path.name}: the SKU {sku!r} must be letters, digits, '-', '_' or '.', "
                             "with no spaces, because it becomes the audio file's name.")
        if sku in seen:
            raise ValueError(f"Line {line} of {path.name}: the SKU {sku} appears twice. Every SKU must be different.")
        seen.add(sku)
        name, description = clean_html(row["name"]), clean_html(row["description"])
        if not name or not description:
            raise ValueError(f"Line {line} of {path.name}: {sku} has an empty name or description.")
        text = spoken(name, description)
        if len(text) > max_chars:
            raise ValueError(f"Line {line} of {path.name}: {sku} is {len(text)} characters, over max_chars "
                             f"({max_chars}). Shorten the description, or raise max_chars in store.json.")
        check_tags(text, sku)
        products.append({"sku": sku, "name": name, "description": description})
    return products


def source_key(product: dict) -> str:
    """The same name and description always give the same key, wherever the row is in the file."""
    text = json.dumps([product["name"], product["description"]], ensure_ascii=False)
    return hashlib.sha1(text.encode("utf-8")).hexdigest()[:12]


def spoken(name: str, description: str) -> str:
    """What is said for one product, in any language. Prices are never spoken."""
    return f"{name}. {description}"


def clip_key(text: str, voice: str, language: str) -> str:
    """Changes when anything that changes the sound changes: the words, voice, language, model or audio format."""
    parts = [MODEL, voice, language, text, AUDIO]
    return hashlib.sha1(json.dumps(parts, ensure_ascii=False, sort_keys=True).encode("utf-8")).hexdigest()[:12]


# ---------------------------------------------------------------------------
# Evon: one request per product, all languages at once
# ---------------------------------------------------------------------------

SYSTEM = (
    "You translate product listings for an Indian online store from {source} into {targets}. "
    "Write it the way a friendly shop assistant would say it aloud to a customer: simple, everyday words "
    "that people really use, not a word-for-word translation and not formal or bookish words. "
    "Where Indians normally say the English word while shopping (gas, induction, steel, cooker, handle, lid, bottle), "
    "keep that word, written in the language's own script. Keep every fact and add nothing. "
    "Brand and model names are names: write them in each language's own script as they sound. "
    "Keep every number in the digits 0-9 exactly as written, never as words or in another script's digits. "
    "Copy any audio tag such as <pauses> exactly, in English. "
    "Reply with one JSON object with exactly these keys: {codes}. "
    'Each value is {{"name": the product name, "description": the description}}, written in that language\'s own script.'
)
EVON_TRIES = 4
LAST_EVON = [0.0]  # when the last Evon call went out


def numbers(text: str) -> list[str]:
    """Every number, sorted, so word order can change between languages but values cannot."""
    return sorted(NUMBER_RE.findall(text))


def plain_digits(text: str) -> str:
    """Marathi, Hindi and other scripts have their own digits (३ for 3). Turn them into 0-9 so the check is fair."""
    return "".join(str(d) if (d := unicodedata.decimal(c, None)) is not None and not c.isascii() else c for c in text)


def tidy(text: str, language: str) -> str:
    """Fix two slips without asking Evon again: script digits, and the Hindi full stop (।) in a non-Devanagari language."""
    text = plain_digits(text.strip())
    if SCRIPTS.get(language) != SCRIPTS["hi-IN"]:
        text = text.replace("।", ".")
    return text


def parse_json(text: str) -> dict:
    """Evon's JSON, even with a code fence or a lead-in line around it. {} if there is none: translate() asks again."""
    text = text.strip()
    try:
        return json.loads(text)
    except ValueError:
        match = re.search(r"\{.*\}", text, re.S)
        return json.loads(match.group(0)) if match else {}


def check_translation(product: dict, language: str, item) -> str:
    """Empty string if this translation can be spoken as is, else what is wrong with it."""
    if not isinstance(item, dict) or not all(isinstance(item.get(k), str) and item[k].strip()
                                             for k in ("name", "description")):
        return f"{language} needs a name and a description"
    source = spoken(product["name"], product["description"])
    text = spoken(item["name"], item["description"])
    if numbers(text) != numbers(source):
        return (f"{language} must keep the numbers {', '.join(numbers(source)) or '(none)'} in digits 0-9 "
                f"(it has {', '.join(numbers(text)) or 'none'})")
    if TAG_RE.findall(text) != TAG_RE.findall(source):
        return f"{language} must keep the audio tags exactly as in the source"
    if language in SCRIPTS:
        low, high = SCRIPTS[language]
        letters = [c for c in TAG_RE.sub("", text) if c.isalpha()]
        if sum(low <= ord(c) <= high for c in letters) < len(letters) / 2:
            return f"{language} must be written in {LANGUAGE_NAMES[language]} script"
        # Evon can slip a letter from a neighbouring script into a word (a Telugu letter in Tamil, say).
        others = sorted({c for c in letters if 0x0900 <= ord(c) <= 0x0DFF and not low <= ord(c) <= high})
        if others:
            return f"{language} has letters from another script ({' '.join(others)}); use only {LANGUAGE_NAMES[language]} letters"
    return ""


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


def ask_evon(llm, usage: dict, messages: list[dict]) -> str:
    """One Evon request, retried when it is busy."""
    import openai

    for attempt in range(1, EVON_TRIES + 1):
        wait = LAST_EVON[0] + 1.1 - time.monotonic()  # Evon allows about 1 request per second per key
        if wait > 0:
            time.sleep(wait)
        LAST_EVON[0] = time.monotonic()
        try:
            response = llm.chat.completions.create(
                model=os.environ["LLM_MODEL"],
                temperature=0.2,
                **thinking_off(),  # a short listing doesn't need Evon to think first
                response_format={"type": "json_object"},  # without it Evon can close the JSON early
                messages=messages,
            )
            break
        except (openai.RateLimitError, openai.InternalServerError, openai.APIConnectionError) as err:
            if attempt == EVON_TRIES:
                raise ValueError(f"Evon is busy ({err.__class__.__name__}) on all {EVON_TRIES} tries. "
                                 "Try again in a minute. Products already done are kept.") from None
            time.sleep(2 * attempt)
        except openai.APIStatusError as err:
            hint = ("" if err.status_code not in (401, 403)
                    else " Your key needs LLM access." if "scope" in str(err).lower()
                    else " The key is wrong or no longer active. Copy a fresh one from https://app.gnani.ai into .env.")
            raise ValueError(f"Evon returned {err.status_code}.{hint}") from None
    usage["calls"] += 1
    usage["tokens"] += getattr(response.usage, "total_tokens", 0) or 0
    return response.choices[0].message.content or ""


def translate(llm, usage: dict, product: dict, source: str, targets: list[str]) -> tuple[dict, dict]:
    """Evon's translations, checked. Returns (good translations, {language: problem}). One retry that says what to fix."""
    codes = ", ".join(targets)
    system = SYSTEM.format(source=LANGUAGE_NAMES[source], codes=codes,
                           targets=", ".join(f"{LANGUAGE_NAMES[t]} ({t})" for t in targets))
    messages = [{"role": "system", "content": system},
                {"role": "user", "content": json.dumps({"name": product["name"],
                                                        "description": product["description"]}, ensure_ascii=False)}]
    good, problems = {}, {}
    for _ in range(2):
        content = ask_evon(llm, usage, messages)
        try:
            answer = parse_json(content)
        except ValueError:
            answer = {}
        problems = {}
        for language in targets:
            if language in good:
                continue
            item = answer.get(language) if isinstance(answer, dict) else None
            if isinstance(item, dict):
                item = {k: tidy(v, language) if isinstance(v, str) else v for k, v in item.items()}
            problem = check_translation(product, language, item)
            if problem:
                problems[language] = problem
            else:
                good[language] = {"name": item["name"].strip(), "description": item["description"].strip()}
        if not problems:
            break
        messages += [{"role": "assistant", "content": content},
                     {"role": "user", "content": "Fix this and send the whole JSON again: "
                                                 + "; ".join(problems.values()) + "."}]
    return good, problems


# ---------------------------------------------------------------------------
# Timbre: one clip per product per language, made only when its text or voice changed
# ---------------------------------------------------------------------------

LAST_TIMBRE = [0.0]  # when the last Timbre request went out


def speak(client: TimbreClient, text: str, voice: str, language: str, path: Path) -> None:
    wait = LAST_TIMBRE[0] + 1.05 - time.monotonic()  # Timbre takes 60 requests a minute per key
    if wait > 0 and not os.getenv("TIMBRE_DRY_RUN"):
        time.sleep(wait)
    LAST_TIMBRE[0] = time.monotonic()
    client.synthesize(text, voice=voice, model=MODEL, language=language, audio_config=AUDIO, output_file=path)


def seconds_of(path: Path) -> float | None:
    """Length of a clip in seconds. None if it isn't real audio (a free test of Ogg output)."""
    data = path.read_bytes()
    if data[:4] == b"RIFF":  # WAV: the client has already fixed the header, so the frame count is right
        import io
        import wave

        with wave.open(io.BytesIO(data)) as w:
            return w.getnframes() / w.getframerate()
    # Ogg Opus: the sample count on the last page, minus the encoder's pre-skip. No decoder needed.
    last, head = data.rfind(b"OggS"), data.find(b"OpusHead")
    if last < 0 or head < 0 or len(data) < last + 14:
        return None
    granule = struct.unpack("<q", data[last + 6:last + 14])[0]
    pre_skip = struct.unpack("<H", data[head + 10:head + 12])[0]
    return max(0.0, (granule - pre_skip) / 48000)  # Opus always counts at 48 kHz


def show(secs: float | None) -> str:
    return "  --" if secs is None else f"{secs:4.1f}s"


def save_json(path: Path, data) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


# ---------------------------------------------------------------------------
# The run: plan, translate what's missing, voice what changed, tidy up what was removed
# ---------------------------------------------------------------------------

def voice_catalogue(args) -> None:
    store = load_store(args.store)
    products = load_catalogue(args.catalogue, store["max_chars"])
    source, voices = store["source_language"], store["voices"]
    targets = [lang for lang in voices if lang != source]

    out = args.out
    manifest_path, cache_path = out / "catalogue_audio.json", out / "translations.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8")) if manifest_path.exists() else {}
    cache = json.loads(cache_path.read_text(encoding="utf-8")) if cache_path.exists() else {}

    # Which products need Evon: translations are kept by the text they came from, so an unchanged row never asks again.
    need = [p for p in products if any(lang not in cache.get(source_key(p), {}) for lang in targets)]
    llm, usage = None, {"calls": 0, "tokens": 0}
    if need and args.llm:
        missing = [k for k in ("LLM_BASE_URL", "LLM_MODEL") if not os.getenv(k, "").strip()]
        if missing:
            raise ValueError(f"Set {', '.join(missing)} in your .env file, or pass --no-llm.")
        import logging

        from openai import OpenAI
        logging.getLogger("httpx").setLevel(logging.WARNING)  # don't log request URLs
        llm = OpenAI(base_url=os.environ["LLM_BASE_URL"], api_key=llm_api_key(), max_retries=0)
    elif need:
        replay = json.loads(args.replay.read_text(encoding="utf-8"))
        lacking = [p["sku"] for p in need if any(lang not in replay.get(source_key(p), {}) for lang in targets)]
        if lacking:
            raise ValueError(f"{args.replay.name} has no saved translation for {', '.join(lacking)} as written now. "
                             "Leave out --no-llm so Evon translates it.")
        for p in need:
            cache[source_key(p)] = replay[source_key(p)]

    current = {p["sku"] for p in products}
    removed = [sku for sku in manifest if sku not in current]

    def planned(p: dict) -> str:
        old = manifest.get(p["sku"])
        if old is None:
            return "new"
        same_voices = {lang: c.get("voice") for lang, c in old.get("clips", {}).items()} == voices
        return "unchanged" if old.get("source") == source_key(p) and same_voices else "changed"

    status = {p["sku"]: planned(p) for p in products}
    counts = {s: sum(v == s for v in status.values()) for s in ("new", "changed", "unchanged")}
    print(f"{store.get('store', args.catalogue.name)}: {len(products)} products, "
          f"{len(voices)} languages ({', '.join(voices)})")
    print(f"Plan: {counts['new']} new, {counts['changed']} changed, {counts['unchanged']} unchanged, "
          f"{len(removed)} removed. Evon: {len(need) if llm else 0} product(s) to translate.")

    client = TimbreClient()
    billable, made, reused, report, review = 0, 0, 0, [], []
    for product in products:
        sku, key = product["sku"], source_key(product)
        texts = {source: {"name": product["name"], "description": product["description"]}}
        problems = {}
        if llm is not None and any(lang not in cache.get(key, {}) for lang in targets):
            todo = [lang for lang in targets if lang not in cache.get(key, {})]
            good, problems = translate(llm, usage, product, source, todo)
            if good:
                cache.setdefault(key, {"sku": sku, "source": texts[source]}).update(good)
                save_json(cache_path, cache)  # saved after every product, so a stopped run picks up here
        texts.update({lang: cache[key][lang] for lang in targets if lang in cache.get(key, {})})

        entry = manifest.get(sku, {})
        clips, line = {}, []
        for language, voice in voices.items():
            if language not in texts:
                problem = problems.get(language, "no translation")
                review.append(f"{sku} {language}: {problem}")
                report.append({"sku": sku, "language": language, "status": "needs review", "seconds": "",
                               "file": "", "text": problem})
                line.append(f"{language}  review")
                continue
            text = spoken(texts[language]["name"], texts[language]["description"])
            ck = clip_key(text, voice, language)
            path = out / language / f"{sku}{EXT}"
            old = entry.get("clips", {}).get(language, {})
            if old.get("key") == ck and path.exists():
                reused += 1
                clip_status = "unchanged"
            else:
                check_tags(text, f"{sku} {language}")
                speak(client, text, voice, language, path)
                billable += len(text)
                made += 1
                clip_status = "new" if not old else "changed"
            secs = seconds_of(path)
            if secs == 0.0:
                raise ValueError(f"The clip for {sku} {language} came back silent. Run it again; "
                                 "everything made so far is kept.")
            if old.get("file") and old["file"] != f"{language}/{sku}{EXT}":
                (out / old["file"]).unlink(missing_ok=True)  # the format changed: drop the old file
            clips[language] = {"file": f"{language}/{sku}{EXT}", "seconds": None if secs is None else round(secs, 1),
                               "voice": voice, "key": ck, "name": texts[language]["name"], "text": text}
            report.append({"sku": sku, "language": language, "status": clip_status,
                           "seconds": "" if secs is None else f"{secs:.1f}", "file": clips[language]["file"],
                           "text": text})
            line.append(f"{language} {show(secs)}")
        manifest[sku] = {"source": key, "clips": clips}
        save_json(manifest_path, manifest)  # after every product, so Ctrl+C or a busy API loses nothing paid for
        if status[sku] == "unchanged" and any(r["sku"] == sku and r["status"] != "unchanged" for r in report):
            status[sku] = "changed"  # e.g. a translation corrected by hand in translations.json
        print(f"  {sku:<8} {status[sku]:<9} {'  '.join(line)}  {product['name']}")

    for sku in removed:  # products no longer in the catalogue: delete their clips so the site can't play them
        for clip in manifest.pop(sku).get("clips", {}).values():
            (out / clip["file"]).unlink(missing_ok=True)
        report.append({"sku": sku, "language": "", "status": "removed", "seconds": "", "file": "", "text": ""})
        print(f"  {sku:<8} removed")
    save_json(manifest_path, manifest)
    save_json(cache_path, cache)
    with open(out / "report.csv", "w", newline="", encoding="utf-8-sig") as f:  # -sig so Excel shows Hindi correctly
        writer = csv.DictWriter(f, fieldnames=["sku", "language", "status", "seconds", "file", "text"])
        writer.writeheader()
        writer.writerows(report)
    if review:
        print("Needs review (no audio made, Evon asks again on the next run):")
        for item in review:
            print(f"  {item}")
    print(f"Saved catalogue_audio.json, translations.json and report.csv to {out}. Made {made} clips, "
          f"reused {reused}, removed {len(removed)} product(s). Billable characters: {billable}. "
          f"Evon: {usage['calls']} call(s), {usage['tokens']} tokens.")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--catalogue", type=Path, default=HERE / "catalogue.csv",
                        help="the product CSV, with sku, name and description columns")
    parser.add_argument("--store", type=Path, default=HERE / "store.json", help="languages, voices and limits")
    parser.add_argument("--out", type=Path, default=HERE / "out",
                        help="where the audio goes. Use the same folder every time, so unchanged products are reused")
    parser.add_argument("--llm", action=argparse.BooleanOptionalAction, default=True,
                        help="--no-llm uses the translations saved in --replay instead of asking Evon (free)")
    parser.add_argument("--replay", type=Path, default=HERE / "sample_translations.json")
    voice_catalogue(parser.parse_args())


if __name__ == "__main__":
    run(main)
```

</details>
