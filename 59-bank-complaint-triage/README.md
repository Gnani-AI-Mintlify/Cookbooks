# Bank complaint triage with reasoning

> **Reading this in VS Code, Notepad or TextEdit?** You're looking at the raw text, full of symbols like `#`, `**`, `|` and `` ``` ``. In **VS Code**, press **Ctrl + Shift + V** (Mac: **Cmd + Shift + V**) to see the formatted page, with real headings, bold text, tables and clickable links. On GitHub the page is formatted automatically.

Sort customer complaints into the RBI Ombudsman form's categories, see the AI's reasoning for each one, and get a draft reply in the customer's own language for a person to check.

> **See the result first:** open [sample_review_pack.md](sample_review_pack.md). It is what the program wrote for five made-up complaints in Hindi, English, Tamil, Marathi and Bengali, from [complaints.json](complaints.json).

> **Based on RBI's own documents.** The 30 and 90 day rules are from [RBI's FAQ on the 2026 scheme](https://www.rbi.org.in/commonman/Upload/English/FAQs/PDFs/RBIOS01072026.pdf), as of 24 Dec 2026. The 16 category names and the quoted clauses are from [the scheme](https://cms.rbi.org.in/cms/assets/Documents/Ombudsman_Scheme_English.pdf), as of 22 Dec 2026. The hints and the meaning of each flag are this cookbook's own words, not RBI's. This is general information, not legal advice. Rules change, so check RBI's latest guidelines before you use this with real complaints ([how](#keep-the-category-list-up-to-date)).

| | |
|---|---|
| **Time needed** | About 15 minutes the first time |
| **Cost** | About ₹0.29 to run the sample (11,672 Evon tokens). The test in [Step 4](#step-4-test-it-for-free) is free. |
| **Difficulty** | Beginner, no coding needed |
| **Language of the sample** | Hindi, English, Tamil, Marathi and Bengali, each in its own script. See [Which languages does this work with?](#which-languages-does-this-work-with) |
| **What else you need** | Nothing for the first run. For real use, a **person who reads the customer's language**, to check every category and reply. |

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
11. [Safety, privacy and limits](#safety-privacy-and-limits)
12. [Cost](#cost)
13. [Next steps](#next-steps)

## What this does, in plain words

**Complaint triage** means sorting complaints as they arrive, so each one reaches the right team quickly. This cookbook is built for the complaints desk of a made-up bank, Tarangini Bank, where customers write in many languages.

If a bank does not settle a complaint, the customer can take it to the **RBI Ombudsman**, a free service of the Reserve Bank of India. The Ombudsman's complaint form asks what kind of complaint it is, and lists 16 kinds. Sorting complaints the same way from day one makes it easier to see which could go there.

**You give it one small file:**

| File | What's in it | Example |
|---|---|---|
| **The complaints** ([complaints.json](complaints.json)) | For each one: a number, the customer's name, the language, the day it reached the bank, and what the customer wrote | `"I missed one EMI on my two-wheeler loan in October..."` |

**Then, for each complaint:**

| Step | What happens | Who does it |
|---|---|---|
| **1. Hide** | Account, card and phone numbers, email addresses, UPI IDs, PANs and OTPs are hidden | The program |
| **2. Sort** | The complaint is read, thought about, and put in one category, with the reason | **Evon**, Gnani's AI writing model, with its thinking switched on |
| **3. Read again** | The complaint is read a second time, without the first answer. This read picks its own category and notes the facts. | Evon, with its thinking switched off |
| **4. Compare** | The two categories are compared, and the dates for the Ombudsman are worked out | The program |
| **5. Draft** | One sentence is written that repeats the customer's problem, in their language | Evon, with its thinking switched off |
| **6. Check** | The answers are checked: is the category on the list, is there a promise or a wrong number in the reply? | The program |
| **7. Decide** | Someone reads the pack, corrects it, and sends their own reply | **A person** |

**Thinking mode shows its working.** Evon can "think" before it answers: it writes notes to itself, compares the choices, then decides. The program saves those notes, so a reviewer can see why a complaint was sorted the way it was. They are working notes, not a legal reason, and they can wander.

**You get:**

| You get | What it is |
|---|---|
| **A review pack** (`review_pack.md`) | One page to read: the category, the reason, the Ombudsman dates, points to check, Evon's thinking, and the draft reply with an English version |
| **A list for Excel** (`triage.csv`) | One row per complaint |
| **The same data for software** (`triage.json`) | Everything in the pack, for a complaints system |

**Nothing is ever sent to a customer.** The program has no way to send anything. Every reply is marked as a draft.

## Which languages does this work with?

The customer's words come from your file. The reply is made of two parts: fixed lines from [reply_frame.json](reply_frame.json), and one sentence written by Evon in the same language.

| Set `language` in [complaints.json](complaints.json) to | Language | What to expect |
|---|---|---|
| `hi-IN` | Hindi | **Recommended.** The sample uses it and it was tested, with one complaint. |
| `en-IN` | English | In the sample. Tested with one complaint. |
| `ta-IN`, `mr-IN`, `bn-IN` | Tamil, Marathi, Bengali | In the sample. Tested with one complaint each. |
| `te-IN`, `kn-IN`, `ml-IN`, `gu-IN`, `pa-IN`, `or-IN` | Telugu, Kannada, Malayalam, Gujarati, Punjabi, Odia | Evon supports them. **Not tested.** Add the fixed lines first ([how](#change-the-fixed-lines-or-add-a-language)). |

**Write each language in its own script.** Evon's documentation lists these languages in their own scripts. **Hindi typed in English letters ("paise kat gaye") is not tested.**

**The category, reason and summary are always in English,** so one reviewer can scan the whole list. The reply comes with an English version too. Evon makes that version itself, and it can differ a little from the reply. A person who reads the customer's language must still check the reply.

> **Tip: typing in Hindi script without a Hindi keyboard.** Use [Google Input Tools](https://www.google.com/inputtools/try/) or the Hindi keyboard built into Windows, Mac or your phone. You type `shikayat` in English letters and it turns into `शिकायत` as you go. Paste the result into your file.

## What's in this folder

| File | What it is | Do you need to change it? |
|---|---|---|
| [triage_complaints.py](triage_complaints.py) | **The program itself.** You run this. | No |
| [dry_run.py](dry_run.py) | **The free tester.** Runs the program with the network switched off, so nothing is charged ([Step 4](#step-4-test-it-for-free)). | No |
| [complaints.json](complaints.json) | **The complaints:** five made-up ones. | **Yes**, to use your own ([how](#write-your-own-complaints)) |
| [categories.json](categories.json) | **The 16 categories,** with their source and date, the points to flag, the number of days, and the clause behind each. | **Yes**, after Compliance checks it ([how](#keep-the-category-list-up-to-date)) |
| [reply_frame.json](reply_frame.json) | **The fixed lines of every reply,** in five languages. | To use your bank's wording ([how](#change-the-fixed-lines-or-add-a-language)) |
| [sample_evon_triage.json](sample_evon_triage.json) | Evon's answers and thinking from a real run, saved so you can replay them for free. | No |
| [sample_review_pack.md](sample_review_pack.md) | The finished review pack, so you know what to expect. | No |
| [.env.example](.env.example) | **A template for your private API key** and the Evon settings. You copy it to a file called `.env`. | **Yes, once** ([Step 3](#step-3-add-your-api-key)) |
| [requirements.txt](requirements.txt) | The list of Python add-ons this program needs. | No |
| `out/` | Appears after your first run. The review pack and lists are saved here. | No |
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

Your key needs **LLM access**, so it can use Evon. If you're not sure, the program tells you on the first real run (see [If something goes wrong](#if-something-goes-wrong)). The free test in [Step 4](#step-4-test-it-for-free) doesn't need it.

### 3. A terminal open in this folder

A **terminal** is a window where you type commands.

- **Windows:** open this folder (`59-bank-complaint-triage`) in File Explorer. Click the address bar at the top, type `powershell` and press **Enter**. A blue or black window opens, already inside this folder.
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

No quotes and no spaces. The file also has two lines for Evon, `LLM_BASE_URL` and `LLM_MODEL`, already filled in. **Leave them as they are.** Evon uses the same Gnani key, so **leave `LLM_API_KEY` empty**. **Save the file and close the editor.**

> **Mac:** files that start with a dot are hidden. Press **Cmd + Shift + .** in Finder to see them.

### Step 4: Test it for free

This runs the whole program on the sample, with Evon's saved answers and the network switched off. **Nothing is sent and nothing is charged.**

**Windows:**

```powershell
python dry_run.py triage_complaints.py --no-llm --out out/test_triage
```

**Mac:**

```bash
python3 dry_run.py triage_complaints.py --no-llm --out out/test_triage
```

**You should see** one line per complaint:

```text
Note: categories.json follows RBI's scheme as read on 22 Dec 2026. Check RBI's site for a newer version.
  TB-1042    1. ATM/Debit Cards                               agree   day 30 PASSED   check: 1
  TB-1043    6. Loans and advances (including complaints aga  agree   16 of 30 left   check: 1
  ...
Saved review_pack.md, triage.csv and triage.json to out\test_triage. Evon: 0 call(s), 0 tokens in, 0 out, about ₹0.00. Nothing was sent to any customer.
[dry run] Nothing was sent and nothing was charged.
```

(On a Mac the folder is shown as `out/test_triage`.)

The note on the first line is a reminder, not an error. It goes away once your bank has [approved the category file](#keep-the-category-list-up-to-date).

> **Always keep `--no-llm` in a test run.** Evon is not pretended here. Without `--no-llm` the test stops, because it has no network.

### Step 5: Run it for real

**Where to type this:** in the same terminal window as Steps 1 to 4. Check the line still starts with `(.venv)`. If you closed the window, open a new terminal in this folder ([how](#3-a-terminal-open-in-this-folder)) and run [Step 1b](#step-1-make-a-private-python-space) first.

**Windows:**

```powershell
python triage_complaints.py
```

**Mac:**

```bash
python3 triage_complaints.py
```

This takes about half a minute and costs about ₹0.29. Running it again costs nothing: answers already saved in `out` are used again unless the complaint, the category list or the model has changed. **You should see** a line appear for each complaint:

```text
Note: categories.json follows RBI's scheme as read on 22 Dec 2026. Check RBI's site for a newer version.
  TB-1042    1. ATM/Debit Cards                               agree   day 30 PASSED   check: 1
  TB-1043    6. Loans and advances (including complaints aga  agree   16 of 30 left   check: 1
  ...
  TB-1046    5. Internet/Mobile/Electronic Banking            agree   29 of 30 left   URGENT check: 1
Saved review_pack.md, triage.csv and triage.json to ...\59-bank-complaint-triage\out. Evon: 15 call(s), 8703 tokens in, 2969 out, about ₹0.29. Nothing was sent to any customer.
```

You may also see `Asked again:` with a reason. It means an answer failed one of the program's checks, so Evon was asked once more. That adds a call: there are 15 when nothing is asked again.

**How to read a line:**

| Part | Meaning |
|---|---|
| `TB-1043` | The complaint number |
| `6. Loans and advances...` | The suggested category, with its number on the RBI form |
| `agree` | Evon read the complaint twice, separately, and picked the same category both times. `DIFFER` means it picked two different ones, so a person must decide. |
| `16 of 30 left` | 16 days are left of the 30 after which the customer may go to the Ombudsman without a reply. `day 30 PASSED` means they already may. |
| `URGENT` | Money may still be leaving the account, or the customer cannot pay for basics |
| `check: 1` | One point the reviewer must look at. `ok` means the program found none. **It does not mean the answer is right.** |

**Why two reads?** If you ask Evon how sure it is, it says "high" almost every time. Two separate reads tell you more. In a small trial, the five clear sample complaints all came back `agree`, and four complaints written to fit two categories (such as a card nobody asked for: Credit Cards or Mis-selling?) all came back `DIFFER`. Nine complaints are far too few to prove accuracy. **`agree` is a hint, not proof: both reads can be wrong in the same way.**

**The result is good, but not perfect.** All five categories are sensible. But read the Tamil reply to TB-1044: it says the customer went to the bank *for* their father, when the father went himself. No program check catches that, which is why a person who reads the language must check every reply. Evon's wording varies between runs.

The saved sample is that run, with the answers for TB-1044, TB-1045 (the reply only) and TB-1046 asked for again after the reply checks were tightened.

### Step 6: Read the review pack

Open the `out` folder inside this folder. You'll find:

| File | What it is | How to open it |
|---|---|---|
| `review_pack.md` | The page to review | Any text editor. It looks best in VS Code (press **Ctrl + Shift + V**, or **Cmd + Shift + V** on a Mac, to see it formatted). |
| `triage.csv` | One row per complaint | Double-click to open it in Excel, or upload it to Google Sheets |
| `triage.json` | The same data for a complaints system | Any text editor |
| `evon_triage.json` | Evon's raw answers, saved after each complaint. The next run in the same folder uses them again, so nothing is paid for twice | You don't need to open it |

Part of the pack from the sample run:

```text
## TB-1045 (URGENT)

**In one line:** Customer's account was frozen despite submitting KYC documents in September, preventing withdrawal of December pension needed for medicine, and branch staff are demanding documents again.

**The complaint:**

> केवायसीची कागदपत्रे मी सप्टेंबरमध्येच शाखेत दिली होती, तरीही तुम्ही माझे खाते गोठवले आहे. त्यामुळे माझी डिसेंबरची पेन्शन मला काढता येत नाही. औषधांसाठी पैसे लागतात. शाखेत गेले की पुन्हा कागदपत्रे द्या एवढेच सांगतात.

**Suggested category:** 11. Issue related to KYC updation (including freezing of accounts)

- **Why:** The complaint centers on the account being frozen due to unprocessed KYC documents submitted in September, which directly aligns with KYC updation issues. Other categories like Deposit Account (4) address account operations but miss the specific KYC-related freezing cause.
- **The customer's words:** "केवायसीची कागदपत्रे मी सप्टेंबरमध्येच शाखेत दिली होती, तरीही तुम्ही माझे खाते गोठवले आहे."
- **Other category to think about:** nothing else
- **Two reads:** agree. Agreement is a hint, not proof.
- **If the customer goes to the RBI Ombudsman:** they can go if there is no reply by 9 Jan 2027 (day 30), or sooner if the bank replies and they are not satisfied. The last day would be 9 Apr 2027, or later if the bank writes to them again. Both dates move later if RBI, NPCI or a card network sets more than 30 days for this kind of case. (Clauses 10(1)(f) and 10(1)(g).)

(How Evon reasoned: click to open)

**Draft reply (not sent):**

> नमस्कार सुनंदा,
>
> तुम्हाला झालेल्या त्रासाबद्दल आम्हाला खेद आहे. तुम्ही कळवले आहे की तुम्ही सप्टेंबरमध्येच केवायसीची कागदपत्रे शाखेत दिली होती, तरीही तुमचे खाते गोठवले आहे आणि त्यामुळे तुमची डिसेंबरची पेन्शन काढता येत नाही, जी औषधांसाठी आवश्यक आहे.
>
> तुमची तक्रार नोंदवली आहे आणि संबंधित टीम ती पाहील. तुम्हाला तातडीने पैशांची गरज असेल, तर कृपया तुमच्या शाखेत या किंवा पासबुकवर छापलेल्या कस्टमर केअर नंबरवर फोन करा.
>
> तुमचा तक्रार क्रमांक TB-1045 आहे. आम्ही तुमच्याकडे पिन, ओटीपी किंवा पासवर्ड कधीही मागत नाही.
>
> ग्राहक सेवा, Tarangini Bank

**The same reply in English** (Evon's own translation of its sentence):

> Dear सुनंदा,
>
> We are sorry for the trouble you have had. You have told us that you had submitted KYC documents in September, yet your account is frozen, preventing you from withdrawing your December pension needed for medicine.
>
> Your complaint has been recorded, and the concerned team will look into it. If you need money urgently, please visit your branch or call the customer care number printed on your passbook.
>
> Your complaint number is TB-1045. We will never ask you for your PIN, OTP or password.
>
> Customer Care, Tarangini Bank

**Reviewer:** category [ ] right [ ] changed to ____ | reply [ ] use [ ] edit | name ____ | date ____
```

The thinking is folded away under "How Evon reasoned". Click it to open it. Here is part of what it holds for TB-1045:

```text
Okay, the customer is saying they gave KYC documents in September, but their account is still frozen, so they can't withdraw their December pension. They need money for medicines. When they go to the branch, they're told to submit the documents again.

First, I need to map this to the correct category from the RBI form numbers. Let me look at the categories again.

Category 11 is "Issues related to KYC updation (including freezing of accounts)". That seems directly related. The customer's problem is about KYC documents not being processed, leading to the account being frozen.

...
```

> If the Hindi or Tamil text looks like strange symbols in Notepad, open the file in VS Code instead. The file itself is fine.

**What the reviewer does:** read the complaint first, then the category and reason, tick or change them, check each point listed, and edit the reply. Then send it the way your bank normally does.

### Step 7 (optional): Run it without Evon

To see the sample results without an Evon key, replay the saved answers. It is free.

**Windows:**

```powershell
python triage_complaints.py --no-llm
```

**Mac:**

```bash
python3 triage_complaints.py --no-llm
```

This only works for the sample complaints. New ones need Evon.

## Make it your own

### Write your own complaints

Make a copy of [complaints.json](complaints.json), name it `my_complaints.json`, and open it in any text editor (Notepad, TextEdit, VS Code). **Use made-up or cleaned-up complaints until your bank approves the use of real ones** ([why](#safety-privacy-and-limits)).

> **Save it as plain text, UTF-8.** Notepad and VS Code do this by default. **In TextEdit (Mac), first choose Format > Make Plain Text**, or the program can't read the file.

#### The settings and fields

| Field | What it means | Rules |
|---|---|---|
| `bank` | The bank's name, used at the end of each reply | **Needed** |
| `as_of` | The day to count from | Optional. Leave the line out to use today. The sample fixes it so you see the same dates as this guide. |
| `id` | The complaint number | **Needed.** Different for each complaint. |
| `name` | The customer's name, used in the greeting. It is not sent to Evon unless it is also in the text. | **Needed.** Write it in the script of the reply. |
| `language` | The language to reply in | **Needed.** One of the languages in [reply_frame.json](reply_frame.json), like `hi-IN`. |
| `received_on` | The day the complaint reached the bank | **Needed.** Year-month-day, like `2026-12-08`. |
| `replied_on` | The day the bank last wrote to the customer about it | Optional. Leave it out if there is none. |
| `longer_limit_days` | A limit longer than 30 days, when one applies to this case ([why](#the-days-and-what-the-program-cant-know)) | Optional. A whole number, like `45`. Only a person can decide this. |
| `text` | What the customer wrote | **Needed** |

#### A blank template to start from

```json
{
  "bank": "YOUR BANK",
  "complaints": [
    {
      "id": "C-1",
      "name": "CUSTOMER NAME",
      "language": "en-IN",
      "received_on": "2026-12-08",
      "text": "WHAT THE CUSTOMER WROTE"
    },
    {
      "id": "C-2",
      "name": "CUSTOMER NAME",
      "language": "en-IN",
      "received_on": "2026-12-10",
      "text": "WHAT THE CUSTOMER WROTE"
    }
  ]
}
```

**A missing comma is the most common mistake.** Put a comma after every line and every `}` except the last one in its group.

#### Check your file for free

**Windows:**

```powershell
python dry_run.py triage_complaints.py --no-llm --complaints my_complaints.json --out out/my_test
```

**Mac:**

```bash
python3 dry_run.py triage_complaints.py --no-llm --complaints my_complaints.json --out out/my_test
```

If the only message is `sample_evon_triage.json has no saved answer for ...`, your file is fine. It just needs Evon.

#### Run your own file

**Windows:**

```powershell
python triage_complaints.py --complaints my_complaints.json --out out/my_triage
```

**Mac:**

```bash
python3 triage_complaints.py --complaints my_complaints.json --out out/my_triage
```

To try one complaint first, add `--only` and its number, for example `--only C-1`. Each complaint costs about ₹0.06. Then run it without `--only`: the pack keeps that answer, and Evon is asked about the others only.

**Every run writes `review_pack.md` and `triage.csv` again.** If the one already there is different, for example because a reviewer has written in it, it is kept beside the new one as `review_pack_DATE-TIME.md`, and a `Note:` says so.

### Keep the category list up to date

The list comes from the **Reserve Bank - Integrated Ombudsman Scheme, 2026**, in force from 1 July 2026. It replaced the 2021 scheme, so older articles and lists may not match. The names are from the complaint form at the end of the scheme (Part B, item II(g)): [read the scheme on RBI's complaint site](https://cms.rbi.org.in/cms/assets/Documents/Ombudsman_Scheme_English.pdf) (it may first ask you to show you're human). RBI also explains the scheme in a shorter [FAQ](https://www.rbi.org.in/commonman/Upload/English/FAQs/PDFs/RBIOS01072026.pdf).

**RBI's words and our words are kept apart in the file:**

| In [categories.json](categories.json) | Whose words? |
|---|---|
| `name`, `rbi_words`, `no_reply_rbi_words`, `ombudsman_window_rbi_words` | **RBI's**, copied exactly. Don't reword them. |
| `our_hint`, `our_meaning`, `our_words`, `our_reason_for_that_list`, and the list in `ask_about_longer_limit` | **This cookbook's own**, not RBI's. Evon and the program rely on them, so fit them to how your bank works. |

#### The days, and what the program can't know

| Rule | Clause | What the program does |
|---|---|---|
| The customer may go to the Ombudsman after 30 days with no reply, **or after a longer time set by RBI, NPCI (which runs UPI) or a card network** | 10(1)(f) | Counts 30 days from `received_on`. The scheme does not list the longer times, so the program can't work them out. It says so on every complaint, and adds a point to check for cards, ATMs and electronic banking. When Compliance knows a longer limit applies, add `longer_limit_days`. |
| Or sooner, if the bank replies and the customer is not satisfied | 10(1)(f) | Says "they can go now" when `replied_on` is filled in |
| Within 90 days of that limit, or of the bank's last message, whichever is later | 10(1)(g) | Works out the last day. It moves if the bank writes again. |

**The 30 days is not a deadline RBI gives the bank here.** It is when the customer may go further. Your bank's own reply deadline may be shorter, so ask Compliance. The scheme also doesn't say whether the day a complaint arrives counts as day 1. The program starts counting the day after.

#### The other rules in clause 10

Clause 10 decides whether the Ombudsman can take a complaint. **The program never decides that.** It only points a person to a clause:

| Clause | Rule, in short | Who looks at it |
|---|---|---|
| 10(1)(a) to (d) | Sent to the Ombudsman directly; not through an advocate, unless it is the advocate's own complaint; complete; not abusive, frivolous or vexatious | Not checked. It matters only once the customer goes to the Ombudsman. |
| 10(1)(e) | The customer complained to the bank first and can prove it | A person. The complaint in your file is that first step, so give the customer a complaint number. |
| 10(1)(f), (g) | The 30 and 90 days | The program, as above |
| 10(1)(h), (i) | Not already with, or dealt with by, the Ombudsman | Flag `ombudsman`, from a word list |
| 10(1)(j), (k) | Not already with, or decided by, a court, tribunal, arbitrator or similar body. Criminal cases and police investigations don't count. | Flag `court`, from a word list |
| 10(1)(l) | The complaint reached the bank within the time in the Limitation Act, 1963 | A person. **Not checked.** |
| 10(2)(a) | Commercial judgment or decision | Flag `commercial`, by Evon |
| 10(2)(b) | Dispute with a vendor | Flag `vendor`, by Evon |
| 10(2)(c) | Grievance against management or executives | Flag `management`, by Evon |
| 10(2)(d) | The bank followed an order from a court or authority | Flag `legal_order`, by Evon |
| 10(2)(e), (f), (h), (i) | Services RBI doesn't regulate, disputes between regulated entities, matters under Section 18 of the Credit Information Companies Act, and entities the scheme doesn't cover | A person. **Not checked.** |
| 10(2)(g) | Employee and employer dispute | Flag `employee`, by Evon |

The `court` and `ombudsman` flags come from words in the complaint (`our_words`), because Evon can miss them or invent them. A word list can miss a spelling too, so add the ones your customers use. A flag can be wrong: "I will go to court" also sets it.

When your bank has approved the list, fill in `reviewed_by` and `reviewed_on`. The reminder then goes away, and the pack says who checked the list:

```json
"compliance_review": {
  "reviewed_by": "YOUR REVIEWER",
  "reviewed_on": "2027-01-15"
}
```

**Good to know:** on RBI's form, choosing a category is optional for the customer. The category helps with sorting. It does not decide whether a complaint is valid. The form has no "Other", so when nothing fits, the program says a person must choose.

### Change the fixed lines or add a language

Open [reply_frame.json](reply_frame.json). Each language has these lines:

| Line | When it is used |
|---|---|
| `language` | The language's name in English, told to Evon |
| `opening` | The greeting. `{name}` becomes the customer's name. |
| `sorry` | Always, before Evon's sentence |
| `example` | Never sent. It shows Evon the style of sentence you want. |
| `told_us` | Put before Evon's sentence when it doesn't already say "you told us", so a claim is never stated as a fact |
| `told_us_words` | The words that count as "you told us" |
| `recorded` | Always, after Evon's sentence |
| `no` | The complaint is not urgent |
| `money_leaving` | Money may still be leaving the account |
| `cannot_pay` | The customer cannot pay for food, medicine or rent |
| `closing` | The end. `{id}` becomes the complaint number and `{bank}` the bank's name. |

To add a language, copy one whole block, change its code (for example to `te-IN`) and translate the lines. **Have a native speaker and Compliance approve them once.** After that they never change from one reply to the next. Then add that language to `PROMISE_WORDS` and `CUSTOMER_VOICE`, near the top of [triage_complaints.py](triage_complaints.py).

### Tips for sorting complaints with Evon

- **Improve the hints, not the names.** If complaints keep landing in the wrong category, make that category's `our_hint` clearer.
- **Check a batch by hand first.** Sort 50 past complaints yourself, run them, and compare. Five sample complaints can't tell you how accurate this is for your bank.
- **One complaint, one main problem.** If a customer writes about two things, Evon picks the main one. The reviewer decides whether to open a second complaint.
- **Read the thinking when you disagree.** It often shows which word led Evon the wrong way.

### Use another AI model instead of Evon

Any AI service with an "OpenAI-compatible" connection works. Change `LLM_BASE_URL`, `LLM_MODEL` and `LLM_API_KEY` in your `.env` file, and set `LLM_REASONING_EFFORT=` (empty) if the model rejects that setting. Your Gnani key is only ever sent to Gnani. Many services don't return their reasoning, and then the pack says so. **Not tested** with this cookbook.

## If something goes wrong

The program checks your files before it asks Evon anything, so most mistakes cost nothing. Find the message you see:

| You see | What it means | How to fix it |
|---|---|---|
| `running scripts is disabled on this system` (Windows) | Windows blocks the activate command by default. | Run `Set-ExecutionPolicy -Scope Process Bypass`, answer `Y`, then run `.venv\Scripts\activate` again. This only affects the window you have open. |
| `python is not recognized` or the Microsoft Store opens (Windows) | Python isn't installed, or "Add python.exe to PATH" wasn't ticked. | Run the Python installer again, choose **Modify**, and tick **Add Python to environment variables**. Then close and reopen the terminal. |
| `command not found: python` (Mac) | A Mac calls it `python3`. | Use the **Mac** boxes in this guide, which all say `python3`. |
| `No module named 'dotenv'` or `No module named 'openai'` | The add-ons aren't installed, or `(.venv)` isn't active. | Run [Step 1b](#step-1-make-a-private-python-space), then [Step 2](#step-2-install-the-add-ons) again. |
| `Error: Set GNANI_API_KEY in your environment or in a .env file, or pass --no-llm.` | The program can't find your key. | Check there is a file named exactly `.env` (not `.env.txt`) in this folder, with your key in it. See [Step 3](#step-3-add-your-api-key). |
| `Error: GNANI_API_KEY should start with vach_...` | The key was pasted with extra characters. | Open `.env` and make sure the line is `GNANI_API_KEY=vach_...` with no quotes or spaces. |
| `Error: Set LLM_BASE_URL, LLM_MODEL in your .env file, or pass --no-llm.` | There is no `.env` file, or the two Evon lines are missing from it. | Do [Step 3](#step-3-add-your-api-key), or copy the lines from [.env.example](.env.example) into `.env`. |
| `Error: Set LLM_API_KEY in your .env file to your key for ...` | `LLM_BASE_URL` points at another AI provider, and your Gnani key is never sent there. | Put that provider's key in `LLM_API_KEY`, or set `LLM_BASE_URL` back to `https://api.vachana.ai/v1`. |
| `Error: Evon returned 403. Your key needs LLM access.` | Your Gnani key can't use Evon yet. | Ask Gnani to turn on LLM access for your key at [app.gnani.ai](https://app.gnani.ai), or use `--no-llm` ([Step 7](#step-7-optional-run-it-without-evon)). |
| `Error: Evon returned 403. The key is wrong or no longer active. ...` (or `401`) | The key was mistyped, deleted or switched off. | Copy a fresh key from [app.gnani.ai](https://app.gnani.ai) into `.env`. |
| `Error: Evon returned 400.` (or another number) | Evon, or the AI service in `LLM_BASE_URL`, refused the request. | Check the `LLM_` lines in `.env` against [.env.example](.env.example). |
| `Retrying (1 of 3): Evon is busy` | Evon is busy, or something else is using the same key. | Nothing. The program waits and tries again by itself. |
| `Error: Evon is busy (RateLimitError) on all 4 tries. ...` | Evon stayed busy, or today's tokens are used up. | Wait a minute and run the same command again. The answers already saved are kept, and only the complaints that are left are paid for. If it keeps happening, wait until midnight, when the daily limit resets. |
| `Asked again: ...` | An answer failed a check, for the reason shown. | Nothing. If the second answer fails too, the pack tells the reviewer. |
| `None: a person must choose` instead of a category | No category fits, or Evon's answer could not be used. | Choose the category yourself, or run that complaint again with `--only`, which always asks Evon again. |
| `Error: this free test has no network, and Evon is not pretended. ...` | You ran `dry_run.py` without `--no-llm`. Nothing was sent. | Add `--no-llm`. |
| `Error: TB-1043: received_on must be a date like 2026-12-22, not '8/12/2026'.` | A date is written another way. `as_of`, `replied_on` and `read_on` have the same rule. | Write year-month-day, like `2026-12-08`. |
| `Error: TB-1043: received_on, replied_on and as_of are not in order. Check the dates.` | A complaint is dated after `as_of` or today, or the reply is earlier than the complaint. | Correct the dates. If you copied the sample file, delete the `as_of` line. |
| `Error: TB-1042: longer_limit_days must be a whole number of at least 30.` | The longer limit is in quotes, or shorter than 30. The scheme uses whichever is higher. | Write it like `45`, without quotes, or delete the line. |
| `Error: TB-1042: language xx-IN is not in reply_frame.json. ...` | The language code is misspelled, or has no fixed lines yet. | Use a code the message lists, or [add the language](#change-the-fixed-lines-or-add-a-language). |
| `Error: Two complaints have the id TB-1042. Give each its own id.` | A number is used twice. | Change one of them. |
| `Error: TB-1043: text is empty.` or `Error: ... has no complaints in it.` | Something is blank. | Fill it in, or delete that complaint. |
| `Error: No complaint has the id TB-9. Use one of: ...` | The number after `--only` is wrong. | Use one from the list in the message. |
| `Error: ... has no saved answer for ...` | You used `--no-llm` with a new complaint. Everything before this passed. | Leave out `--no-llm`, so Evon can answer. |
| `Error: The text of TB-1042 has changed since sample_evon_triage.json was saved. ...` | You edited a sample complaint and used `--no-llm`. | Leave out `--no-llm`. |
| `Error: Missing field 'name' in an input file. ...` | A line is missing or its name is misspelled. | Compare your file with [the fields](#the-settings-and-fields). |
| `Error: ... is not valid JSON: Expecting ',' delimiter: line 4 column 3` | A comma, quote or bracket is missing near that line. | Compare it with [the blank template](#a-blank-template-to-start-from). |
| `Error: ... is not saved as UTF-8 text. ...` | The file was saved in another format. | Save it again and choose **UTF-8**. |
| `Error: ... must start with { and end with }.` | The outer brackets are missing. | Compare it with [the blank template](#a-blank-template-to-start-from). |
| `Error: categories.json: every category needs its own whole number as id, starting from 1.` | Two categories share a number, or one isn't a number. | Number them 1, 2, 3 and so on, without quotes. |
| `Error: categories.json: no_reply_days must be a whole number of days.` | The number is in quotes, or is zero. | Write it like `30`, without quotes. |
| `Error: reply_frame.json: hi-IN needs language, opening, ...` | A fixed line is missing, or has curly brackets the program doesn't know. | See [the list of lines](#change-the-fixed-lines-or-add-a-language). |
| `Error: reply_frame.json: keep en-IN. ...` | The English lines were deleted. | Put them back. The English version for the reviewer uses them. |
| `Error: File not found: ...` | A file name in your command is wrong. | Check the spelling, and that the file is in this folder. |
| `Permission denied: ...triage.csv` | The file is open in Excel. | Close it and run again with `--no-llm --replay out/evon_triage.json`, which is free. |
| `.env.txt` instead of `.env` (Windows) | Notepad added `.txt` when saving. | Run `ren .env.txt .env` in the terminal. |

## How it works, in one picture

```mermaid
flowchart LR
  A[complaints.json] --> B[Hide account,<br/>card and phone numbers]
  B --> C[Evon thinks,<br/>then picks a category]
  K[categories.json] --> C
  B --> X[Evon reads again,<br/>picks and notes facts]
  K --> X
  C --> D[Program compares the two<br/>and works out dates]
  X --> D
  D --> E[Evon restates<br/>the problem]
  E --> F[Program checks,<br/>adds fixed lines]
  R[reply_frame.json] --> F
  F --> G[review_pack.md]
  G --> H[A person decides<br/>and replies]
```

Reading it left to right:

1. **complaints.json** is what the customers wrote.
2. **Hide account, card and phone numbers.** Any number of 9 digits or more, any email address, UPI ID or PAN, and an OTP, PIN or CVV written right after its name, is replaced before anything leaves your computer.
3. **Evon thinks, then picks a category** from **categories.json**, and gives a reason.
4. **Evon reads again, picks and notes facts.** This second read never sees the first. It also notes the summary, the sentence that shows the problem, the urgency and any flags.
5. **Program compares the two and works out dates.** An answer that isn't on the list is refused. The dates are simple arithmetic, so AI is not used for them.
6. **Evon restates the problem** in one sentence, in the customer's language.
7. **Program checks, adds fixed lines** from **reply_frame.json**. It looks for promises, numbers the customer never wrote, and the wrong script.
8. **review_pack.md** is the page to read.
9. **A person decides and replies.** The program stops before this step.

## For developers: how the code works

Everything is in one file, [triage_complaints.py](triage_complaints.py). The main pieces:

| Part of the file | What it does |
|---|---|
| [dry_run.py](dry_run.py) (separate file) | Runs the script with a fake key and `socket` blocked. Evon is not faked, so use `--no-llm`. |
| `THINK_PROMPT`, `FACTS_PROMPT`, `REPLY_PROMPT` | The three instructions given to Evon. Categories and flags are filled in from [categories.json](categories.json). |
| `PROMISE_WORDS`, `CUSTOMER_VOICE`, `SCRIPTS` | Words a draft may not contain, and each language's Unicode range. |
| `thinking_off()`, `llm_api_key()`, `ask_evon()` | Call Evon through the OpenAI-compatible chat API with spacing and retries, and never send the Gnani key to another provider. |
| `question_id()`, `still_good()` | Decide whether a saved answer still fits the complaint and the instructions. |
| `ask_until_ok()` | Ask, check, and ask once more with the reason. |
| `check_category()`, `check_facts()`, `check_reply()`, `said_words()`, `mask()` | The checks, the word-list flags, and the masking. |
| `work_out_dates()` | The dates under clauses 10(1)(f) and (g). |
| `load_inputs()` | Validates all three files before any request. |
| `ask_about()`, `build_result()`, `whole_reply()` | The three requests per complaint, and the record the reviewer sees. |
| `write_pack()`, `write_csv()` | The output files. |

### Thinking mode: on by default, returned in `message.reasoning`

Evon thinks unless told not to. The first read leaves `reasoning_effort` out, which keeps thinking on. The second read and the reply send `reasoning_effort: "none"`, which turns it off. See [Evon's thinking docs](https://docs.gnani.ai/api/LLM/thinking).

```python
message = response.choices[0].message
return message.content or "", (getattr(message, "reasoning", None) or "").strip()
```

- `reasoning` is a separate field next to `content`, with no `<think>` tags to strip. It isn't in the OpenAI SDK's types, so `getattr` reads it safely when another model leaves it out.
- `low`, `medium` and `high` do not change how long Evon thinks, according to the docs.
- The docs describe a `reasoning_budget` field that limits thinking. On `evon-v3.5` a budget of 64 and no budget both gave the same 277-token answer to a small test question, so this script does not rely on it.
- Thinking counts as output tokens and towards `max_tokens`. When it uses them all up, `content` comes back empty. `MAX_TOKENS` is 4,000 for that reason, and an empty answer is asked for again.
- Give thinking one question. When the same request also asks for a second choice, a summary and flags, Evon goes back and forth over each. With only `category` and `why`, the sample's notes run from about 400 to 2,900 characters. An unclear complaint can still take 12,000.
- The notes are a view of how the model got there, not proof of why. Use `why` and `evidence` for the reviewer, and keep the notes for improving hints.

### Agreement instead of self-rated confidence

```python
agree = "" if not first or not facts else "agree" if facts["category"] == category else "DIFFER"
```

The second read has the same category list but thinking off, and it never sees the first answer. When they differ, both categories go into `check` and the first stays in `category`. The second read is the weaker one, so `DIFFER` means "decide", not "the first is wrong". Measure the agreement rate on your own labelled complaints before you use it to order work.

### Point to a sentence, don't copy it

Sentences are numbered in the prompt, and Evon returns a number for `evidence`. The script quotes the sentence itself, so the quote is always exact, and Evon doesn't spend thinking on copying Tamil or Bengali text.

```python
def sentences(text: str) -> list[str]:
    return [s for s in re.split(r"(?<=[.।?!])\s+", text.strip()) if s]
```

### Fixed lines carry the risk, Evon carries the detail

Evon writes only the one sentence that differs per customer. What happens next, who to call, and the PIN warning come from [reply_frame.json](reply_frame.json), chosen by `urgent`. That keeps commitments out of generated text.

```python
found = [w for w in words if w in body.lower()]
if found:
    return f"may read as a promise: '{found[0]}'"
new = sorted((numbers(reply) | numbers(english)) - numbers(text))
```

- Evon can answer in the customer's voice ("I cannot enter"), or send the example back as the answer. `CUSTOMER_VOICE` and a similarity check against `example` catch both. Keep dates and amounts out of `example`, because they can leak into a reply.
- A sentence that fails twice is left out. The fixed lines still make a complete, safe reply, and `check` says why.
- The promise check is a word list over the reply and its English version. It catches "refund" even in a harmless sentence, and it misses a promise worded another way. It helps the reviewer and does not replace one.
- `numbers()` treats `24500`, `24,500` and `২৪৫০০` as equal, because Evon may answer in the language's own digits.
- `build_result()` runs both checks again, so a replayed or edited file gets the same treatment.
- A second failure never stops the batch. An unusable category becomes 0 and the pack tells the reviewer.

### The dates

`no_reply_until` is `received_on` plus 30 days, or plus `longer_limit_days` (clause 10(1)(f)). `ombudsman_last_day` is 90 days after that date or after `replied_on`, whichever is later (clause 10(1)(g)). Both counts are in `clock`. The scheme names no longer limits, so `ask_about_longer_limit` only decides which categories get a point to check.

You get:

- `review_pack.md`: the page for the reviewer
- `triage.csv`: UTF-8 with a BOM so Excel shows Indian scripts. Cells that start with `=`, `+`, `-` or `@` get a leading `'`, so nothing runs as a formula.
- `triage.json`: every field, with `status_of_reply` always `DRAFT, NOT SENT`
- `evon_triage.json`: the masked text, the answers and the reasoning, saved after each complaint. Replay it with `--no-llm --replay`. `asked_with` is a short code for everything Evon was told. A saved answer is only used again when that code and the complaint still match. Answers saved by an older version of this program have no `asked_with`, so Evon is asked again once.

### Command-line options

| Option | Default | Meaning |
|---|---|---|
| `--complaints` | `complaints.json` | The complaints to sort |
| `--categories` | `categories.json` | The category list, flags and day counts |
| `--frame` | `reply_frame.json` | The fixed lines of the replies |
| `--only` | all | Ask Evon about these complaint numbers only, even if they have a saved answer. Other complaints with a saved answer stay in the pack. With `--no-llm`, the pack holds only these complaints |
| `--out` | `out` | Where the files are saved |
| `--llm` / `--no-llm` | `--llm` | Ask Evon, or replay saved answers for free |
| `--replay` | `sample_evon_triage.json` | The saved answers `--no-llm` uses |

Defaults are found next to the script, so it runs from any folder.

## Safety, privacy and limits

- **This is a sorting aid, not legal or compliance advice.** The rules are from RBI's scheme and FAQ, as of 24 Dec 2026, and can change, so check RBI's latest guidelines. A person must check every category and every reply.
- **Never connect it to automatic sending.** The drafts promise nothing by design, but no check can guarantee that.
- **Never use a flag or category to turn a customer away.** Flags point the reviewer to a clause. The Ombudsman decides what it can accept.
- **Complaints are personal data.** The program hides long numbers, email addresses, UPI IDs, PANs, and OTPs, PINs and CVVs written right after their name, but **not names, addresses or other short numbers in the text**. Get your bank's approval, under its data-protection rules (DPDP Act 2023), before you send real complaints to any AI service.
- **Look after the `out` folder.** It holds complaints and replies. Store it like any other customer record.
- **Fraud can't wait for this.** The program runs when you run it. Keep your bank's 24-hour fraud line as the way to report stolen money.
- The bank, customers and events in the sample are made up.

## Cost

You pay for one thing: **Evon tokens**. A **token** is a small piece of text an AI model is billed by, roughly a short word or part of a word. The sample's five complaints took 15 requests: 8,703 tokens in and 2,969 out. The output includes the thinking.

| Service | What it does here | Price |
|---|---|---|
| Evon (`evon-v3.5`) | Reads each complaint twice and drafts part of the reply | Per 1 million tokens: ₹14 input, ₹55 output, ₹4 cached input |

At these rates the sample is about ₹0.29: ₹0.12 for input and ₹0.16 for output. That is about ₹0.06 a complaint. Unclear complaints make Evon think longer: four of them cost ₹0.46, or about ₹0.12 each. So 1,000 complaints cost roughly ₹60 to ₹120.

**Mind the daily limit.** Free and Pay-as-you-go plans allow 100,000 Evon tokens a day, one request at a time ([limits](https://docs.gnani.ai/api/LLM/limits)). At about 2,300 to 3,300 tokens a complaint, that is about 30 to 40 complaints a day. For more, ask Gnani about a higher limit.

Rates are from [app.gnani.ai](https://app.gnani.ai) as of 25 Nov 2026 and can change, so check there before you plan a budget.

> **Last tested:** 22 Dec 2026 with `evon-v3.5`, Python 3.14. The categories, day counts and quoted clauses are from the scheme's text, read the same day.

## Next steps

Other Gnani cookbooks that build on this one:

- **Live compliance monitor**, to catch problems during a call, before they become complaints
- **Post-call QA scorecards**, to score the calls that follow a complaint
- **Call anonymiser**, to remove personal details from recorded complaints before anyone else hears them

<details>
<summary><strong>Full script</strong> (the whole of triage_complaints.py, for reading on the web)</summary>

```python triage_complaints.py
"""Sort bank complaints into the RBI Ombudsman form's categories, show Evon's reasoning, and draft replies.

Usage:
    python3 triage_complaints.py                      # the sample complaints, with Evon
    python3 triage_complaints.py --no-llm             # replay the saved sample answers, free
    python3 triage_complaints.py --only TB-1044       # one complaint

Nothing is ever sent to a customer. The program writes a review pack for a person to read.
"""

from __future__ import annotations

import argparse
import csv
import difflib
import hashlib
import json
import os
import re
import sys
import time
from datetime import date, datetime, timedelta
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

TRIES = 4  # one Evon request plus up to 3 retries when it is busy
LAST_EVON = [float("-inf")]  # when the last Evon request started
MAX_TOKENS = 4000  # the most Evon may write for one request, thinking included
INPUT_RATE, OUTPUT_RATE = 14, 55  # rupees per 1 million Evon tokens, from app.gnani.ai

# Words a draft reply may not contain, because they can read as a promise. Checked in the reply
# and in its English version. Parts of words are enough: "refund" also catches "refunded".
PROMISE_WORDS = {
    "en-IN": ["refund", "compensat", "guarantee", "reimburse", "will be credited", "will be returned",
              "will be reversed", "will return your money", "will waive", "will cancel"],
    "hi-IN": ["रिफंड", "मुआवज", "गारंटी", "पैसे वापस", "पैसा वापस", "राशि वापस", "लौटा"],
    "ta-IN": ["இழப்பீடு", "உத்தரவாத", "திருப்பித் தர", "திரும்பப் பெற", "திரும்பக் கிடை", "ரீஃபண்ட்"],
    "mr-IN": ["रिफंड", "परतावा", "भरपाई", "हमी दे", "हमी आहे", "पैसे परत", "रक्कम परत"],
    "bn-IN": ["রিফান্ড", "ক্ষতিপূরণ", "গ্যারান্টি", "টাকা ফেরত", "ফেরত দেওয়া", "ফেরত পাবেন"],
}

# Words that show Evon has copied the customer ("I cannot enter") instead of speaking to them ("you cannot enter").
CUSTOMER_VOICE = {
    "en-IN": ["I", "my", "me"], "hi-IN": ["मैं", "मैंने", "मेरा", "मेरी", "मेरे", "मुझे"],
    "ta-IN": ["நான்", "எனக்கு", "என்", "என்னை", "எனது"], "mr-IN": ["मी", "मला", "माझा", "माझी", "माझे", "माझ्या"],
    "bn-IN": ["আমি", "আমার", "আমাকে"],
}

# The letters each language is written in, to catch a reply in the wrong language.
SCRIPTS = {"en": "a-zA-Z", "hi": "\u0900-\u097f", "mr": "\u0900-\u097f", "bn": "\u0980-\u09ff",
           "pa": "\u0a00-\u0a7f", "gu": "\u0a80-\u0aff", "or": "\u0b00-\u0b7f", "ta": "\u0b80-\u0bff",
           "te": "\u0c00-\u0c7f", "kn": "\u0c80-\u0cff", "ml": "\u0d00-\u0d7f"}

CATEGORIES_TEXT = """Categories (number: name on the RBI form [our hint]):
{categories}

Choose by the main problem the customer wants fixed. 0 means no category fits."""

# First read, with thinking: only the category and the reason, so the thinking stays on that one question.
THINK_PROMPT = """You sort customer complaints at a bank in India. A person checks your answer.

""" + CATEGORIES_TEXT + """

Compare the closest categories in a few lines, decide once, and stop. Answer with one JSON object. Write "why" in English, whatever language the complaint is in:
{{"why": "one or two short sentences: why this category fits best, and what the closest other one misses", "category": number}}"""

# Second read, without thinking and without seeing the first: its own category, and the facts.
FACTS_PROMPT = """You read customer complaints at a bank in India and note the facts. A person checks your answer.

""" + CATEGORIES_TEXT + """

Flags (only when the customer says it clearly):
{flags}

The complaint's sentences are numbered. Answer with one JSON object, in English:
{{"summary": "the complaint in one short sentence",
 "category": the number of the best category,
 "second": the number of the next closest category, or 0,
 "evidence": the number of the sentence that best shows the main problem,
 "urgent": "money_leaving" if someone may be taking money from the account right now, "cannot_pay" if the customer says they lack money for food, medicine or rent, otherwise "no",
 "flags": [flag ids, or empty]}}"""

REPLY_PROMPT = """You write one sentence of a bank's reply to a customer who complained. The rest of the reply is fixed text. A person checks it all.

The main problem: {summary}

Write one polite sentence in simple, everyday {language}, in that language's own script. The bank is speaking to the customer, so turn the complaint around: the customer's "I" and "my" become "you" and "your". Say the main problem, with the details they gave. If it happened to a relative, say so.

Copy the form of this example, including its "you have told us", but take every fact from this customer's complaint and none from the example: {example}

Rules: only say what the customer said, as something they told us. Promise nothing. Do not mention refund, compensation or returning money. No apology and no greeting: those are added later.

Answer with one JSON object with two text values: {{"reply": "the sentence in {language}", "english": "the same sentence in English"}}"""

URGENT_WORDS = {"no": "no", "money_leaving": "YES, money may be leaving", "cannot_pay": "YES, cannot pay for basics"}
FRAME_LINES = ("opening", "sorry", "example", "told_us", "recorded", *URGENT_WORDS, "closing")  # the fixed lines each language needs in reply_frame.json


# ---------------------------------------------------------------------------
# Evon
# ---------------------------------------------------------------------------

def is_gnani(host: str) -> bool:
    return any(host == d or host.endswith("." + d) for d in ("vachana.ai", "gnani.ai"))


def llm_host() -> str:
    from urllib.parse import urlparse

    return urlparse(os.getenv("LLM_BASE_URL", "").strip()).hostname or ""


def llm_api_key() -> str:
    """LLM_API_KEY if set. Otherwise your Gnani key, but only for a Gnani endpoint, so it never goes to another provider."""
    if key := os.getenv("LLM_API_KEY", "").strip():
        return key
    host = llm_host()
    if host in ("localhost", "127.0.0.1", "::1"):
        return "not-needed"  # a local server such as Ollama takes no key
    if host and not is_gnani(host):
        raise ValueError(f"Set LLM_API_KEY in your .env file to your key for {host}. "
                         "The Gnani key is only sent to Gnani's own endpoint.")
    key = os.getenv("GNANI_API_KEY", "").strip()
    if not key:
        raise ValueError("Set GNANI_API_KEY in your environment or in a .env file, or pass --no-llm.")
    if not key.startswith("vach_") or any(c.isspace() for c in key):
        raise ValueError("GNANI_API_KEY should start with vach_ and have no spaces or extra characters.")
    return key


def thinking_off() -> dict:
    """Evon thinks before it answers unless this is sent, so leaving it out is what switches thinking on. Other LLMs
    may reject reasoning_effort: set LLM_REASONING_EFFORT= (empty) in .env to leave it out."""
    effort = os.getenv("LLM_REASONING_EFFORT", "none").strip()
    return {"reasoning_effort": effort} if effort else {}


def ask_evon(llm, usage: dict, messages: list[dict], **options) -> tuple[str, str]:
    """One Evon request, retried when it is busy. Returns (answer, reasoning)."""
    import openai

    for attempt in range(1, TRIES + 1):
        wait = LAST_EVON[0] + 1.1 - time.monotonic()  # Evon allows about 1 request per second per key
        if wait > 0:
            time.sleep(wait)
        LAST_EVON[0] = time.monotonic()
        try:
            response = llm.chat.completions.create(
                model=os.environ["LLM_MODEL"],
                max_tokens=MAX_TOKENS,  # too low, and thinking uses it all up and the answer comes back empty
                response_format={"type": "json_object"},
                messages=messages,
                **options,
            )
            break
        except (openai.RateLimitError, openai.InternalServerError, openai.APIConnectionError) as err:
            if attempt == TRIES:
                raise ValueError(f"Evon is busy ({err.__class__.__name__}) on all {TRIES} tries. Try again in a minute. "
                                 "If it keeps happening, you may have used up today's tokens.") from None
            print(f"  Retrying ({attempt} of {TRIES - 1}): Evon is busy")
            time.sleep(3 * attempt)
        except openai.APIStatusError as err:
            hint = ("" if err.status_code not in (401, 403)
                    else " Your key needs LLM access." if "scope" in str(err).lower()
                    else " The key is wrong or no longer active. Copy a fresh one from https://app.gnani.ai into .env.")
            raise ValueError(f"Evon returned {err.status_code}.{hint}") from None
    usage["calls"] += 1
    usage["input"] += getattr(response.usage, "prompt_tokens", 0) or 0
    usage["output"] += getattr(response.usage, "completion_tokens", 0) or 0
    message = response.choices[0].message
    # The reasoning comes back in its own field, next to the answer. It is not a standard OpenAI field.
    return message.content or "", (getattr(message, "reasoning", None) or "").strip()


def parse_json(text: str) -> dict:
    """Evon's JSON, even with a code fence or a lead-in line around it."""
    match = re.search(r"\{.*\}", text, re.S)
    data = json.loads(match.group(0)) if match else None
    if not isinstance(data, dict):
        raise ValueError("no JSON object")
    return data


def ask_until_ok(llm, usage: dict, messages: list[dict], check, **options) -> tuple[dict, str, str]:
    """Ask, check the answer, and ask once more saying what to fix. Returns (answer, reasoning, problem)."""
    answer, reasoning, problem = {}, "", ""
    for attempt in (1, 2):
        content, reasoning = ask_evon(llm, usage, messages, **options)
        try:
            answer = parse_json(content)
            problem = check(answer)
        except ValueError:
            answer, problem = {}, "the answer was not one JSON object"
        if not problem or attempt == 2:
            break
        print(f"  Asked again: {problem}")
        messages = messages + [{"role": "assistant", "content": content or "{}"},
                               {"role": "user", "content": f"Problem: {problem}. Send the whole corrected JSON object."}]
    return answer, reasoning, problem


# ---------------------------------------------------------------------------
# Checks: the program, not Evon, decides whether an answer can be used
# ---------------------------------------------------------------------------

def sentences(text: str) -> list[str]:
    """Evon points to a sentence by number and the program quotes it, so the customer's words are always exact."""
    return [s for s in re.split(r"(?<=[.।?!])\s+", text.strip()) if s]


def numbers(text: str) -> set[int]:
    """Every number in the text. 24500, 24,500 and ২৪৫০০ count as the same number."""
    return {int(n) for n in re.findall(r"\d+", re.sub(r"(?<=\d),(?=\d)", "", text))}


def check_category(answer: dict, rules: dict) -> str:
    """Why the first read can't be used, or '' if it is fine."""
    if type(answer.get("category")) is not int or answer["category"] not in {c["id"] for c in rules["categories"]} | {0}:
        return "category must be a number from the list, or 0"
    return "" if isinstance(answer.get("why"), str) and answer["why"].strip() else "why is empty"


def check_facts(answer: dict, text: str, rules: dict) -> str:
    """Why the second read can't be used, or '' if it is fine."""
    ids = {c["id"] for c in rules["categories"]} | {0}
    for field in ("category", "second"):
        if type(answer.get(field)) is not int or answer[field] not in ids:
            return f"{field} must be a number from the list, or 0"
    if not isinstance(answer.get("summary"), str) or not answer["summary"].strip():
        return "summary is empty"
    if type(answer.get("evidence")) is not int or not 1 <= answer["evidence"] <= len(sentences(text)):
        return "evidence must be the number of one sentence in the complaint"
    if answer.get("urgent") not in URGENT_WORDS:
        return f"urgent must be one of: {', '.join(URGENT_WORDS)}"
    known = {f["id"] for f in rules["flags"]}
    if not isinstance(answer.get("flags"), list) or not all(isinstance(f, str) and f in known for f in answer["flags"]):
        return f"flags must be a list with only these: {', '.join(sorted(known))}"
    return ""


def check_reply(answer: dict, text: str, language: str, frames: dict) -> str:
    """Why a draft reply needs fixing, or '' if it passes. Passing is not approval: a person still reads it."""
    reply, english = answer.get("reply"), answer.get("english")
    if not all(isinstance(t, str) and t.strip() for t in (reply, english)):
        return "was not one piece of text in each language"
    for body, words in ((reply, PROMISE_WORDS.get(language, [])), (english, PROMISE_WORDS["en-IN"])):
        found = [w for w in words if w in body.lower()]
        if found:
            return f"may read as a promise: '{found[0]}'"
    for body, code in ((reply, language), (english, "en-IN")):  # Evon can send the example back as if it were the answer
        if difflib.SequenceMatcher(None, body.strip(), frames[code]["example"], autojunk=False).ratio() > 0.75:
            return "repeats the example instead of this customer's problem"
    for body, words in ((reply, CUSTOMER_VOICE.get(language, [])), (english, CUSTOMER_VOICE["en-IN"])):
        found = [w for w in re.split(r"[\s,.;:।?!'’\"]+", body) if w in words]
        if found:
            return f"speaks as the customer ('{found[0]}'), not to the customer"
    if "the customer" in english.lower():  # Evon can repeat its instructions here instead of translating the reply
        return "has an English version that is not a translation of the reply"
    new = sorted((numbers(reply) | numbers(english)) - numbers(text))
    if new:
        return f"has a number that is not in the complaint: {', '.join(map(str, new))}"
    letters = [c for c in reply if c.isalpha()]
    script = SCRIPTS.get(language.split("-")[0])
    if script and len(re.findall(f"[{script}]", "".join(letters))) < 0.8 * len(letters):
        return f"is not written in the script of {language}"
    return ""


def said_words(flag: dict, text: str) -> list[str]:
    """Which of a flag's words are in the complaint. English words must match whole, so 'courteous' is not 'court'."""
    ends = lambda w: r"(?!\w)" if w.isascii() else ""  # Indian-language words take endings, so only their start must match
    return [w for w in flag["our_words"] if re.search(r"(?<!\w)" + re.escape(w) + ends(w), text, re.I)]


# "OTP 482913", "मेरा पिन 4829 है", but not "OTP के बाद 24500 रुपये"
SECRET_RE = re.compile(r"((?:\b(?:otp|pin|mpin|cvv)\b|ओटीपी|पिन|सीवीवी|ওটিপি|পিন|ஓடிபி|பின்)(?:[\s:,-]|is\b|was\b|number\b|no\.|code\b|नंबर|है|था){1,8})"
                       r"\d{3,8}(?![\d,.]*\d)(?!\s*(?:रुप|रूप|rs\b|rupee|/-|₹|টাকা|ரூபா))", re.I)


def mask(text: str) -> str:
    """Hide account, card and phone numbers (9 digits or more, spaces and hyphens allowed), email addresses, UPI IDs, PANs, OTPs and PINs."""
    text = re.sub(r"\S+@\S+\.\w+", "[email hidden]", text)
    text = re.sub(r"(?<![\w@])[\w.+-]{2,}@[A-Za-z][A-Za-z0-9]+(?![\w@])", "[UPI ID hidden]", text)  # a UPI ID, such as ramesh@okaxis
    text = re.sub(r"\b[A-Za-z]{5}\d{4}[A-Za-z]\b", "[PAN hidden]", text)
    text = SECRET_RE.sub(lambda m: f"{m[1]}[code hidden]", text)
    return re.sub(r"\d(?:[ -]?\d){8,}", "[number hidden]", text)


# ---------------------------------------------------------------------------
# Dates: worked out here, never by Evon
# ---------------------------------------------------------------------------

def day(value: str, where: str) -> date:
    try:
        return date.fromisoformat(value)
    except (TypeError, ValueError):
        raise ValueError(f"{where} must be a date like 2026-12-22, not {value!r}.") from None


def nice(d: date) -> str:
    return f"{d.day} {d:%b %Y}"


def work_out_dates(item: dict, clock: dict, today: date) -> dict:
    """When a customer may go to the Ombudsman, clauses 10(1)(f) and (g). The scheme sets no reply date for the bank."""
    received = day(item["received_on"], f"{item['id']}: received_on")
    # "Whichever is higher": a longer limit from RBI, NPCI or a card network counts only if a person has entered it.
    days = item.get("longer_limit_days", clock["no_reply_days"])
    if type(days) is not int or days < clock["no_reply_days"]:
        raise ValueError(f"{item['id']}: longer_limit_days must be a whole number of at least {clock['no_reply_days']}.")
    ends = received + timedelta(days=days)
    replied = day(item["replied_on"], f"{item['id']}: replied_on") if item.get("replied_on") else None
    if received > today or (replied and not received <= replied <= today):
        raise ValueError(f"{item['id']}: received_on, replied_on and as_of are not in order. Check the dates.")
    left = (ends - today).days
    status = "replied" if replied else f"day {days} PASSED" if left < 0 else f"{left} of {days} left"
    last = max(ends, replied or ends) + timedelta(days=clock["ombudsman_window_days"])
    return {"received_on": received.isoformat(), "limit_days": days, "limit_entered_by_hand": "longer_limit_days" in item,
            "no_reply_until": ends.isoformat(), "status": status, "ombudsman_last_day": last.isoformat()}


# ---------------------------------------------------------------------------
# Input files
# ---------------------------------------------------------------------------

def read_json(path: Path) -> dict:
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as err:
        raise ValueError(f"{path.name} is not valid JSON: {err}") from None
    except UnicodeDecodeError:
        raise ValueError(f"{path.name} is not saved as UTF-8 text. Save it again and choose UTF-8.") from None
    if not isinstance(data, dict):
        raise ValueError(f"{path.name} must start with {{ and end with }}.")
    return data


def load_inputs(args) -> tuple[dict, dict, dict, date]:
    rules, frames, data = read_json(args.categories), read_json(args.frame), read_json(args.complaints)
    ids = [c["id"] for c in rules["categories"]]
    if not ids or len(set(ids)) != len(ids) or any(type(i) is not int or i < 1 for i in ids):
        raise ValueError(f"{args.categories.name}: every category needs its own whole number as id, starting from 1.")
    for c in rules["categories"]:
        c["name"], c["our_hint"]
    for f in rules["flags"]:
        f["id"], f["clause"], f["rbi_words"], f["our_meaning"]
    for field in ("scheme", "url", "read_on"):
        rules["source"][field]
    for field in ("no_reply_days", "ombudsman_window_days"):
        if type(rules["clock"][field]) is not int or rules["clock"][field] < 1:
            raise ValueError(f"{args.categories.name}: {field} must be a whole number of days.")

    if "en-IN" not in frames:
        raise ValueError(f"{args.frame.name}: keep en-IN. The English version for the reviewer uses it.")
    today = day(data["as_of"], "as_of") if data.get("as_of") else date.today()
    seen = set()
    if not data["complaints"]:
        raise ValueError(f"{args.complaints.name} has no complaints in it.")
    for item in data["complaints"]:
        if item["id"] in seen:
            raise ValueError(f"Two complaints have the id {item['id']}. Give each its own id.")
        seen.add(item["id"])
        if not item["text"].strip():
            raise ValueError(f"{item['id']}: text is empty.")
        item["name"]
        if item["language"] not in frames or item["language"].startswith("_"):
            known = ", ".join(k for k in frames if not k.startswith("_"))
            raise ValueError(f"{item['id']}: language {item['language']} is not in {args.frame.name}. "
                             f"Use one of: {known}, or add it there.")
        frame = frames[item["language"]]
        try:
            frame["language"], "".join(frame[line] for line in FRAME_LINES).format(name="", id="", bank=""), frame["told_us_words"][0]
        except (ValueError, IndexError, KeyError):
            raise ValueError(f"{args.frame.name}: {item['language']} needs language, {', '.join(FRAME_LINES)} and told_us_words, "
                             "and may only use {name}, {id} and {bank}.") from None
        work_out_dates(item, rules["clock"], today)
    if args.only:
        unknown = [i for i in args.only if i not in seen]
        if unknown:
            raise ValueError(f"No complaint has the id {', '.join(unknown)}. Use one of: {', '.join(sorted(seen))}.")
    return rules, frames, data, today


# ---------------------------------------------------------------------------
# One complaint
# ---------------------------------------------------------------------------

def prompt_lists(rules: dict) -> dict:
    return {"categories": "\n".join(f"{c['id']}: {c['name']} [{c['our_hint']}]" for c in rules["categories"]),
            "flags": "\n".join(f"{f['id']}: {f['our_meaning']}" for f in rules["flags"])}


def question_id(item: dict, rules: dict, frames: dict) -> str:
    """Changes when anything Evon is told changes: the complaint, the categories, the prompts or the model."""
    frame = frames[item["language"]]
    told = [mask(item["text"]), prompt_lists(rules), frame["language"], frame["example"], THINK_PROMPT, FACTS_PROMPT,
            REPLY_PROMPT, os.getenv("LLM_MODEL", "").strip()]
    return hashlib.sha256(json.dumps(told, ensure_ascii=False, sort_keys=True).encode("utf-8")).hexdigest()[:16]


def still_good(answer: dict | None, item: dict, rules: dict, frames: dict) -> bool:
    """True if a saved answer is for this exact complaint and these exact instructions. An answer saved by an older
    version of this program has no asked_with, so nobody can tell what Evon was told: ask again."""
    return bool(answer) and answer.get("text") == mask(item["text"]) and answer.get("asked_with") == question_id(item, rules, frames)


def ask_about(llm, usage: dict, item: dict, text: str, rules: dict, frames: dict) -> dict:
    """Three Evon requests: a category with thinking, a second read without it, and one sentence for the reply."""
    lists = prompt_lists(rules)
    numbered = "\n".join(f"[{n}] {s}" for n, s in enumerate(sentences(text), start=1))
    ask = lambda prompt, body: [{"role": "system", "content": prompt}, {"role": "user", "content": body}]
    first, reasoning, _ = ask_until_ok(llm, usage, ask(THINK_PROMPT.format(**lists), text),
                                       lambda a: check_category(a, rules), temperature=0)
    facts, _, _ = ask_until_ok(llm, usage, ask(FACTS_PROMPT.format(**lists), numbered),
                               lambda a: check_facts(a, text, rules), temperature=0, **thinking_off())
    frame = frames[item["language"]]
    system = REPLY_PROMPT.format(language=frame["language"], example=frame["example"],
                                 summary=facts.get("summary") or "see the complaint")
    reply, _, _ = ask_until_ok(llm, usage, ask(system, text), lambda a: check_reply(a, text, item["language"], frames),
                               temperature=0.2, **thinking_off())
    return {"text": text, "first_read": first, "second_read": facts, "reasoning": reasoning, "reply": reply}


def whole_reply(frame: dict, evon_lines, urgent: str, fill: dict) -> str:
    """Evon's sentence between the fixed lines. Which fixed line follows depends on the urgency."""
    middle = evon_lines.strip() if isinstance(evon_lines, str) else ""
    if middle and not any(word in middle for word in frame["told_us_words"]):
        # The sentence must report what the customer said, never state it as a fact the bank accepts.
        middle = frame["told_us"] + (middle[0].lower() + middle[1:] if middle.startswith("You") else middle)
    fixed = {line: frame[line].format(**fill) for line in ("opening", "sorry", "recorded", urgent, "closing")}
    return "\n\n".join((fixed["opening"], f"{fixed['sorry']} {middle}".strip(), f"{fixed['recorded']} {fixed[urgent]}", fixed["closing"]))


def build_result(item: dict, saved: dict, rules: dict, frames: dict, bank: str, today: date) -> dict:
    """Everything the reviewer sees. Evon's answers are checked again here, so a replayed file gets the same checks."""
    text, first, facts, reply = mask(item["text"]), saved["first_read"], saved["second_read"], saved["reply"]
    names = {c["id"]: c["name"] for c in rules["categories"]}
    notes = []
    if problem := check_category(first, rules):
        notes.append(f"Evon gave no usable category ({problem}). Choose one yourself.")
        first = {}
    if problem := check_facts(facts, text, rules):
        notes.append(f"The second read could not be used ({problem}). Check yourself whether this is urgent, and look for flags.")
        facts = {}
    category = first.get("category", 0)
    if first and not category:
        notes.append("Evon found no category that fits. Choose one yourself.")
    # Two separate reads are compared, because Evon calls itself sure even when a complaint could go either way.
    agree = "" if not first or not facts else "agree" if facts["category"] == category else "DIFFER"
    if agree == "DIFFER":
        notes.append(f"The two reads differ: {category}. {names.get(category, 'none')}, or {facts['category']}. "
                     f"{names.get(facts['category'], 'none')}. Decide between them.")
    other = facts.get("category") if agree == "DIFFER" else facts.get("second")
    dates = work_out_dates(item, rules["clock"], today)
    if category in rules["clock"]["ask_about_longer_limit"] and not dates["limit_entered_by_hand"]:
        notes.append(f"A limit longer than {dates['limit_days']} days may apply (clause 10(1)(f)). "
                     "If Compliance says so, add longer_limit_days to this complaint.")
    flags = []
    for f in rules["flags"]:
        # A flag with a word list is decided by those words alone: Evon both misses and invents these two.
        words = said_words(f, text) if f.get("our_words") else []
        if words or (not f.get("our_words") and f["id"] in facts.get("flags", [])):
            flags.append(f["id"])
            notes.append(f"Possible '{f['id']}' point, clause {f['clause']}: \"{f['rbi_words']}\"."
                         + (f" The complaint says: {', '.join(words)}." if words else ""))
    problem = check_reply(reply, text, item["language"], frames)
    if problem:
        notes.append(f"Evon's sentence for the reply was left out, because it {problem}. Add your own.")
        reply = {}
    urgent = facts.get("urgent", "no")
    fill = {"name": item["name"], "id": item["id"], "bank": bank}
    return {"id": item["id"], "language": item["language"], "complaint": text,
            "category_id": category, "category": names.get(category, "None: a person must choose"),
            "other_category": names.get(other, "") if other != category else "", "two_reads": agree,
            "summary": facts.get("summary", ""), "why": first.get("why", ""),
            "evidence": sentences(text)[facts["evidence"] - 1] if facts else "",
            "urgent": urgent, "flags": flags,
            **dates, "check": notes, "reasoning": saved["reasoning"],
            "draft_reply": whole_reply(frames[item["language"]], reply.get("reply"), urgent, fill),
            "reply_in_english": whole_reply(frames["en-IN"], reply.get("english"), urgent, fill), "status_of_reply": "DRAFT, NOT SENT"}


# ---------------------------------------------------------------------------
# Output files
# ---------------------------------------------------------------------------

def quote(text: str) -> str:
    return "\n".join(f"> {line}".rstrip() for line in text.strip().splitlines())


def ombudsman_line(r: dict) -> str:
    ends, last = (nice(date.fromisoformat(r[k])) for k in ("no_reply_until", "ombudsman_last_day"))
    start = ("the bank has replied, so they can go now if they are not satisfied" if r["status"] == "replied" else
             f"they can go if there is no reply by {ends} (day {r['limit_days']}), or sooner if the bank replies and they are not satisfied")
    end = f"The last day would be {last}, or later if the bank writes to them again."
    limit = ("The longer limit was entered by hand." if r["limit_entered_by_hand"] else
             f"Both dates move later if RBI, NPCI or a card network sets more than {r['limit_days']} days for this kind of case.")
    return f"{start}. {end} {limit} (Clauses 10(1)(f) and 10(1)(g).)"


def write_pack(path: Path, results: list[dict], rules: dict, bank: str, today: date) -> None:
    source, review = rules["source"], rules["compliance_review"]
    reviewed = (f"Checked by {review['reviewed_by']} on {review['reviewed_on']}."
                if review.get("reviewed_by") and review.get("reviewed_on") else "Check RBI's site for a newer version.")
    lines = [f"# Complaint review pack: {bank}, {nice(today)}", "",
             "Everything here is a draft for a person to check. Nothing has been sent to any customer.", "",
             f"Category list: {source['scheme']}, read on {nice(day(source['read_on'], 'read_on'))} "
             f"([source]({source['url']})). {reviewed}", "",
             "| Complaint | Category | Two reads | Urgent | Time without a reply | To check |", "|---|---|---|---|---|---|"]
    for r in results:
        lines.append(f"| {r['id']} | {r['category_id']}. {r['category']} | {r['two_reads'] or '-'} | {URGENT_WORDS[r['urgent']]} "
                     f"| {r['status']} | {len(r['check'])} |")
    for r in results:
        lines += ["", f"## {r['id']}{' (URGENT)' if r['urgent'] != 'no' else ''}", "",
                  f"**In one line:** {r['summary'] or 'no summary'}", "", "**The complaint:**", "", quote(r["complaint"]), "",
                  f"**Suggested category:** {r['category_id']}. {r['category']}", "",
                  f"- **Why:** {r['why'] or '-'}", f"- **The customer's words:** \"{r['evidence'] or '-'}\"",
                  f"- **Other category to think about:** {r['other_category'] or 'nothing else'}",
                  f"- **Two reads:** {r['two_reads'] or 'not compared'}. Agreement is a hint, not proof.",
                  "- **If the customer goes to the RBI Ombudsman:** " + ombudsman_line(r)]
        if r["check"]:
            lines += ["", "**Check these points:**", "", *[f"- [ ] {n}" for n in r["check"]]]
        lines += ["", "<details class='reasoning'><summary class='reasoning'><b>How Evon reasoned</b> "
                  "(its working notes, not a decision; click to open)</summary>", "",
                  quote(r["reasoning"] or "This AI model returned no reasoning."), "", "</details>", "",
                  "**Draft reply (not sent):**", "", quote(r["draft_reply"]), "",
                  "**The same reply in English** (Evon's own translation of its sentence):", "", quote(r["reply_in_english"]), "",
                  "**Reviewer:** category [ ] right [ ] changed to ____ | reply [ ] use [ ] edit | name ____ | date ____"]
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def write_csv(path: Path, results: list[dict]) -> None:
    fields = ["id", "language", "category_id", "category", "two_reads", "other_category", "urgent", "received_on", "no_reply_until", "status",
              "ombudsman_last_day", "summary", "flags"]
    with path.open("w", encoding="utf-8-sig", newline="") as f:  # -sig so Excel shows Indian scripts properly
        rows = csv.writer(f)
        rows.writerow(fields)
        for r in results:
            cells = [", ".join(r[k]) if isinstance(r[k], list) else str(r[k]) for k in fields]
            rows.writerow([f"'{c}" if c[:1] in "=+-@" and c else c for c in cells])  # a cell must never run as a formula


def keep_edited(path: Path, write, *args) -> None:
    """Write a file. If one with other words in it is already there, a reviewer may have filled it in: keep it, renamed."""
    try:
        if path.exists():
            path.open("r+b").close()
    except PermissionError:
        raise ValueError(f"Permission denied: {path}. It is open in another program, such as Excel. Close it and run again.") from None
    old = path.read_bytes() if path.exists() else None
    new = path.with_name(path.name + ".new")
    write(new, *args)
    if old is not None and old != new.read_bytes():
        kept = path.with_name(f"{path.stem}_{datetime.now():%Y%m%d-%H%M%S-%f}{path.suffix}")
        path.replace(kept)
        print(f"Note: the {path.name} already there was different. It is kept as {kept.name}, with anything a reviewer wrote in it.")
    new.replace(path)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--complaints", type=Path, default=HERE / "complaints.json")
    parser.add_argument("--categories", type=Path, default=HERE / "categories.json")
    parser.add_argument("--frame", type=Path, default=HERE / "reply_frame.json", help="first and last lines of the replies")
    parser.add_argument("--only", nargs="+", metavar="ID", help="ask Evon about these complaints only")
    parser.add_argument("--out", type=Path, default=HERE / "out")
    parser.add_argument("--llm", action=argparse.BooleanOptionalAction, default=True,
                        help="--no-llm replays --replay instead of asking Evon (free)")
    parser.add_argument("--replay", type=Path, default=HERE / "sample_evon_triage.json")
    args = parser.parse_args()
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")

    rules, frames, data, today = load_inputs(args)
    everyone = data["complaints"]
    items = [i for i in everyone if not args.only or i["id"] in args.only]
    saved_path = args.out / "evon_triage.json"
    llm, saved, usage = None, {}, {"calls": 0, "input": 0, "output": 0}
    if args.llm:
        missing = [k for k in ("LLM_BASE_URL", "LLM_MODEL") if not os.getenv(k, "").strip()]
        if missing:
            raise ValueError(f"Set {', '.join(missing)} in your .env file, or pass --no-llm.")
        key = llm_api_key()
        import logging

        from openai import OpenAI
        logging.getLogger("httpx").setLevel(logging.WARNING)  # don't log request URLs
        llm = OpenAI(base_url=os.environ["LLM_BASE_URL"], api_key=key, max_retries=0, timeout=90)
        # Answers from an earlier run stay in the file and in the pack. Only --only pays for one again.
        saved = read_json(saved_path) if saved_path.exists() else {}
        ask = {i["id"] for i in items if args.only or not still_good(saved.get(i["id"]), i, rules, frames)}
        items = [i for i in everyone if i["id"] in ask or still_good(saved.get(i["id"]), i, rules, frames)]
        if reused := [i["id"] for i in items if i["id"] not in ask]:
            print(f"Using the answers already saved for {', '.join(reused)}. To ask Evon again, name them after --only.")
        if again := [i for i in saved if i in ask and not args.only]:
            print(f"Asking Evon again about {', '.join(again)}: the complaint, the categories, the prompts or the model changed, "
                  "or the answer was saved by an older version of this program.")
        if left := [i["id"] for i in everyone if i not in items]:
            print(f"Not in this pack yet: {', '.join(left)}. Run again without --only to add them.")
    else:
        saved = read_json(args.replay)
        lost = [i["id"] for i in items if i["id"] not in saved]
        if lost:
            raise ValueError(f"{args.replay.name} has no saved answer for {', '.join(lost)}.")
        changed = [i["id"] for i in items if saved[i["id"]]["text"] != mask(i["text"])]
        if changed:
            raise ValueError(f"The text of {', '.join(changed)} has changed since {args.replay.name} was saved. "
                             "Run without --no-llm to ask Evon again.")

    args.out.mkdir(parents=True, exist_ok=True)
    if not (rules["compliance_review"].get("reviewed_by") and rules["compliance_review"].get("reviewed_on")):
        print(f"Note: {args.categories.name} follows RBI's scheme as read on {nice(day(rules['source']['read_on'], 'read_on'))}. "
              "Check RBI's site for a newer version.")
    results = []
    for item in items:
        if llm and item["id"] in ask:
            saved[item["id"]] = ask_about(llm, usage, item, mask(item["text"]), rules, frames)
            saved[item["id"]]["asked_with"] = question_id(item, rules, frames)
            # Saved after every complaint, so a stopped run keeps what was already paid for. Written to a new file
            # that is then swapped in, so stopping halfway can't break the saved answers.
            new = saved_path.with_name("evon_triage.json.new")
            new.write_text(json.dumps(saved, ensure_ascii=False, indent=2), encoding="utf-8")
            new.replace(saved_path)
        r = build_result(item, saved[item["id"]], rules, frames, data["bank"], today)
        results.append(r)
        print(f"  {r['id']:<9} {r['category_id']:>2}. {r['category'][:44]:<44}  {r['two_reads'] or '-':<6}  "
              f"{r['status']:<14}  {'URGENT ' if r['urgent'] != 'no' else ''}{'check: ' + str(len(r['check'])) if r['check'] else 'ok'}")
    keep_edited(args.out / "review_pack.md", write_pack, results, rules, data["bank"], today)
    keep_edited(args.out / "triage.csv", write_csv, results)
    (args.out / "triage.json").write_text(json.dumps(results, ensure_ascii=False, indent=2), encoding="utf-8")
    cost = (usage["input"] * INPUT_RATE + usage["output"] * OUTPUT_RATE) / 1_000_000
    print(f"Saved review_pack.md, triage.csv and triage.json to {args.out}. Evon: {usage['calls']} call(s), "
          f"{usage['input']} tokens in, {usage['output']} out, about ₹{cost:.2f}. Nothing was sent to any customer.")


def run(main) -> None:
    """Run main(). A failure prints one clear line instead of a traceback."""
    try:
        main()
    except KeyError as err:
        sys.exit(f"Error: Missing field {err} in an input file. Check that file for a missing or misspelled name.")
    except FileNotFoundError as err:
        sys.exit(f"Error: File not found: {err.filename}")
    except (ValueError, OSError) as err:
        sys.exit(f"Error: {err}")
    except KeyboardInterrupt:
        sys.exit("Stopped.")


if __name__ == "__main__":
    run(main)
```

</details>
