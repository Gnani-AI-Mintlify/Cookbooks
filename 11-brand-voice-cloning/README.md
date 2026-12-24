# Brand voice with voice cloning

> **Reading this in VS Code, Notepad or TextEdit?** You're looking at the raw text, full of symbols like `#`, `**`, `|` and `` ``` ``. In **VS Code**, press **Ctrl + Shift + V** (Mac: **Cmd + Shift + V**) to see the formatted page, with real headings, bold text, tables and clickable links. On GitHub the page is formatted automatically.

Copy one person's voice, with their written and spoken permission, and use it to voice an ad in Hindi, Tamil and Bengali, with a record of every use.

> **Hear the result first:** open [sample.mp3](sample.mp3). It is the four-line Diwali ad this cookbook makes from [campaign.json](campaign.json), in Hindi, Tamil and Bengali, all in the one cloned voice, 54 seconds in all.

| | |
|---|---|
| **Time needed** | About 20 minutes the first time |
| **Cost** | About ₹1.90 for the sample: ₹1.33 for 737 characters in the cloned voice, about ₹0.50 of speech-to-text and under ₹0.11 of AI writing. Making the voice fingerprint may cost extra, as its price isn't published yet. See [Cost](#cost). |
| **Difficulty** | Intermediate. No coding, but you'll fill in a consent record and read a report. |
| **Language of the sample** | The ad is written in Hindi (देवनागरी script) and voiced in Hindi, Tamil and Bengali. See [Which languages does this work with?](#which-languages-does-this-work-with) |
| **What else you need** | Nothing extra for the sample. To clone a **real person's** voice: a quiet room, a microphone and that person's signed consent ([more](#4-only-to-clone-a-real-persons-voice-a-recording-and-consent)). |

## Contents

1. [What this does, in plain words](#what-this-does-in-plain-words)
2. [Which languages does this work with?](#which-languages-does-this-work-with)
3. [What's in this folder](#whats-in-this-folder)
4. [Before you start (one time only)](#before-you-start-one-time-only)
5. [How to copy the commands in this guide](#how-to-copy-the-commands-in-this-guide)
6. [Run it, step by step](#run-it-step-by-step)
7. [Make it your own](#make-it-your-own)
8. [If something goes wrong](#if-something-goes-wrong)
9. [How it works, in one picture](#how-it-works-in-one-picture)
10. [For developers: how the code works](#for-developers-how-the-code-works)
11. [Consent and safety](#consent-and-safety)
12. [Cost](#cost)
13. [Next steps](#next-steps)

## What this does, in plain words

**Voice cloning** means making a computer voice that sounds like one real person, from a short recording of them speaking. Here it's used to give a brand one recognisable voice in every language it advertises in.

Because a voice belongs to a person, this cookbook is built around **consent**: the person's permission. **Nothing is made until the program has checked it.**

**You give it four things:**

| File | What's in it | Example |
|---|---|---|
| **A recording** ([reference.wav](reference.wav)) | 5 to 30 seconds of the person speaking. In it, they read out their consent: which brand may use their voice, in which languages, and until when. | 22.5 seconds of a Hindi consent statement |
| **A consent record** ([consent.json](consent.json)) | The same permission, written down, so the program can check it. | Brand **Annapurna Masale**, languages Hindi, Tamil, Bengali, until **31 March 2027** |
| **The ad script** ([campaign.json](campaign.json)) | Short lines in Hindi, and the list of languages you want. | `दिवाली की रौनक, घर-घर में मिठास।` |
| **Finished translations** ([sample_translations.json](sample_translations.json), optional) | Your own Tamil and Bengali lines, if you already have them. | `தீபாவளி கொண்டாட்டம், வீடுகளில் இனிப்பு.` |

**It uses four of Gnani's services, all with the same key:**

| Service | What it does here |
|---|---|
| **Prisma** (speech-to-text: it turns spoken audio into written text) | Listens to the recording to check the consent statement is really in it, and later listens to every finished clip to check the words came out right. |
| **Voice cloning** | Turns the recording into a voice "fingerprint" (called an **embedding**), then speaks any text in that voice. The fingerprint is made once and saved, so every ad uses exactly the same voice. |
| **Evon** (Gnani's AI writing model) | Adapts the Hindi lines into Tamil and Bengali as natural ad copy. You can skip it if you have your own translations. |
| **Timbre 3's connection** (Gnani's text-to-speech service) | Voice cloning uses the same connection as Timbre 3. |

**You get back, in `out/brand_voice/`:**

| You get | What it is |
|---|---|
| **One audio file per line per language** | Like `ta-IN/offer.wav` (the Tamil offer line). |
| **report.csv** | A table you can open in Excel, with every line, whether it passed, and its scores. |
| **usage_log.jsonl** | A running record of every clip made, reused or refused, and which consent and recording it came from. It only ever grows. When the speaker asks where their voice was used, this is the answer. |

The sample asks for **Marathi too, on purpose.** The consent doesn't cover Marathi, so you'll see the program refuse it.

## Which languages does this work with?

**Why is the ad written in Hindi?** The sample is a Diwali ad for an Indian spice brand, and writers often work in Hindi first. The program then adapts each line into the other languages. The consent statement in [reference.wav](reference.wav) is also in Hindi.

**Why Hindi script and not English letters?** The voice reads exactly what you write. When Hindi is written in Hindi script (देवनागरी), every letter tells the voice exactly how the word should sound. The same words typed in English letters ("Diwali ki raunak") can be read in more than one way. Prisma's words check also compares letters, so a line in English letters would probably be flagged.

**What was tested:** the cloned voice spoke **Hindi, Tamil and Bengali** from the same recording in the live test. There is no `language` setting for the cloned voice: it reads whatever script you give it.

| Language | Code | Status in this cookbook |
|---|---|---|
| **Hindi** | `hi-IN` | **Tested.** The source lines of the sample. |
| **Tamil** | `ta-IN` | **Tested.** Written by Evon or taken from [sample_translations.json](sample_translations.json). |
| **Bengali** | `bn-IN` | **Tested.** Same as Tamil. |
| **Marathi** | `mr-IN` | Asked for in the sample, but **refused on purpose** because the consent doesn't cover it. Not voiced, so not tested. |
| Telugu, Kannada, Malayalam, Gujarati, Punjabi, Indian English | `te-IN`, `kn-IN`, `ml-IN`, `gu-IN`, `pa-IN`, `en-IN` | The program knows their scripts and can check them, but they are **not tested**. Try one short line first. |

**What you can write in the ad lines, and what to expect:**

| What you write in `lines` | Example | Set `source_language` in [campaign.json](campaign.json) to | What to expect |
|---|---|---|---|
| **Hindi, in Hindi script** | `दिवाली की रौनक, घर-घर में मिठास।` | `hi-IN` | **Recommended.** This is what the sample uses and what was tested. |
| **English** | `Diwali lights in every home.` | `en-IN` | **Not tested.** The program accepts it, but listen to a short test first. |
| **Hindi, typed in English letters** ("Hinglish" typing) | `Diwali ki raunak, ghar ghar mein mithaas.` | `hi-IN` | **Not recommended, and not tested.** Words may be read like English, and the words check will probably flag the clip. Retype it in Hindi script (tip below). |
| **Hindi with a few English words** | `दो सौ ग्राम का पैक` | `hi-IN` | Write the English word in Hindi script too (पैक, not "pack") so the whole line is read in one smooth voice. |

> **Tip: typing in Hindi script without a Hindi keyboard.** Use [Google Input Tools](https://www.google.com/inputtools/try/) or the Hindi keyboard built into Windows, Mac or your phone. You type `mithaas` in English letters and it turns into `मिठास` as you go. Paste the result into your file.

**Translations must be in the right script.** Every translated line is checked: each letter must belong to that language's alphabet (Tamil letters for Tamil, and so on). A line with letters from another alphabet is not voiced and is marked `wrong script, needs review`, so you don't pay for it.

## What's in this folder

| File | What it is | Do you need to change it? |
|---|---|---|
| [brand_voice_campaign.py](brand_voice_campaign.py) | **The program itself.** You run this. | No |
| [dry_run.py](dry_run.py) | **The free tester.** Runs the program against a pretend Gnani service, so nothing is charged ([Step 4](#step-4-test-it-for-free)). | No |
| [reference.wav](reference.wav) | **The recording to clone:** 22.5 seconds of a Hindi consent statement. It was made with the Timbre 3 voice Vasudha, so no real person's voice ships with this cookbook. | Only to clone a real voice ([how](#use-your-own-voice-recording)) |
| [consent.json](consent.json) | **The written consent record:** brand, allowed languages, end date, and words that must be heard in the recording. | Only for your own voice ([how](#fill-in-the-consent-record)) |
| [campaign.json](campaign.json) | **The ad:** brand, languages, the brand name's spelling in each language, and four Hindi lines. | Only for your own ad ([how](#write-your-own-ad)) |
| [sample_translations.json](sample_translations.json) | **Tamil and Bengali versions** of the four lines, already checked by a person. Use it to skip Evon. | No |
| [.env.example](.env.example) | **A template for your private API key** and the Evon settings. You copy it to a file called `.env`. | **Yes, once** ([Step 3](#step-3-add-your-api-key)) |
| [requirements.txt](requirements.txt) | The list of Python add-ons this program needs, including `openai`, which is used to talk to Evon. | No |
| [sample.mp3](sample.mp3) | What the finished result sounds like, so you know what to expect. | No |
| `out/` | Appears after your first run. Your clips, report, log, saved voice and translations are in `out/brand_voice/`. | No, but see [Step 7](#step-7-review-and-fix-the-translations) |
| `.venv/` | Appears after [Step 1](#step-1-make-a-private-python-space). Python's private copy of the add-ons. | No |

**Everything you need is in this folder.** You don't need any other folder or download besides Python, the add-ons from [Step 2](#step-2-install-the-add-ons) and your API key.

## Before you start (one time only)

You need three things, plus a fourth only for a real person's voice. If you have already done points 1 to 3 for another cookbook, skip to [How to copy the commands](#how-to-copy-the-commands-in-this-guide).

### 1. Python 3.10 or newer

Python is the language this program is written in.

- **Windows:** download it from [python.org/downloads](https://www.python.org/downloads/). When the installer opens, **tick "Add python.exe to PATH"** at the bottom before you click **Install**.
- **Mac:** download it from [python.org/downloads](https://www.python.org/downloads/) and run the installer.

### 2. A Gnani API key

This is a password that lets the program use Gnani's services and bills your account. Sign up at [app.gnani.ai](https://app.gnani.ai) and copy your key. It starts with `vach_`.

**For this cookbook, your key needs access to four services:** text-to-speech, voice cloning, speech-to-text (Prisma) and Evon. **Check this on your account page.**

### 3. A terminal open in this folder

A **terminal** is a window where you type commands.

- **Windows:** open this folder (`11-brand-voice-cloning`) in File Explorer. Click the address bar at the top, type `powershell` and press **Enter**. A blue or black window opens, already inside this folder.
- **Mac:** in Finder, right-click this folder and choose **Services > New Terminal at Folder**. (If you don't see it, open the **Terminal** app, type `cd ` with a space after it, drag this folder into the window, and press **Enter**.)

**Keep this window open.** Every command in this guide is typed into it.

> **Mac only:** keep this folder somewhere like a `Projects` folder in your home folder, not in Downloads, Desktop or Documents. macOS can block Python from reading files in those three.

### 4. Only to clone a real person's voice: a recording and consent

**You don't need any of this to try the sample.** To clone a real voice later, you need:

| What | Why |
|---|---|
| **A quiet room and a microphone** | The recording is the voice. Background noise ends up in every clip. |
| **The person's signed consent** | Clone only a voice whose owner has agreed in writing. See [Consent and safety](#consent-and-safety). |

See [Use your own voice recording](#use-your-own-voice-recording) for how to make the recording.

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

The file also has lines for Evon (`LLM_BASE_URL`, `LLM_MODEL` and so on). **Leave them as they are:** Evon uses the same Gnani key. To use a different AI service instead, see [Use another AI model instead of Evon](#use-another-ai-model-instead-of-evon).

> **Mac:** files that start with a dot are hidden. Press **Cmd + Shift + .** in Finder to see them.

### Step 4: Test it for free

**Where to type this:** in the same terminal, with `(.venv)` at the start of the line. If you closed it, open a new terminal in this folder ([how](#3-a-terminal-open-in-this-folder)) and run [Step 1b](#step-1-make-a-private-python-space) first.

This runs the whole program against a pretend version of Gnani's services. **Nothing is sent and nothing is charged.** It tells you how many characters a real run would bill. The test uses the ready-made translations (`--translations sample_translations.json`), so it doesn't need Evon. **Always keep that part in a free test:** Evon is not pretended.

**Windows:**

```powershell
python dry_run.py brand_voice_campaign.py --translations sample_translations.json --out out/test_brand_voice
```

**Mac:**

```bash
python3 dry_run.py brand_voice_campaign.py --translations sample_translations.json --out out/test_brand_voice
```

**You should see:**

```text
Consent ANN-2026-014: (dry run: statement check skipped, the fake API returns a fixed transcript) (22.5 s)
  mr-IN blocked: not covered by consent
Brand voice: new embedding [1, 768] saved to brand_voice.json
  hi-IN open      2.6s  voice 1.00  words 0.25  words differ, needs review
           heard: यह ड्राई रन का नमूना ट्रांसक्रिप्ट है।
  ...
  bn-IN tagline   3.4s  voice 1.00  words 0.00  words differ, needs review
           heard: यह ड्राई रन का नमूना ट्रांसक्रिप्ट है।
  mr-IN open     skipped: not covered by consent
  ...
Saved 0 clips, 16 skipped or flagged, log in out\test_brand_voice\usage_log.jsonl
Billable characters: 737. Prisma audio: 59.0 s. Evon tokens: 0
[dry run] 37 request(s), 737 billable characters
```

(On a Mac the path in the `Saved` line uses `/` instead of `\`.)

**Every clip says `words differ, needs review` here, and that's expected.** The pretend service always "hears" the same test sentence, so the words never match. The clips in `out/test_brand_voice` are just beeps. What matters is that it ran to the end, refused Marathi, and counted 737 billable characters.

### Step 5: Run it for real

**Where to type this:** in the same terminal window as Steps 1 to 4. Check the line still starts with `(.venv)`. If you closed the window, open a new terminal in this folder ([how](#3-a-terminal-open-in-this-folder)) and run [Step 1b](#step-1-make-a-private-python-space) first.

**Windows:**

```powershell
python brand_voice_campaign.py
```

**Mac:**

```bash
python3 brand_voice_campaign.py
```

This uses [consent.json](consent.json), [campaign.json](campaign.json) and [reference.wav](reference.wav), asks Evon for the Tamil and Bengali lines, and saves everything in `out/brand_voice`. It takes about a minute. **You should see** something like this (from the real test run):

```text
Consent ANN-2026-014: statement found in reference.wav (22.5 s)
  mr-IN blocked: not covered by consent
Brand voice: new embedding [1, 768] saved to brand_voice.json
  hi-IN open      2.5s  voice 0.87  words 1.00  ok
           heard: दिवाली की रौनक, घर घर में मिठास।
  hi-IN body      5.1s  voice 0.88  words 1.00  ok
  ...
  ta-IN open     skipped: wrong script दव, needs review
  ta-IN body      6.4s  voice 0.89  words 0.97  ok
  ...
  bn-IN open     skipped: wrong script दव, needs review
  ...
  mr-IN open     skipped: not covered by consent
  ...
Saved 10 clips, 6 skipped or flagged, log in out/brand_voice/usage_log.jsonl
Billable characters: 688. Prisma audio: 66.9 s. Evon tokens: 1836
```

**Reading it line by line:**

| Line | What it means |
|---|---|
| **Consent ... statement found** | Prisma heard the consent words in the recording, and the brand and end date match. |
| **mr-IN blocked** | Marathi isn't in the consent, so nothing is made for it. |
| **Brand voice: new embedding** | The voice fingerprint was made and saved. Next time it's reused. |
| **Each clip line** | The language, the line's name, its length, and two scores from 0 to 1. **voice** is how close the clip sounds to the recording (below 0.70 is flagged). **words** is how closely Prisma's transcript matches the text (below 0.80 is flagged). **heard** is what Prisma heard. |
| **wrong script, needs review** | Evon slipped some Hindi letters (here, part of the word Diwali) into the Tamil and Bengali opening lines, even after one retry. The program caught it and didn't voice those lines, so you didn't pay for them. |

Your scores and Evon's wording may differ a little from run to run.

**Don't want to use Evon?** Use the checked translations instead. It voices all 12 lines:

**Windows:**

```powershell
python brand_voice_campaign.py --translations sample_translations.json
```

**Mac:**

```bash
python3 brand_voice_campaign.py --translations sample_translations.json
```

### Step 6: Look at your results

Open the `out` folder inside this folder, then `brand_voice`. You'll find:

| File | What it is | What to do with it |
|---|---|---|
| **hi-IN**, **ta-IN**, **bn-IN** (folders) | The clips for each language, named after the lines: `open.wav`, `body.wav`, `offer.wav`, `tagline.wav`. | Double-click to play. |
| **report.csv** | One row per line per language, with its status, scores, file and text. | Double-click to open in Excel or any spreadsheet. **Anything that isn't `ok` needs a person to look at it.** |
| **usage_log.jsonl** | One line per clip made, reused or refused, with the time, consent ID, and fingerprints of the recording and voice. | Open in any text editor. Keep it. |
| **translations.json** | The Tamil and Bengali lines Evon wrote. | You'll edit this in [Step 7](#step-7-review-and-fix-the-translations). |
| **translation_sources.json** | Which Hindi line each translation was made from, so an old translation is noticed when you change the ad. | Leave it there. |
| **brand_voice.json** | The saved voice fingerprint. | **Treat it like a password** (see [Consent and safety](#consent-and-safety)). |

> If the Hindi, Tamil or Bengali text in `report.csv` looks like strange symbols in Excel, open the file in Notepad or Google Sheets instead. The file itself is fine.

### Step 7: Review and fix the translations

**A native speaker should read every line before it airs.**

**7a. Open the translations Evon wrote** in a text editor:

**Windows:**

```powershell
notepad out\brand_voice\translations.json
```

**Mac:**

```bash
open -e out/brand_voice/translations.json
```

It looks like [sample_translations.json](sample_translations.json): each language, then each line's name and text ([format](#use-your-own-translations)). **Fix the lines that were flagged in `report.csv`, then save and close.**

**7b. Run again with the fixed file** (same terminal, line starts with `(.venv)`):

**Windows:**

```powershell
python brand_voice_campaign.py --translations out\brand_voice\translations.json
```

**Mac:**

```bash
python3 brand_voice_campaign.py --translations out/brand_voice/translations.json
```

**Clips whose text and voice haven't changed are reused, so you only pay for the lines you fixed.**

**7c. If you change a Hindi line later**, run the program again with the same command as before:

- **Translations Evon wrote** are made again from the new line, if you run without `--translations`.
- **Translations you edited, or passed with `--translations`,** are never replaced. The line is marked `source line changed, check the translation, needs review` and is not voiced, so an old offer can't go out by mistake. Correct the translation and run again. If it still fits as it is, run once with `--checked` added.

If you change a Hindi line and its translation together, before running again, your translation is used without a question. Clips of lines you removed from the ad stay in their folders, so **only air clips that `report.csv` lists as `ok`.**

[sample_translations.json](sample_translations.json) is the reviewed version of the live run: the two opening lines were rewritten, and `கரம் மசாலா` (garam masala) replaced Evon's literal `சூடான மசாலா` ("hot masala"). Running with it (the commands under [Step 5](#step-5-run-it-for-real)) gave:

```text
Brand voice: reusing brand_voice.json
  hi-IN open     unchanged, reusing hi-IN/open.wav
  ...
  ta-IN open      2.8s  voice 0.81  words 0.94  ok
           heard: தீபாவளி கொண்டாட்டம், வீடுகளில் இணைப்பு.
  ta-IN body      5.8s  voice 0.91  words 0.95  ok
  ta-IN offer     5.3s  voice 0.87  words 0.99  ok
  ta-IN tagline  unchanged, reusing ta-IN/tagline.wav
  bn-IN open      2.4s  voice 0.83  words 0.88  ok
  ...
Saved 12 clips, 4 skipped or flagged, log in out/brand_voice/usage_log.jsonl
Billable characters: 267. Prisma audio: 38.8 s. Evon tokens: 0
```

Now all 12 Hindi, Tamil and Bengali clips are ready. The 4 still "skipped" are the Marathi lines, which the consent doesn't allow.

## Make it your own

You can change four things: the recording, the consent record, the ad, and the translations. Open the files in any text editor (Notepad, TextEdit, VS Code).

> **Save every file as plain text, UTF-8.** Notepad and VS Code do this by default. **In TextEdit (Mac), first choose Format > Make Plain Text.**
>
> **JSON files are strict.** Keep the quotes around every name and text, the commas between items (but no comma after the last one), and the `{ }` and `[ ]` brackets exactly as in the examples.

### Use your own voice recording

Voice cloning needs **5 to 30 seconds of one person speaking clearly**, with no music or other voices. Have the speaker **read their consent statement as part of the recording**: it gives you a clean sample and a spoken record of the permission in one file. The sample `reference.wav` is 22.5 s and says, in Hindi, that the speaker allows Annapurna Masale to make ads with their voice, only in Hindi, Tamil and Bengali, until 31 March 2027.

| Rule | Why |
|---|---|
| **One person, a quiet room, a steady distance from the microphone, the brand's normal tone** | The recording is the voice. Background music or a second voice ends up in every clip. |
| **15 to 30 seconds, not 5** | The 22.5 s sample gave voice matches of 0.81 to 0.91 in three languages. Under 5 s or over 30 s, the program stops. |
| **Save it as a WAV file (16-bit) in this folder** | Most recording apps can export WAV. An MP3 renamed to `.wav` won't work. |
| **Put its file name in `reference_file`** in [consent.json](consent.json) | That's how the program finds it. |
| **Say the words in `statement_must_include`** | Prisma listens for them and stops if they're missing. |

When you change the recording, the program notices and makes a new voice fingerprint on the next run.

### Fill in the consent record

Open [consent.json](consent.json). These are the fields:

| Field | What it means | Checked by the program? |
|---|---|---|
| `consent_id` | Your own reference number for this consent. It's written on every line of the usage log. | Written to the log |
| `brand` | The brand the person agreed to. **Must match `brand` in [campaign.json](campaign.json) exactly.** | **Yes**, stops if different |
| `speaker`, `recorded_on`, `allowed_use` | For your records. Keep them accurate. | No |
| `reference_file` | The recording's file name, in the same folder as the consent file. | **Yes**, must exist and be 5 to 30 s |
| `allowed_languages` | The languages the person agreed to. Codes look like `hi-IN` (Hindi), `ta-IN` (Tamil), `bn-IN` (Bengali), `mr-IN` (Marathi). | **Yes**, any other language is refused |
| `expires_on` | The last day the consent is valid, written year-month-day (`2027-03-31`). | **Yes**, after that date the program stops |
| `statement_language` | The language the person spoke the consent statement in. | Used by Prisma |
| `statement_must_include` | A few words that must be heard in the recording, usually "permission" and the brand name in that language. | **Yes**, stops if Prisma doesn't hear them |

#### Example: the sample consent record

The left side is exactly what's in [consent.json](consent.json). The right side (after `->`) is an explanation and is **not** part of the file.

```text
{
  "consent_id": "ANN-2026-014",                 -> your reference number
  "brand": "Annapurna Masale",                  -> same as "brand" in campaign.json
  "speaker": "Sample speaker (...)",            -> for your records
  "recorded_on": "2026-11-23",                  -> for your records
  "reference_file": "reference.wav",            -> the recording, in this folder
  "allowed_use": "Radio and digital ads ...",   -> for your records
  "allowed_languages": ["hi-IN", "ta-IN", "bn-IN"],  -> Hindi, Tamil, Bengali only
  "expires_on": "2027-03-31",                   -> refused after 31 March 2027
  "statement_language": "hi-IN",                -> the statement is spoken in Hindi
  "statement_must_include": ["अनुमति", "अन्नपूर्णा"]   -> "permission" and the brand name
}
```

`statement_must_include` catches the wrong file, or a sample cut from somewhere else.

> **About the end date:** the sample says `2027-03-31` because that is the date spoken in [reference.wav](reference.wav). So after 31 March 2027 the sample stops with `Consent ANN-2026-014 expired on 2027-03-31`. That's the consent check working, not a bug. To keep practising with the sample, a developer can set `expires_on` to a later date in their own copy, for testing only. **With a real person's voice, never do this:** get their renewed consent first.

#### A blank template to start from

Copy this into a new file (say `my_consent.json`) and fill in every value:

```json
{
  "consent_id": "YOUR-REF-001",
  "brand": "Your Brand Name",
  "speaker": "Full name of the person",
  "recorded_on": "2026-12-01",
  "reference_file": "my_voice.wav",
  "allowed_use": "What the voice may be used for",
  "allowed_languages": ["hi-IN", "ta-IN"],
  "expires_on": "2027-06-30",
  "statement_language": "hi-IN",
  "statement_must_include": ["अनुमति", "ब्रांड का नाम"]
}
```

**Keep the signed consent form next to this file.**

### Write your own ad

Open [campaign.json](campaign.json). These are the fields:

| Field | What it means | Example |
|---|---|---|
| `campaign` | A short name for this ad. It's written in the usage log. | `diwali-2026` |
| `brand` | **Must match the consent record exactly.** | `Annapurna Masale` |
| `source_language` | The language the lines are written in. | `hi-IN` |
| `languages` | Every language you want clips in, **including the source language**. | `["hi-IN", "ta-IN", "bn-IN"]` |
| `brand_names` | How the brand name must be spelled in each other language. Evon is told to use exactly this. Without it, Evon spelled the brand `আননপূর্ণা` in one Bengali line. | `{"ta-IN": "அன்னபூர்ணா மசாலா"}` |
| `lines` | The ad, one line at a time. `key` is a short name that becomes the file name (`open` becomes `open.wav`). `text` is what's said. | `{"key": "open", "text": "..."}` |

**Rules for the lines:**

- **Write numbers as words.** `दो सौ ग्राम` is read the same way every time, and Prisma's words check can compare it.
- **Use a different `key` for every line**, with letters, numbers or `_` only, no spaces (it becomes a file name).
- **Audio tags** are allowed but untested with the cloned voice (see [Audio tags with a cloned voice](#audio-tags-with-a-cloned-voice)).

#### Example: the sample ad

The left side is exactly what's in [campaign.json](campaign.json) (long lines shortened with `...`). The right side (after `->`) is **not** part of the file.

```text
{
  "campaign": "diwali-2026",                   -> name in the usage log
  "brand": "Annapurna Masale",                 -> same as in consent.json
  "source_language": "hi-IN",                  -> the lines below are Hindi
  "languages": ["hi-IN", "ta-IN", "bn-IN", "mr-IN"],  -> Marathi is refused by the consent
  "brand_names": {"ta-IN": "அன்னபூர்ணா மசாலா", "bn-IN": "অন্নপূর্ণা মশলা"},  -> brand spelling per language
  "lines": [
    {"key": "open", "text": "दिवाली की रौनक, घर-घर में मिठास।"},    -> saved as open.wav
    {"key": "body", "text": "इस त्योहार, हर पकवान में ..."},          -> saved as body.wav
    {"key": "offer", "text": "दो सौ ग्राम के पैक के साथ ..."},        -> numbers written as words
    {"key": "tagline", "text": "अन्नपूर्णा मसाले, हर रसोई की पहचान।"}  -> no comma after the last line
  ]
}
```

#### A blank template to start from

```json
{
  "campaign": "my-campaign-2026",
  "brand": "Your Brand Name",
  "source_language": "hi-IN",
  "languages": ["hi-IN", "ta-IN"],
  "brand_names": {"ta-IN": "Brand name in Tamil script"},
  "lines": [
    {"key": "open", "text": "First line of the ad, in Hindi script."},
    {"key": "offer", "text": "The offer, with numbers written as words."},
    {"key": "tagline", "text": "The closing line."}
  ]
}
```

### Use your own translations

If you already have translations, put them in a file shaped like [sample_translations.json](sample_translations.json). **When you pass `--translations`, Evon isn't used at all.**

| Rule | Example |
|---|---|
| The top level is the **language code** of each other language (not the source language). | `"ta-IN": { ... }` |
| Inside it, one entry per line: the line's **`key`** from campaign.json, then the translated text. | `"open": "தீபாவளி கொண்டாட்டம், வீடுகளில் இனிப்பு."` |
| Use **only that language's script**, and the **same audio tags** as the source line. | Otherwise the line is marked `needs review` and not voiced. |
| A missing line is reported as `skipped: missing translation`. | |

Shortened example (the right side after `->` is **not** part of the file):

```text
{
  "ta-IN": {                                   -> Tamil
    "open": "தீபாவளி கொண்டாட்டம், ...",         -> same key as in campaign.json
    "tagline": "அன்னபூர்ணா மசாலா, ..."
  },
  "bn-IN": {                                   -> Bengali
    "open": "দীপাবলির রোশনাই, ঘরে ঘরে মিষ্টি।",
    "tagline": "অন্নপূর্ণা মশলা, ..."
  }
}
```

### Run your own files

Save your files in this folder (for example `my_consent.json`, `my_campaign.json`, `my_translations.json`, and the recording named in the consent), then run:

**Windows:**

```powershell
python brand_voice_campaign.py --consent my_consent.json --campaign my_campaign.json --out out/my_ad
```

**Mac:**

```bash
python3 brand_voice_campaign.py --consent my_consent.json --campaign my_campaign.json --out out/my_ad
```

This uses Evon for the translations. Add `--translations my_translations.json` to use your own instead. Your clips are saved in `out/my_ad`.

**To test your files for free first**, put `dry_run.py` in front, the same way as in [Step 4](#step-4-test-it-for-free). **Keep `--translations` in the free test**, because Evon is not pretended:

**Windows:**

```powershell
python dry_run.py brand_voice_campaign.py --consent my_consent.json --campaign my_campaign.json --translations my_translations.json --out out/test_my_ad
```

**Mac:**

```bash
python3 dry_run.py brand_voice_campaign.py --consent my_consent.json --campaign my_campaign.json --translations my_translations.json --out out/test_my_ad
```

The free test checks the consent dates, brand, languages, recording length, tags and scripts, but **not** the spoken statement (Prisma is pretended).

**Try one short line first.** Before a full ad in a new language or with a new recording, make a campaign with just one line, run it for real (it costs a few paise), and listen.

### Use another AI model instead of Evon

Evon is reached the same way as OpenAI, so any AI service with an "OpenAI-compatible" connection works too. You don't need to change any code. Change these lines in your `.env` file:

| Line in `.env` | What to put |
|---|---|
| `LLM_BASE_URL` | The provider's OpenAI-compatible address (table below) |
| `LLM_MODEL` | A model name that provider offers, for example `gpt-4o-mini` |
| `LLM_API_KEY` | Your key for that provider |
| `LLM_REASONING_EFFORT` | Leave it empty (`LLM_REASONING_EFFORT=`) if the model rejects this setting |

| Provider | `LLM_BASE_URL` | Notes |
|---|---|---|
| Gnani Evon (default) | `https://api.vachana.ai/v1` | Uses your `GNANI_API_KEY`. Leave `LLM_API_KEY` empty. |
| OpenAI | `https://api.openai.com/v1` | Leave `LLM_REASONING_EFFORT` empty for models like `gpt-4o-mini` |
| Google Gemini | `https://generativelanguage.googleapis.com/v1beta/openai/` | Gemini's OpenAI-compatible address |
| Ollama (runs on your own computer) | `http://localhost:11434/v1` | No key needed. Download the model first, for example `ollama pull llama3.1` |

- **Your Gnani key only goes to Gnani.** If `LLM_BASE_URL` isn't a Gnani address and `LLM_API_KEY` is empty, the program stops and asks for `LLM_API_KEY`.
- **The prompt was tuned on Evon,** including for Tamil and Bengali. Check the first results from another model carefully. Other models have **not been tested** with this cookbook.

### Audio tags with a cloned voice

You can put audio tags in angle brackets in the lines, like `<pauses>`, and the program still checks every tag against the list of 13 below. **But in a test, the voice cloning model (`vachana-vc-v1`) didn't read `<excited>` or `<pauses>` aloud, and `<pauses>` added about 0.5 s. Other tags haven't been tested with the cloned voice yet,** so listen before relying on them.

**Only these 13 tags are accepted:**

| Kind | Tags |
|---|---|
| Laughter | `<giggle>` `<laugh>` |
| Breath | `<sigh>` `<exhales>` `<sniffles>` `<yawns>` `<coughs>` `<clears throat>` |
| Voice | `<whispers>` `<shouting>` `<excited>` |
| Pace | `<slow>` |
| Silence | `<pauses>` |

If you make a typo like `<wisper>`, the program stops and tells you **before anything is charged**. Tags count as billable characters, angle brackets included. Translated lines must keep the **same tags in the same order** as the source line.

### Voice match scores

Short lines score a little lower on the voice match (2 to 3 s clips scored 0.81 to 0.87, longer ones up to 0.91). Keep the 0.70 threshold, or raise it once you've seen your own voice's scores.

## If something goes wrong

The program checks the consent, recording and lines before it sends anything, so most mistakes cost nothing. Find the message you see:

| You see | What it means | How to fix it |
|---|---|---|
| `running scripts is disabled on this system` (Windows) | Windows blocks the activate command by default. | Run `Set-ExecutionPolicy -Scope Process Bypass`, answer `Y`, then run `.venv\Scripts\activate` again. This only affects the window you have open. |
| `python is not recognized` or the Microsoft Store opens (Windows) | Python isn't installed, or "Add python.exe to PATH" wasn't ticked. | Run the Python installer again, choose **Modify**, and tick **Add Python to environment variables**. Then close and reopen the terminal. |
| `command not found: python` (Mac) | A Mac calls it `python3`. | Use the **Mac** boxes in this guide, which all say `python3`. |
| `No module named 'dotenv'`, `No module named 'requests'` or `No module named 'openai'` | The add-ons aren't installed, or `(.venv)` isn't active. | Run [Step 1b](#step-1-make-a-private-python-space), then [Step 2](#step-2-install-the-add-ons) again. |
| `Error: Set GNANI_API_KEY in your environment or in a .env file.` | The program can't find your key. | Check there is a file named exactly `.env` (not `.env.txt`) in this folder, with your key in it. See [Step 3](#step-3-add-your-api-key). |
| `Error: GNANI_API_KEY should start with vach_...` | The key was pasted with extra characters. | Open `.env` and make sure the line is `GNANI_API_KEY=vach_...` with no quotes or spaces. |
| `Error: Consent ANN-2026-014 is for Annapurna Masale, not ...` | The brand in [campaign.json](campaign.json) doesn't match the consent. | Use the exact same brand name in both files, or use the right consent record. |
| `Error: Consent ANN-2026-014 expired on 2027-03-31. Renew it before rendering.` | Today is after the consent's end date. The sample stops with this message after 31 March 2027: that's the consent check working. | Get the person's renewed consent, then update `expires_on`. Don't just change the date. To keep practising with the sample, see the note under [Fill in the consent record](#fill-in-the-consent-record). |
| `Error: Invalid isoformat string: ...` | `expires_on` isn't written as year-month-day. | Write it like `2027-03-31`, with the quotes. |
| `Error: File not found: ...` | A file name in the command or in `reference_file` is wrong, or the file isn't in this folder. | Check the spelling, including `.json` or `.wav` at the end. |
| `Error: The reference recording is 3.2 s. Voice cloning needs 5 to 30 s of clean speech.` | The recording is too short or too long. | Record again, aiming for 15 to 30 seconds. |
| `Error: The reference recording does not contain the consent statement (missing [...]). Prisma heard: ...` | Prisma didn't hear the required words in the recording. | Check it's the right recording, that the speaker said those words clearly, and that `statement_must_include` and `statement_language` are right. |
| `Error: could not read a WAV file (file does not start with RIFF id). Use a 16-bit PCM .wav file.` | The recording isn't a real WAV file, for example an MP3 renamed to `.wav`. | Export it again as a 16-bit WAV. |
| `Expecting ',' delimiter` or `Expecting property name enclosed in double quotes` | A JSON file has a missing comma or quote, or an extra comma after the last item. | Compare your file with the examples in [Make it your own](#make-it-your-own). The message says the line and column. |
| `Error: Set LLM_BASE_URL, LLM_MODEL in your .env file, or pass --translations to reuse saved translations.` | The Evon lines are missing from `.env`. | Copy them back from [.env.example](.env.example), or run with `--translations sample_translations.json`. |
| `Error: Set LLM_API_KEY in your .env file to your key for ...` | `LLM_BASE_URL` points at another AI provider. Your Gnani key is only sent to Gnani. | Add that provider's key as `LLM_API_KEY`, or put `LLM_BASE_URL` back to `https://api.vachana.ai/v1`. |
| `Error: Voice Clone Embeddings returned 403: ...` (or `Prisma` or `Voice Cloned TTS`) | Gnani refused the request. Often your key doesn't have access to that service. | Check on [app.gnani.ai](https://app.gnani.ai) that your key has voice cloning and speech-to-text. A `401` means the key is wrong. |
| `Timbre API returned 401` or `403` | The key is wrong or has expired. | Copy a fresh key from [app.gnani.ai](https://app.gnani.ai). |
| `Error: Unknown audio tag(s) ['wisper']` | A tag in a line is misspelled or not supported. | Use one of the [13 tags](#audio-tags-with-a-cloned-voice). |
| `Error: Missing field 'brand' in an input file.` | A field is missing from [consent.json](consent.json) or [campaign.json](campaign.json). | Add the field named in the message. Compare with the examples in [Make it your own](#make-it-your-own). |
| `skipped: wrong script ..., needs review` | The translation has letters from another language's alphabet. | Fix the line in `translations.json` ([Step 7](#step-7-review-and-fix-the-translations)). |
| `skipped: tags changed in translation, needs review` | Evon dropped or changed an audio tag. | Fix the line in `translations.json` so it has the same tags as the Hindi. |
| `skipped: source line changed, check the translation, needs review` | You changed the Hindi line, but not its translation. | Correct the translation, or add `--checked` once if it still fits ([Step 7c](#step-7-review-and-fix-the-translations)). |
| `skipped: missing translation` | Your translations file has no text for that line. | Add it, using the line's `key` ([format](#use-your-own-translations)). |
| `voice drifted, needs review` | The clip sounds less like the recording than it should (voice score under 0.70). | Listen to it. Run again to make a fresh clip, or use a longer, cleaner recording. |
| `words differ, needs review` | Prisma heard different words (words score under 0.80). | Listen to it. If it's wrong, simplify the line or write numbers as words. In the free test, this is expected on every line. |
| `Retrying (1 of 3): Prisma returned 429. Sending the same request again in 4s.` | Gnani asked the program to slow down. | Nothing. The program waits and tries again by itself. |
| `.env.txt` instead of `.env` (Windows) | Notepad added `.txt` when saving. | Run `ren .env.txt .env` in the terminal. |

## How it works, in one picture

```mermaid
flowchart LR
  A[consent.json] --> B{brand, expiry,<br/>languages ok?}
  R[reference.wav<br/>spoken consent] --> P[Prisma: statement<br/>in the recording?]
  B --> P
  P --> E[Voice Clone Embeddings<br/>once, cached]
  C[campaign.json<br/>Hindi copy] --> V[Evon adapts to<br/>Tamil, Bengali]
  V --> S{right script?}
  E --> T[Voice Cloned TTS]
  S -- yes --> T
  S -- no --> N[needs review]
  T --> Q[Prisma words check<br/>+ voice match]
  Q --> O[lang/key.wav<br/>report.csv<br/>usage_log.jsonl]
```

Reading it left to right:

1. **consent.json** is the written permission.
2. **Brand, expiry, languages OK?** Before anything is sent, the program checks the consent is for this brand and hasn't expired. It stops if not, and quietly drops any language the consent doesn't cover.
3. **reference.wav** is the recording, with the spoken consent in it.
4. **Prisma: statement in the recording?** Prisma writes down what the recording says. If the required words aren't there, the program stops.
5. **Voice Clone Embeddings, once, cached.** The recording becomes a voice fingerprint, saved in `brand_voice.json`. It's reused on every later run until the recording changes, so every campaign uses the exact same voice.
6. **campaign.json** is the ad, in Hindi.
7. **Evon adapts to Tamil, Bengali.** Evon rewrites each line as natural ad copy in each language, with the approved brand spelling. Its answers are saved in `translations.json`, and made again when the Hindi line changes. (Skipped when you pass `--translations`.)
8. **Right script?** Each translated line is checked: every letter must belong to that language's alphabet, and the tags must match.
9. **Needs review.** Lines that fail are not voiced. They're marked in the report for a person to fix.
10. **Voice Cloned TTS.** Lines that pass are spoken in the cloned voice.
11. **Prisma words check + voice match.** Each clip is checked twice: Prisma listens to it and compares the words, and the clip's own fingerprint is compared with the brand voice.
12. **The finished files**: a clip per line per language, `report.csv`, and a new line in `usage_log.jsonl` for every clip, reuse and refusal.

## For developers: how the code works

Everything is in one file, [brand_voice_campaign.py](brand_voice_campaign.py). The main pieces:

| Part of the file | What it does |
|---|---|
| `timbre-client` block (top) | A small client for the Timbre 3 REST API, shared by every cookbook. Here it's used to check the key, and its `fix_wav_header()` cleans every clip. The same block is used in the other Timbre cookbooks, so if you change it, change it there too. |
| [dry_run.py](dry_run.py) (separate file) | Swaps `requests.post` for a fake Voice Cloned TTS (a beep as long as the line), a fake Prisma (a fixed transcript) and a fake Voice Clone Embeddings (a fixed vector), runs `brand_voice_campaign.py` unchanged, logs every request to `out/dry_run_requests.json` and prints the billable character count. Evon is not faked, so use `--translations`. |
| `AUDIO`, `CLONE_MODEL`, `EMBED_URL`, `STT_URL`, `STT_MODEL` | Output format (44.1 kHz WAV) and the model and endpoint names. |
| `VOICE_MATCH_MIN`, `WORDS_MATCH_MIN` | The 0.70 and 0.80 thresholds for flagging a clip. |
| `ALLOWED_TAGS`, `check_tags()` | The 13 supported tags, and a check that fails before any paid request. |
| `SCRIPTS`, `wrong_script()` | Which Unicode script each language uses, and a check for letters from another script. |
| `post()` | Sends a request and retries 429 and 5xx answers with growing waits. |
| `check_consent()` | Brand, expiry and language checks. |
| `transcribe()`, `verify_statement()` | Prisma speech-to-text, and the spoken-consent check. |
| `embed()`, `vector()`, `cosine()` | Voice Clone Embeddings, decoding the embedding, and the voice match score. |
| `words_match()` | Compares the text with what Prisma heard, ignoring tags and punctuation. |
| `synthesize_cloned()` | Voice Cloned TTS with a `speaker_embedding`. |
| `thinking_off()`, `llm_api_key()`, `translate()` | The Evon call: no reasoning by default, the right key for the endpoint, and the adaptation prompt. |
| `translation_state()` | Whether a saved translation still belongs to the source line, needs Evon again, or needs a person. |
| `main()` | Runs the whole pipeline, reuses unchanged clips, writes the clips, `report.csv`, `usage_log.jsonl` and the caches. |

### Step 1: Record the voice and write down the consent

Voice cloning needs 5 to 30 seconds of one person speaking clearly, with no music or other voices. Have the speaker read their consent statement as part of the recording: it gives you a clean sample and a spoken record of the permission in one file. The sample `reference.wav` is 22.5 s and says, in Hindi, that the speaker allows Annapurna Masale to make ads with their voice, only in Hindi, Tamil and Bengali, until 31 March 2027.

The same permission goes into `consent.json`, which the script reads before it sends anything:

```json consent.json
{
  "consent_id": "ANN-2026-014",
  "brand": "Annapurna Masale",
  "reference_file": "reference.wav",
  "allowed_languages": ["hi-IN", "ta-IN", "bn-IN"],
  "expires_on": "2027-03-31",
  "statement_language": "hi-IN",
  "statement_must_include": ["अनुमति", "अन्नपूर्णा"]
}
```

### Step 2: Check the consent before anything is rendered

The script refuses to run if the brand doesn't match or the consent has expired, and it skips any language the consent doesn't cover. The sample campaign asks for Marathi on purpose, so you can see a refusal: `mr-IN` is logged as `not covered by consent` and nothing is sent for it.

Then Prisma transcribes the reference recording and looks for the phrases in `statement_must_include`. If the recording doesn't contain the consent statement, the script stops. This catches the wrong file, or a sample cut from somewhere else.

```python
transcript = transcribe(key, reference, consent["statement_language"], f"Consent to use a voice for {consent['brand']} ads")
missing = [p for p in consent["statement_must_include"] if p not in transcript]
```

### Step 3: Clone the voice once

The Voice Clone Embeddings endpoint takes the recording and returns a `speaker_embedding` (a `[1, 768]` vector). Making it took about 1 second. The script saves it in `brand_voice.json` with the SHA-256 of the recording, and reuses it on every later run until the recording changes. Every campaign then uses the exact same voice.

```python
embedding = embed(key, reference)
voice_path.write_text(json.dumps({"consent_id": consent["consent_id"], "reference_sha256": ref_sha,
                                  "speaker_embedding": embedding}, indent=2), encoding="utf-8")
```

The embedding is biometric data. Store it like a key: not in git, not in logs, and delete it when the consent ends.

### Step 4: Adapt the copy with Evon

Writers work in Hindi. Evon adapts each line into the other languages as warm ad copy, with numbers as words and the brand name spelled exactly as the brand team set it in `campaign.json`:

```json campaign.json
"brand_names": {"ta-IN": "அன்னபூர்ணா மசாலா", "bn-IN": "অন্নপূর্ণা মশলা"}
```

Without that list, Evon spelled the brand `আননপূর্ণা` in one Bengali line. The script also checks that every letter is in the target language's script. In the live run, Evon kept writing Diwali as `दिवा…` (Devanagari) inside both the Tamil and the Bengali opening line, even after one retry, so the script marked both lines `wrong script, needs review` and didn't voice them. Translations are cached in `translations.json`, and you can skip Evon with `--translations`.

### Step 5: Voice each line and check it

Voice cloning uses the same endpoint as Timbre 3. You send a `speaker_embedding` and the model `vachana-vc-v1` instead of a voice name, and there's no `language` field: the cloned voice spoke Hindi, Tamil and Bengali from the same embedding. Output is 44.1 kHz WAV, the highest rate voice cloning accepts.

```python
body = {"text": text, "model": CLONE_MODEL, "speaker_embedding": embedding, "audio_config": AUDIO}
```

Each clip is then checked twice:

- **Words:** Prisma transcribes the clip (`verbatim`, so `दो सौ` stays words) and the script compares it with the text. Below 0.80 the clip is flagged. In a first test, this caught a Bengali line that came back as different words.
- **Voice:** the clip goes back through Voice Clone Embeddings, and the script measures cosine similarity to the brand voice. Live clips scored 0.81 to 0.91. A clip in a different Timbre voice scored 0.17. Below 0.70 the clip is flagged as `voice drifted`.

### Step 6: Keep the usage log

Every render, reuse and refusal adds one line to `usage_log.jsonl`. The file is only ever appended to, so it builds up into a full history:

```json
{"time": "2026-11-23T13:11:52+05:30", "campaign": "diwali-2026", "consent_id": "ANN-2026-014",
 "reference_sha256": "e9c574a8…", "embedding_sha256": "cc7552bc…", "model": "vachana-vc-v1",
 "language": "hi-IN", "key": "open", "text": "दिवाली की रौनक, घर-घर में मिठास।", "file": "hi-IN/open.wav",
 "file_sha256": "5b1d0e7a…", "voice_match": 0.87, "words_match": 1.0, "status": "ok"}
```

When the speaker asks where their voice was used, or the consent ends, filter this file by `consent_id`.

### Command-line options

| Option | Default | Meaning |
|---|---|---|
| `--consent` | `consent.json` | The consent record. The recording named in it is looked for in the same folder. |
| `--campaign` | `campaign.json` | The ad script and languages |
| `--translations` | none | A file of finished translations. When given, Evon is not used. |
| `--checked` | off | Say that a person has checked that every translation still fits the source lines you changed |
| `--out` | `out/brand_voice` | The folder for clips, `report.csv`, `usage_log.jsonl`, `brand_voice.json`, `translations.json` and `translation_sources.json` |

Defaults are found next to the script, so it runs from any folder.

## Consent and safety

- Clone only a voice whose owner has agreed in writing, for named uses, languages and a set period. Keep the signed form next to `consent.json`.
- The checks here record consent. They can't prove it: a person could still read a statement under pressure, so keep the human process too.
- Delete `brand_voice.json` and stop rendering when the consent expires or is withdrawn. The script refuses expired consent, and the log shows every file you may need to take down.
- Ads need the usual review for your market: claims, offers and a native-speaker read of every language.

## Cost

You pay once per clip made, not per play. Reused clips cost nothing.

- **Voice cloning** is billed by characters, like Timbre 3. The sample is 737 characters for 12 clips (688 on the first Evon run, which voiced 10). At ₹18 per 10,000 characters, the same as Timbre 3, the 737 characters cost about ₹1.33.
- **Prisma** is billed by length of audio: the 22.5 s recording on every run, plus each new clip (66.9 s on the first run). That first run was 89.4 s, about ₹0.50 at ₹20 per hour.
- **Evon** used 1,836 tokens to adapt 8 lines (10 calls, with the two retries). Saved translations make re-runs free. That is under ₹0.11. (A token is roughly a short word or part of a word.)
- **Voice Clone Embeddings** runs once for the brand voice and once per clip for the voice check. Its price isn't published yet, so ask Gnani before a big campaign.

A 30-second spot in 10 languages is about 4,000 characters, or about ₹7.20 in the cloned voice. [Step 4](#step-4-test-it-for-free) tells you the exact character count for your own ad before you spend anything.

The rates used above:

| Service | What it does | Price |
|---|---|---|
| Voice cloning (`vachana-vc-v1`) | Speaking in the cloned voice | ₹18 per 10,000 characters (₹1.80 per 1,000) |
| Voice Clone Embeddings | Making the voice fingerprint | Not published yet. Ask Gnani. |
| Prisma REST (`prisma-v3.0`) | Speech to text from a file | ₹20 per hour of audio (about ₹0.33 a minute) |
| Evon (`evon-v3.5`) | AI writing | Per 1 million tokens: ₹14 input, ₹55 output, ₹4 cached input |
| Timbre 3 (`timbre-v3.0`), for comparison | Text to speech with the stock voices | ₹18 per 10,000 characters (₹1.80 per 1,000) |

Rates are from [app.gnani.ai](https://app.gnani.ai) as of 25 Nov 2026, and the voice cloning rate is from Gnani's [voice cloning limits](https://docs.gnani.ai/api/VC/limits) page as of 22 Dec 2026 (without GST). Rates can change, so check there before you plan a budget.

> **Last tested:** 23 Nov 2026 with `vachana-vc-v1` (voice cloning), `timbre-v3.0`, `prisma-v3.0` and `evon-v3.5`, Python 3.14.

## Next steps

Other Timbre cookbooks that build on this one:

- **Radio and audio ad variant generator**, to render each language in several deliveries and fit a 15 or 30 second slot
- **Game localisation pipeline**, for the same Evon translate-and-check pattern with a cast of stock voices

<details>
<summary><strong>Full script</strong> (the whole of brand_voice_campaign.py, for reading on the web)</summary>

```python brand_voice_campaign.py
"""Clone a consented brand voice once and voice a campaign in that voice across Indian languages, with a usage log.

Usage:
    python3 brand_voice_campaign.py --consent consent.json --campaign campaign.json --out out/brand_voice

Add --translations translations.json to reuse saved translations and skip the LLM.
"""

from __future__ import annotations

import argparse
import base64
import csv
import datetime as dt
import difflib
import hashlib
import io
import json
import math
import os
import re
import struct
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

AUDIO = AudioConfig(sample_rate=44100)  # 44.1 kHz WAV, the highest rate voice cloning accepts
CLONE_MODEL = "vachana-vc-v1"  # the voice cloning model; it takes a speaker_embedding instead of a voice name
EMBED_URL = "https://api.vachana.ai/api/v1/tts/voice-clone/embeddings"
STT_URL = "https://api.vachana.ai/stt/v3"
STT_MODEL = "prisma-v3.0"
VOICE_MATCH_MIN = 0.70  # cosine similarity to the reference; clones scored 0.84 to 0.87, another voice 0.17
WORDS_MATCH_MIN = 0.80  # how closely Prisma's transcript of a clip matches the text it was given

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


SCRIPTS = {"hi-IN": "DEVANAGARI", "mr-IN": "DEVANAGARI", "bn-IN": "BENGALI", "ta-IN": "TAMIL", "te-IN": "TELUGU",
           "kn-IN": "KANNADA", "ml-IN": "MALAYALAM", "gu-IN": "GUJARATI", "pa-IN": "GURMUKHI", "en-IN": "LATIN"}

LANGUAGE_NAMES = {
    "hi-IN": "Hindi", "en-IN": "Indian English", "ta-IN": "Tamil", "te-IN": "Telugu",
    "kn-IN": "Kannada", "ml-IN": "Malayalam", "mr-IN": "Marathi", "bn-IN": "Bengali",
    "gu-IN": "Gujarati", "pa-IN": "Punjabi",
}

PROMPT = (
    "You adapt radio ad copy for an Indian spice brand called {brand}. Rewrite the line in {language} "
    "as a native speaker would say it in a warm, friendly ad. Keep the meaning, the offer and every number. "
    "Write numbers as words. Use only {language} script: no Hindi words in Devanagari, no English letters. "
    "Copy any audio tag such as <pauses> exactly as written, in English. "
    "Reply with the line only."
)


def post(send, what: str):
    """Send a request, retrying 429 and 5xx answers like the Timbre client does."""
    import sys

    import requests

    for attempt in range(1, TRIES + 1):
        try:
            response = send()
        except requests.RequestException as err:
            raise TimbreError(f"Could not reach the API for {what}: {err}") from None
        if response.status_code == 200:
            return response
        if response.status_code != 429 and response.status_code < 500:
            raise TimbreError(f"{what} returned {response.status_code}: {response.text[:200].strip()}")
        if attempt == TRIES:
            raise TimbreError(f"{what} returned {response.status_code} on all {TRIES} tries. Try again in a minute.")
        wait = 2 ** (attempt + 1)  # 4, 8, 16 s: some accounts allow one active request at a time
        print(f"  Retrying ({attempt} of {TRIES - 1}): {what} returned {response.status_code}. "
              f"Sending the same request again in {wait}s.", file=sys.stderr)
        time.sleep(wait)


def seconds(path: Path) -> float:
    with wave.open(io.BytesIO(fix_wav_header(path.read_bytes()))) as w:  # some recorders leave a wrong length in the header
        return w.getnframes() / w.getframerate()


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def check_consent(consent: dict, campaign: dict, today: dt.date) -> dict[str, str]:
    """Return {language: reason} for every campaign language the consent does not cover."""
    if consent["brand"] != campaign["brand"]:
        raise ValueError(f"Consent {consent['consent_id']} is for {consent['brand']}, not {campaign['brand']}.")
    if today > dt.date.fromisoformat(consent["expires_on"]):
        raise ValueError(f"Consent {consent['consent_id']} expired on {consent['expires_on']}. Renew it before rendering.")
    return {lang: "not covered by consent" for lang in campaign["languages"]
            if lang not in consent["allowed_languages"]}


def transcribe(key: str, path: Path, language: str, topic: str) -> str:
    """Prisma speech-to-text, verbatim, so numbers stay as spoken words."""
    def send():
        import requests

        with open(path, "rb") as f:
            return requests.post(STT_URL, headers={"X-API-Key-ID": key}, files={"audio_file": (path.name, f)},
                                 data={"model": STT_MODEL, "language_code": language, "format": "verbatim",
                                       "topic": topic}, timeout=60)
    return post(send, "Prisma").json().get("transcript", "")


def verify_statement(key: str, reference: Path, consent: dict) -> str:
    """The reference recording must contain the spoken consent statement."""
    if os.getenv("TIMBRE_DRY_RUN"):
        return "(dry run: statement check skipped, the fake API returns a fixed transcript)"
    transcript = transcribe(key, reference, consent["statement_language"], f"Consent to use a voice for {consent['brand']} ads")
    missing = [p for p in consent["statement_must_include"] if p not in transcript]
    if missing:
        raise ValueError(f"The reference recording does not contain the consent statement (missing {missing}). "
                         f"Prisma heard: {transcript[:120]!r}")
    return transcript


def embed(key: str, path: Path) -> dict:
    """Voice Clone Embeddings: audio in, a speaker_embedding out."""
    def send():
        import requests

        with open(path, "rb") as f:
            return requests.post(EMBED_URL, headers={"X-API-Key-ID": key}, files={"audio_file": (path.name, f)}, timeout=60)
    return post(send, "Voice Clone Embeddings").json()["data"]["voice_clone_embedding"]


def vector(embedding: dict) -> list[float]:
    """Decode an embedding to floats. The bytes are float32 (bfloat16 precision) or raw bfloat16."""
    raw = base64.b64decode(embedding["embedding"])
    size = math.prod(embedding["shape"])
    if len(raw) == size * 4:
        return list(struct.unpack(f"<{size}f", raw))
    return [struct.unpack("<f", b"\x00\x00" + raw[i:i + 2])[0] for i in range(0, len(raw), 2)]


def cosine(a: list[float], b: list[float]) -> float:
    dot = sum(x * y for x, y in zip(a, b))
    return dot / (math.sqrt(sum(x * x for x in a) * sum(y * y for y in b)) or 1.0)


def words_match(text: str, heard: str) -> float:
    """0 to 1: how much of the line Prisma heard, ignoring tags, punctuation and spacing."""
    def norm(s: str) -> str:
        s = TAG_RE.sub("", unicodedata.normalize("NFC", s))
        return "".join(ch for ch in s if unicodedata.category(ch)[0] in "LM")
    return difflib.SequenceMatcher(None, norm(text), norm(heard)).ratio()


def synthesize_cloned(key: str, text: str, embedding: dict, path: Path) -> None:
    """Voice Cloned TTS: same endpoint as Timbre 3, with a speaker_embedding instead of a voice."""
    import requests

    body = {"text": text, "model": CLONE_MODEL, "speaker_embedding": embedding, "audio_config": AUDIO}
    for attempt in range(1, TRIES + 1):
        response = post(lambda: requests.post(API_URL, headers={"X-API-Key-ID": key, "Content-Type": "application/json"},
                                              json=body, timeout=60), "Voice Cloned TTS")
        if len(response.content) > 44:
            break
        if attempt == TRIES:
            raise TimbreError(f"The API sent back empty audio on all {TRIES} tries for: {text[:40]!r}.")
        time.sleep(2 * attempt)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(fix_wav_header(response.content))


def wrong_script(text: str, language: str) -> list[str]:
    """Letters that are not in the language's script, e.g. Devanagari left inside a Tamil line."""
    script = SCRIPTS.get(language)
    text = TAG_RE.sub("", text)
    return sorted({ch for ch in text if unicodedata.category(ch)[0] == "L"
                   and script and not unicodedata.name(ch, "").startswith(script)})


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


def translate(llm, text: str, language: str, brand: str, brand_name: str | None) -> tuple[str, int]:
    system = PROMPT.format(language=LANGUAGE_NAMES[language], brand=brand)
    if brand_name:  # the brand team's approved spelling, so the name never drifts between lines
        system += f" Write the brand name exactly as: {brand_name}."
    tags = [f"<{tag}>" for tag in TAG_RE.findall(text)]
    if tags:  # naming the line's tags stops the model dropping or translating one
        system += f" This line has these tags, in this order: {', '.join(tags)}. Every one must appear in your reply."
    response = llm.chat.completions.create(
        model=os.environ["LLM_MODEL"],
        temperature=0.2,
        **thinking_off(),  # Evon thinks by default; a one-line adaptation does not need it
        messages=[{"role": "system", "content": system}, {"role": "user", "content": text}],
    )
    tokens = response.usage.total_tokens if response.usage else 0
    return response.choices[0].message.content.strip(), tokens


def translation_state(text: str | None, record: dict | None, source: str, brand_name: str | None, checked: bool) -> str:
    """Does a saved translation still belong to the source line? "ok", "translate" (Evon can redo it) or "check" (a person must)."""
    if text is None:
        return "translate"
    by_evon = bool(record) and text == record.get("evon")
    if not record or checked:
        return "ok"
    if record["source"] == source:
        return "translate" if by_evon and record.get("brand_name") != brand_name else "ok"
    if text != record["used"]:
        return "ok"  # you changed the translation too
    return "translate" if by_evon else "check"


def first_sources(rows: list[dict], source_language: str) -> dict[tuple[str, str], dict]:
    """For a folder made before translation_sources.json existed: the last translation of each line in the usage log,
    and the source line it was first voiced with."""
    runs, found = [{}], {}
    for row in rows:
        if (row["language"], row["key"]) in runs[-1]:  # the log starts this line again, so this is the next run
            runs.append({})
        runs[-1][row["language"], row["key"]] = row["text"]
    for run in runs:
        for (lang, key), text in run.items():
            source = run.get((source_language, key))
            if text and source and lang != source_language and found.get((lang, key), {}).get("used") != text:
                found[lang, key] = {"source": source, "used": text}
    return found


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--consent", type=Path, default=HERE / "consent.json")
    parser.add_argument("--campaign", type=Path, default=HERE / "campaign.json")
    parser.add_argument("--translations", type=Path, help="reuse saved translations, skip the LLM")
    parser.add_argument("--checked", action="store_true",
                        help="you have checked that the translations still fit the source lines you changed")
    parser.add_argument("--out", type=Path, default=HERE / "out/brand_voice")
    args = parser.parse_args()

    consent = json.loads(args.consent.read_text(encoding="utf-8"))
    campaign = json.loads(args.campaign.read_text(encoding="utf-8"))
    reference = args.consent.parent / consent["reference_file"]
    for line in campaign["lines"]:
        check_tags(line["text"])

    # 1. Consent first: brand, expiry and languages, before anything is sent.
    blocked = check_consent(consent, campaign, dt.date.today())
    languages = [lang for lang in campaign["languages"] if lang not in blocked]
    length = seconds(reference)
    if not 5 <= length <= 30:
        raise ValueError(f"The reference recording is {length:.1f} s. Voice cloning needs 5 to 30 s of clean speech.")

    tts = TimbreClient()  # checks GNANI_API_KEY
    key = tts.api_key
    statement = verify_statement(key, reference, consent)
    found = statement if statement.startswith("(dry run") else f"statement found in {reference.name}"
    print(f"Consent {consent['consent_id']}: {found} ({length:.1f} s)")
    for lang, reason in blocked.items():
        print(f"  {lang} blocked: {reason}")

    # 2. Clone once. The embedding is cached and reused while the reference file is unchanged.
    args.out.mkdir(parents=True, exist_ok=True)
    ref_sha = sha256(reference.read_bytes())
    voice_path = args.out / "brand_voice.json"
    saved = json.loads(voice_path.read_text(encoding="utf-8")) if voice_path.exists() else {}
    if saved.get("reference_sha256") == ref_sha:
        embedding = saved["speaker_embedding"]
        print(f"Brand voice: reusing {voice_path.name}")
    else:
        embedding = embed(key, reference)
        voice_path.write_text(json.dumps({"consent_id": consent["consent_id"], "reference_sha256": ref_sha,
                                          "speaker_embedding": embedding}, indent=2), encoding="utf-8")
        print(f"Brand voice: new embedding {embedding['shape']} saved to {voice_path.name}")
    ref_vector = vector(embedding)
    embedding_sha = sha256(embedding["embedding"].encode())

    # Clips already rendered and passed with this exact text and voice: not paid for twice.
    log_path = args.out / "usage_log.jsonl"
    done, logged = {}, []
    if log_path.exists():
        logged = [json.loads(line) for line in log_path.read_text(encoding="utf-8").splitlines()]
        for row in logged:
            if row["status"] in ("ok", "ok, reused"):
                done[(row["language"], row["key"])] = row
            elif row["file"]:  # a later clip was made and rejected, and it replaced the good one
                done.pop((row["language"], row["key"]), None)

    # 3. Adapt the copy into each language with Evon (cached), or load saved translations.
    # translation_sources.json remembers which source line each translation belongs to, so an old offer can't stay live.
    cache_path, sources_path = args.out / "translations.json", args.out / "translation_sources.json"
    records = json.loads(sources_path.read_text(encoding="utf-8")) if sources_path.exists() else {}
    brand_names = campaign.get("brand_names", {})
    tokens, llm = 0, None
    if args.translations:
        translations = json.loads(args.translations.read_text(encoding="utf-8"))
    else:
        translations = json.loads(cache_path.read_text(encoding="utf-8")) if cache_path.exists() else {}
    states, old_sources = {}, first_sources(logged, campaign["source_language"])
    for lang in languages:
        for line in campaign["lines"]:
            text, record = translations.get(lang, {}).get(line["key"]), records.get(lang, {}).get(line["key"])
            if text is not None and not record and (lang, line["key"]) in old_sources:
                record = records.setdefault(lang, {})[line["key"]] = old_sources[lang, line["key"]]
            state = translation_state(text, record, line["text"], brand_names.get(lang), args.checked)
            states[lang, line["key"]] = "check" if args.translations and state == "translate" and text is not None else state
    sources_path.write_text(json.dumps(records, ensure_ascii=False, indent=2), encoding="utf-8")
    if not args.translations:
        todo = [lang for lang in languages if lang != campaign["source_language"]
                and any(states[lang, line["key"]] == "translate" for line in campaign["lines"])]
        if todo:
            llm_key = llm_api_key()
            missing = [k for k in ("LLM_BASE_URL", "LLM_MODEL") if not os.getenv(k, "").strip()]
            if missing:
                raise ValueError(f"Set {', '.join(missing)} in your .env file, or pass --translations to reuse saved translations.")
            import logging

            from openai import OpenAI

            logging.getLogger("httpx").setLevel(logging.WARNING)  # keep request URLs out of the output
            llm = OpenAI(base_url=os.environ["LLM_BASE_URL"], api_key=llm_key)

    # 4. Render every line in the cloned voice, then check it: words with Prisma, voice with a fresh embedding.
    report, billable = [], 0
    prisma_seconds = 0.0 if os.getenv("TIMBRE_DRY_RUN") else length  # the statement check sent the reference
    topic = f"{campaign['brand']} radio ad"
    with open(log_path, "a", encoding="utf-8") as log:
        for lang in campaign["languages"]:
            for line in campaign["lines"]:
                source, status, text, file = line["text"], "ok", "", ""
                voice_score = words_score = None
                if lang in blocked:
                    status = blocked[lang]
                elif lang == campaign["source_language"]:
                    text = source
                else:
                    text, state = translations.get(lang, {}).get(line["key"]), states[lang, line["key"]]
                    record = records.setdefault(lang, {}).setdefault(line["key"], {})
                    if state == "translate" and llm is not None:
                        brand_name = brand_names.get(lang)
                        for _ in range(2):  # one retry if the reply mixes scripts or loses a tag
                            text, used = translate(llm, source, lang, campaign["brand"], brand_name)
                            tokens += used
                            if not wrong_script(text, lang) and TAG_RE.findall(text) == TAG_RE.findall(source):
                                break
                        translations.setdefault(lang, {})[line["key"]] = text
                        cache_path.write_text(json.dumps(translations, ensure_ascii=False, indent=2), encoding="utf-8")
                        record.update(evon=text, brand_name=brand_name)
                    if text is not None and state != "check":
                        record.update(source=source, used=text)
                        sources_path.write_text(json.dumps(records, ensure_ascii=False, indent=2), encoding="utf-8")
                    if text is None:
                        status, text = "missing translation", ""
                    elif state == "check":
                        status = "source line changed, check the translation, needs review"
                    elif wrong_script(text, lang):
                        status = f"wrong script {''.join(wrong_script(text, lang))}, needs review"
                    elif TAG_RE.findall(text) != TAG_RE.findall(source):
                        status = "tags changed in translation, needs review"
                    else:
                        check_tags(text)
                path = args.out / lang / f"{line['key']}.wav"
                old = done.get((lang, line["key"]))
                if status == "ok" and old and old["text"] == text and old["embedding_sha256"] == embedding_sha \
                        and path.exists() and old.get("file_sha256", "") in ("", sha256(path.read_bytes())):
                    status, file = "ok, reused", old["file"]
                    voice_score, words_score = old["voice_match"], old["words_match"]
                    print(f"  {lang} {line['key']:<8} unchanged, reusing {file}")
                elif status == "ok":
                    synthesize_cloned(key, text, embedding, path)
                    billable += len(text)
                    clip = seconds(path)
                    heard = transcribe(key, path, lang, topic)
                    prisma_seconds += clip
                    words_score = round(words_match(text, heard), 2)
                    voice_score = round(cosine(ref_vector, vector(embed(key, path))), 2)
                    if clip < 0.3:
                        status = "no audio"
                    elif voice_score < VOICE_MATCH_MIN:
                        status = "voice drifted, needs review"
                    elif words_score < WORDS_MATCH_MIN:
                        status = "words differ, needs review"
                    file = str(path.relative_to(args.out))
                    print(f"  {lang} {line['key']:<8} {clip:4.1f}s  voice {voice_score:.2f}  words {words_score:.2f}  {status}")
                    print(f"           heard: {heard}")
                else:
                    print(f"  {lang} {line['key']:<8} skipped: {status}")
                row = {"time": dt.datetime.now().astimezone().isoformat(timespec="seconds"),
                       "campaign": campaign["campaign"], "consent_id": consent["consent_id"],
                       "reference_sha256": ref_sha, "embedding_sha256": embedding_sha, "model": CLONE_MODEL,
                       "language": lang, "key": line["key"], "text": text, "file": file,
                       "file_sha256": sha256(path.read_bytes()) if file else "",
                       "voice_match": voice_score, "words_match": words_score, "status": status}
                log.write(json.dumps(row, ensure_ascii=False) + "\n")  # append-only: one line per render or refusal
                report.append(row)

    with open(args.out / "report.csv", "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=["language", "key", "status", "voice_match", "words_match", "file", "text"],
                                extrasaction="ignore")
        writer.writeheader()
        writer.writerows(report)
    ready = sum(r["status"].startswith("ok") for r in report)
    print(f"Saved {ready} clips, {len(report) - ready} skipped or flagged, log in {log_path}")
    print(f"Billable characters: {billable}. Prisma audio: {prisma_seconds:.1f} s. Evon tokens: {tokens}")


if __name__ == "__main__":
    run(main)
```

</details>
