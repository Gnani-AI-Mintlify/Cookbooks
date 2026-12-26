# Insurance claim status line

> **Reading this in VS Code, Notepad or TextEdit?** You're looking at the raw text, full of symbols like `#`, `**`, `|` and `` ``` ``. In **VS Code**, press **Ctrl + Shift + V** (Mac: **Cmd + Shift + V**) to see the formatted page, with real headings, bold text, tables and clickable links. On GitHub the page is formatted automatically.

Build an insurance claim status voice bot: a caller says the claim number in Hindi or English, passes a second check, and hears the claim's status and the next step.

> **Hear the result first:** open [sample.mp3](sample.mp3). It is 60 seconds, cut from two calls: the bot says in Hindi that it is an AI. Meena hears which paper is missing, asks when the money will come, and is told the bot can't say. Then Arjun corrects a digit in English, hears the number read back, and hears how much was paid. His second check is cut out here.

> **Based on IRDAI's and the government's own documents, as of 24 Dec 2026.** This is general information, not legal, financial or medical advice. Rules change, so check the latest official guidelines before you use this with real people ([the rules and their sources](#the-rules-behind-it)).

| | |
|---|---|
| **Time needed** | About 20 minutes the first time |
| **Cost** | About ₹3.02 to answer the two sample calls. The test in [Step 4](#step-4-test-it-for-free) is free. |
| **Difficulty** | Intermediate. No coding, but three Gnani services work together. |
| **Language of the sample** | Hindi and Indian English. See [Which languages does this work with?](#which-languages-does-this-work-with) |
| **What else you need** | A Gnani key with **LLM access** ([why](#2-a-gnani-api-key)). No microphone, phone line or other account. |

## Contents

1. [What this does, in plain words](#what-this-does-in-plain-words)
2. [Which languages does this work with?](#which-languages-does-this-work-with)
3. [The rules behind it](#the-rules-behind-it)
4. [What's in this folder](#whats-in-this-folder)
5. [Before you start (one time only)](#before-you-start-one-time-only)
6. [How to copy the commands in this guide](#how-to-copy-the-commands-in-this-guide)
7. [Run it, step by step](#run-it-step-by-step)
8. [Make it your own](#make-it-your-own)
9. [Put it on a phone line](#put-it-on-a-phone-line)
10. [If something goes wrong](#if-something-goes-wrong)
11. [How it works, in one picture](#how-it-works-in-one-picture)
12. [For developers: how the code works](#for-developers-how-the-code-works)
13. [Privacy](#privacy)
14. [Cost](#cost)
15. [Next steps](#next-steps)

## What this does, in plain words

Deepmala Insurance, a made-up insurer, gets the same call all day: "what happened to my claim?" This bot answers it. Meena asks in Hindi about her scooter. Arjun asks in English about a hospital bill, and corrects one digit of his claim number.

**You give it:**

| What | What's in it | Example |
|---|---|---|
| [claims.json](claims.json) | The claims, and where each one stands | `"status": "paid", "amount_rupees": 42650` |
| [phone_lines.json](phone_lines.json) | Every sentence the bot can say, in each language | `"Your claim number is {number}. Is that right?"` |
| Caller recordings | One sound file for each thing a caller says | "six one nine four, double five, two eight" |

**What happens in a call:**

| Step | What happens | Which part does it |
|---|---|---|
| Greet | The bot says it is an AI and that the call is recorded, in both languages. | A fixed sentence |
| Hear | The caller's speech becomes text. | **Prisma**, Gnani's speech-to-text service |
| Note | The text becomes one small form: what the caller wants, and any digits. | **Evon**, Gnani's AI writing model |
| Check | Every digit is checked against the caller's words. The number is read back for a "yes". Then the bot asks for the last four digits of the registered mobile number. | Fixed rules in the program |
| Look up | The claim is found only if both numbers match. | Fixed rules in the program |
| Speak | The status and next step are said out loud. | **Timbre 3**, Gnani's text-to-speech service |

**Evon never writes a word the caller hears.** Every status, amount, date and next step comes from your two files. Evon doesn't see the claims at all.

**Five promises the program keeps:**

- **It says it is an AI.** The program stops if a greeting doesn't say so.
- **A stranger with a claim number learns nothing.** An unknown claim number and a wrong mobile number get the same reply. After two failed checks a person takes over.
- **It never predicts.** Asked "will I get my money?" while a claim is open, it says it can't tell. If the claim is already decided, it repeats the decision. The program also refuses sentences such as "your claim will be approved".
- **A person is always one word away.** The caller can say "agent" (`एजेंट`) at any point.
- **It doesn't hang up on someone who needs help.** Only a clear goodbye, or a plain "no" to "Is there anything else?", ends the call. "I don't understand" (`समझ नहीं आया`) gets the last answer again, and "I don't have the bill" (`बिल नहीं है`) gets an offer of a person.

## Which languages does this work with?

| Language | What to expect |
|---|---|
| Hindi (`hi-IN`) and Indian English (`en-IN`) | **Recommended.** This is what the sample uses and what was tested. |
| Hindi and English mixed | The digit rules know both, and `डबल` as well as "double". **Not tested** with recordings. |
| Other Indian languages | **Not ready.** The program can say numbers and dates only in Hindi and English, so it stops if you add another language. A caller who speaks another one is answered in Hindi. |

The language of the caller's first sentence is used for the whole call.

**Fit the sentences to your callers.** Read [phone_lines.json](phone_lines.json) aloud with your team before you use it, most of all `not_approved`, `no_promise` and `complaint`.

## The rules behind it

India's insurance regulator is **IRDAI**. These points were read in its own documents on 24 Dec 2026:

| Rule | Where it is |
|---|---|
| **Health claims** other than cashless: settled within 15 days of submitting the claim. Cashless: a decision within 1 hour, and final approval within 3 hours of the discharge request. | [Master Circular on Protection of Policyholders' Interests][mc], 5 Sep 2024, health part |
| **Health claim documents** are collected from the hospital by the insurer or its administrator. The policyholder "shall not be required to submit the documents". The program therefore refuses the status `documents_needed` on a health claim. | Same circular, health part |
| **Motor and other retail general claims:** where a survey is needed, a surveyor within 24 hours, the report within 15 days, and a decision within 7 days of the report. | Same circular, general part |
| **Life insurance death claims:** 15 days, or 45 days if an investigation is needed. | Same circular, life part |
| **Late settlement:** interest at the bank rate plus 2 percent, which the insurer must pay without being asked. | Same circular |
| **Rejected or cut claims:** the insurer must give details that refer to the policy's terms and conditions. | Same circular, health part |
| **Complaints:** acknowledged at once and answered within 14 days. | Same circular |
| **Insurance Ombudsman:** free, for claims up to ₹50 lakh, if the complaint isn't resolved within 30 days or the policyholder doesn't accept the answer. | Same circular |
| **Ombudsman cases:** insurers must send their written reply within 7 days of the Ombudsman's notice. | [IRDAI circular][scn], 23 Jul 2026 |
| **Bima Bharosa**, IRDAI's complaint portal: call 155255 or 1800 4254 732, or write to complaints@irdai.gov.in. | [Bima Bharosa contact page][bb] |
| **Personal data:** the DPDP Rules, 2025 were notified in November 2025, with eighteen months to comply in phases. A notice must say clearly what the data is used for, and people must be told about a breach. | [Government summary, PIB][dpdp] |

[mc]: https://irdai.gov.in/document-detail?documentId=5625747
[scn]: https://irdai.gov.in/document-detail?documentId=9681522
[bb]: https://bimabharosa.irdai.gov.in/Home/CallCenter
[dpdp]: https://static.pib.gov.in/WriteReadData/specificdocs/documents/2025/nov/doc20251117695301.pdf

**What official pages did not settle:**

- **How long the insurer has to answer a complaint.** The circular and the [Bima Bharosa home page](https://bimabharosa.irdai.gov.in/) say 14 days, but the portal's [questions page](https://bimabharosa.irdai.gov.in/Home/FAQ) still says 15. The bot says fourteen, as in the circular.
- **AI disclosure.** No IRDAI rule that a voice bot must say it is an AI was found. The bot says so anyway, because callers should know.
- **Later changes.** The table is as of 24 Dec 2026. Before you use it, look for newer circulars on IRDAI's site, and for newer data protection dates on MeitY's ([the current ones](https://www.meity.gov.in/static/uploads/2025/11/c56ceae6c383460ca69577428d36828b.pdf)).

The bot doesn't quote claim deadlines to callers. Which one applies depends on the policy and the claim, and that is a question for a person.

## What's in this folder

| File | What it is | Do you need to change it? |
|---|---|---|
| [answer_claim_calls.py](answer_claim_calls.py) | **The program itself.** You run this. | No |
| [claims.json](claims.json) | **The claims:** six made-up ones, one for each status. | **Yes**, to use your own ([how](#fill-in-your-claims)) |
| [phone_lines.json](phone_lines.json) | **Every sentence the bot says**, in Hindi and English, and its voice. | **Yes**, at least the company name ([how](#change-what-the-bot-says)) |
| [dry_run.py](dry_run.py) | **The free tester.** Runs both calls against a pretend Gnani service on your computer, so nothing is charged ([Step 4](#step-4-test-it-for-free)). | No |
| [check_replies.py](check_replies.py) | **Free checks of the bot's replies:** when it ends a call, what it says about money, and what it keeps secret ([Step 4c](#step-4-test-it-for-free)). | No |
| `sample_callers/` | **The callers' 11 recordings.** Meena and Arjun are Timbre 3 voices, not real people. | No. Use your own recordings instead ([how](#use-your-own-recordings)) |
| [sample_callers.json](sample_callers.json) | What Meena and Arjun say. | Only to change the sample callers |
| [sample_evon_turns.json](sample_evon_turns.json) | What Prisma heard and Evon noted on a real run, saved so the free test can replay it. | No |
| [.env.example](.env.example) | **A template for your private API key** and the Evon settings. You copy it to a file called `.env`. | **Yes, once** ([Step 3](#step-3-add-your-api-key)) |
| [requirements.txt](requirements.txt) | The list of Python add-ons this program needs. | No |
| [sample.mp3](sample.mp3) | What the result sounds like, so you know what to expect. | No |
| `out/` | Appears after your first run. The recorded calls and their results are saved here. | No |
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

**Your key needs LLM access, so it can use Evon.** If you're not sure, the program tells you on the first real run (see [If something goes wrong](#if-something-goes-wrong)). The free test in [Step 4](#step-4-test-it-for-free) doesn't need it.

### 3. A terminal open in this folder

A **terminal** is a window where you type commands.

- **Windows:** open this folder (`74-claim-status-line`) in File Explorer. Click the address bar at the top, type `powershell` and press **Enter**. A blue or black window opens, already inside this folder.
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

**4a. Try the digit rules.** This shows which digits the program finds in a sentence. It uses no internet and no key.

**Windows:**

```powershell
python answer_claim_calls.py digits "six one nine four, double five, two eight"
```

**Mac:**

```bash
python3 answer_claim_calls.py digits "six one nine four, double five, two eight"
```

**You should see:**

```text
  digits  61945528
  count   8 (a claim number has 8)
  hi-IN   छह एक नौ चार, पाँच पाँच दो आठ
  en-IN   six one nine four, five five two eight
```

Hindi works too: try `"चार पाँच आठ दो, डबल सात, एक तीन"`.

**4b. Test both calls.** This runs the program against a pretend version of Gnani's services. **Nothing is sent and nothing is charged.** The `--no-llm` option means Evon isn't asked: the program replays what Evon noted on a real run, saved in [sample_evon_turns.json](sample_evon_turns.json). The checks, the lookup and the sentences run for real.

**Windows:**

```powershell
python dry_run.py answer_claim_calls.py answer --no-llm --out out/test
```

**Mac:**

```bash
python3 dry_run.py answer_claim_calls.py answer --no-llm --out out/test
```

**You should see** both calls, ending like this:

```text
...
  caller  Okay, thank you, bye
    evon  {"caller_wants": "goodbye", "digits": ""}
  bot     Thank you for calling. Goodbye.
  -> answered, 113 s
Saved 2 calls to out\test. Billable characters: 1498. Prisma audio: 38.6 s. Evon: 0 calls, 0 input and 0 output tokens.
[dry run] 24 request(s), 1498 billable characters
```

The sound files in `out/test` are only beeps. On a Mac, the folder name shows `/` instead of `\`.

**4c. Check the replies.** This types more than 100 short sentences, such as "not clear" and `बिल नहीं है`, into the bot's rules, each with several notes Evon could make, right or wrong. Run it again whenever you change [phone_lines.json](phone_lines.json).

**Windows:**

```powershell
python dry_run.py check_replies.py
```

**Mac:**

```bash
python3 dry_run.py check_replies.py
```

**You should see:**

```text
All 1388 checks passed.
[dry run] 0 request(s), 0 billable characters
```

### Step 5: Answer the sample calls for real

**Where to type this:** in the same terminal window as Steps 1 to 4. Check the line still starts with `(.venv)`. If you closed the window, open a new terminal in this folder ([how](#3-a-terminal-open-in-this-folder)) and run [Step 1b](#step-1-make-a-private-python-space) first.

**Windows:**

```powershell
python answer_claim_calls.py answer
```

**Mac:**

```bash
python3 answer_claim_calls.py answer
```

The bot says the year only for dates that are not in the current year. **From 1 January 2027 your run also says "twenty twenty six"**, so it is a little longer than the one below. To get the same sentences, add `--today 2026-12-24`.

This takes about 32 seconds and costs about ₹3.02.

**You should see**, for each turn:

| Line starts with | What it shows |
|---|---|
| `caller` | What Prisma heard. |
| `evon` | What Evon noted: what the caller wants, and the digits. |
| `bot` | What the caller hears. |
| `->` | How the call ended: `answered`, `handed to a person` with the reason, `ended by the caller`, or `not finished`. |

From a real run (`...` marks lines left out here):

```text
Call meena_hindi:
  bot     नमस्ते, दीपमाला इंश्योरेंस। मैं एक एआई असिस्टेंट हूँ, इंसान नहीं। यह कॉल रिकॉर्ड होती है। अपना आठ अंकों का क्लेम नंबर बोलिए। किसी इंसान से बात करनी हो, तो कभी भी एजेंट बोलिए।
  bot     Hello, this is Deepmala Insurance. I am an AI assistant, not a person. This call is recorded. Please say your eight digit claim number. To talk to a person, say agent at any time.
  caller  नमस्ते, मुझे अपने स्कूटर के claim के बारे में पूछना है। नंबर है 45827713।
    evon  {"caller_wants": "status", "digits": "45827713"}
  bot     आपका क्लेम नंबर है चार पाँच आठ दो, सात सात एक तीन। क्या यह सही है?
  caller  हाँ, बिल्कुल सही है
    evon  {"caller_wants": "yes", "digits": "45827713"}
  bot     धन्यवाद। अब पॉलिसी में दर्ज मोबाइल नंबर के आखिरी चार अंक बोलिए।
  caller  9206
    evon  {"caller_wants": "status", "digits": "9206"}
  bot     आपका क्लेम आठ दिसंबर को मिला। अभी हमें आपसे यह कागज़ चाहिए: मरम्मत का बिल। इसकी साफ़ फ़ोटो दीपमाला ऐप में डालिए, या नज़दीकी शाखा में दीजिए। और कुछ पूछना है?
  caller  अच्छा, तो पैसे कब तक आ जाएँगे?
    evon  {"caller_wants": "when_or_whether", "digits": "0"}
  bot     क्लेम मंज़ूर होगा या नहीं, और पैसे कब आएँगे, यह मैं नहीं बता सकती। यह फ़ैसला क्लेम अधिकारी करते हैं। और कुछ पूछना है?
  caller  ठीक है, धन्यवाद।
    evon  {"caller_wants": "other", "digits": ""}
  bot     कॉल करने के लिए धन्यवाद। नमस्ते।
  -> answered, 86 s
Call arjun_english:
  ...
  caller  Hello I want to know about my hospital claim the number is 61945528.
    evon  {"caller_wants": "status", "digits": "61945528"}
  bot     Your claim number is six one nine four, five five two eight. Is that right?
  caller  No, the last digit is 3 not 8.
    evon  {"caller_wants": "no", "digits": "61945523"}
  bot     Your claim number is six one nine four, five five two three. Is that right?
  caller  Yes, that's right
    evon  {"caller_wants": "yes", "digits": "61945523"}
  bot     Thank you. Now please say the last four digits of the mobile number on your policy.
  caller  It is 4417.
    evon  {"caller_wants": "status", "digits": "4417"}
  bot     We sent forty two thousand six hundred fifty rupees for your claim to your bank account on nine December. Our letter shows how the amount was worked out. Is there anything else?
  caller  That is less than my hospital bill, how do I complain?
    evon  {"caller_wants": "complaint", "digits": ""}
  bot     First, write to our complaints team. They have to answer within fourteen days. If you are not satisfied, call Bima Bharosa on one five five, two five five, or complain to the Insurance Ombudsman, which is free. Is there anything else?
  caller  Okay, thank you, bye
    evon  {"caller_wants": "goodbye", "digits": ""}
  bot     Thank you for calling. Goodbye.
  -> answered, 101 s
Saved 2 calls to out. Billable characters: 1498. Prisma audio: 38.6 s. Evon: 11 calls, 6197 input and 476 output tokens.
```

**Look at Arjun's second turn.** He says "No, the last digit is 3 not 8". Evon notes the whole corrected number, the program checks that the changed digit is one he just said, and the new number is read back before anything else happens.

**Look at Meena's last turn.** Evon noted "ठीक है, धन्यवाद" ("okay, thank you") as `other`. The program checks the words themselves: nothing is left once "okay" and "thank you" are taken out, so it is a clear goodbye.

Evon can note a turn differently from run to run, so your run may differ a little. If a note doesn't fit the caller's words, the bot asks again. After three such turns in a row, it passes the call to a person.

### Step 6: Look at the results

Open the `out` folder inside this folder. You'll find:

| File | What it is | How to open it |
|---|---|---|
| **meena_hindi.wav**, **arjun_english.wav** | One whole call each, both voices. | Double-click it. |
| **clips/01.wav** and so on | Each sentence the bot spoke. | Double-click it. |
| **calls.json** | Every turn: what was heard, what Evon noted, what the bot said, and how the call ended. | Any text editor. |
| **turns.json** | What Prisma heard and Evon noted, in the same form as [sample_evon_turns.json](sample_evon_turns.json). | Any text editor. |

If you run it again with the same `--out`, the earlier `calls.json`, `turns.json` and recordings are first copied to `earlier_1` in that folder, then `earlier_2`, and so on. So the list of calls handed to a person is never lost. These copies hold what callers said: delete them when you no longer need them.

One turn in `calls.json`:

```json
{
  "heard": "No, the last digit is 3 not 8.",
  "noted": {
    "caller_wants": "no",
    "digits": "61945523"
  },
  "said": "Your claim number is six one nine four, five five two three. Is that right?"
}
```

### Step 7 (optional): Make the sample callers again

You only need this if you change [sample_callers.json](sample_callers.json). It has Timbre 3 speak the callers' lines (440 characters, about ₹0.79).

**7a. Make the recordings** in a new folder, so the ones that come with this cookbook stay as they are:

**Windows:**

```powershell
python answer_claim_calls.py make-sample --out out/sample_callers
```

**Mac:**

```bash
python3 answer_claim_calls.py make-sample --out out/sample_callers
```

**You should see** one line per caller turn, ending `Saved 11 caller turns to ... Billable characters: 440`.

**7b. Answer the new recordings:**

**Windows:**

```powershell
python answer_claim_calls.py answer --audio out/sample_callers
```

**Mac:**

```bash
python3 answer_claim_calls.py answer --audio out/sample_callers
```

## Make it your own

### Fill in your claims

Export your claims into [claims.json](claims.json). One claim looks like this:

```json
{"claim_number": "45827713", "mobile_last4": "9206", "kind": "motor", "status": "documents_needed",
 "received_on": "2026-12-08", "updated_on": "2026-12-14", "documents": ["repair_bill"]}
```

| Field | What to put |
|---|---|
| `claim_number` | Eight digits, inside quotes. For another length, change `NUMBER_LENGTH` near the top of the program, and "eight digit" in [phone_lines.json](phone_lines.json). |
| `mobile_last4` | The last four digits of the mobile number on the policy, inside quotes. |
| `kind` | `health`, `motor` or `other`. |
| `status` | One of the six below. |
| `received_on`, `updated_on` | Dates written `YYYY-MM-DD`. |
| `documents` | Only for `documents_needed`. Each one needs a name under `documents` in [phone_lines.json](phone_lines.json), in both languages. |
| `amount_rupees` | Only for `paid`. A whole number without quotes, up to 9999999. |

| Status | What the caller hears |
|---|---|
| `received` | The claim arrived, and checking hasn't started. |
| `documents_needed` | Which papers are missing, and how to send them. Not for health claims ([why](#the-rules-behind-it)). |
| `survey` | A surveyor will look at the damage. Don't repair the vehicle before that. |
| `under_review` | The claims team is checking it. |
| `paid` | How much was sent, and when. |
| `not_approved` | It was not approved, where the reason is, and how to complain. |

**The bot is only as right as this file.** It says a claim is paid if the file says so, so export it often.

### Change what the bot says

Edit the sentences in [phone_lines.json](phone_lines.json), then run [Step 4c](#step-4-test-it-for-free). Keep these four rules:

- **Keep the words in `{curly brackets}`.** The program fills them in. It stops if a sentence loses an amount, a document, the claim number or the helpline.
- **Keep "I am an AI assistant" (`मैं एक एआई असिस्टेंट हूँ`) in every greeting.** The program stops without it. If you don't record calls, take out the sentence about recording.
- **Say what has happened, not what will.** The program refuses a sentence that has money or approval in it and also a word such as "will", "soon", `जल्द` or `मिलेंगे`. It is strict, so it can refuse a harmless sentence, and it can't catch every wording. Read each sentence yourself.
- **Change both languages together.** Statuses and documents need text in each one.

**The voices.** Write the name exactly as shown: Avinash, Shubham, Prakash, Devansh, Yashraj and Harshad are male, and Shivani, Lakshmi, Kalpana, Vasudha, Chetana, Riyaa and Tarika are female. The Hindi sentences are written for a woman (`नहीं बता सकती`), so change those verbs if you pick a male voice.

**`anything_else`** is added after every answer. Keep it a question, because a plain "no" after it ends the call.

**Audio tags.** `<pauses>` adds a short silence, and `<slow>` slows down what follows. The full list is `<giggle>` `<laugh>` `<sigh>` `<exhales>` `<sniffles>` `<yawns>` `<coughs>` `<clears throat>` `<whispers>` `<shouting>` `<excited>` `<slow>` `<pauses>`. A claims line rarely needs more than those first two. Tags count as characters you pay for.

### Use your own recordings

1. Add a call to a copy of [sample_callers.json](sample_callers.json), with an `id` and one line of text per turn.
2. Record each turn and save it as `my_callers/THE_ID/turn_1.wav`, `turn_2.wav` and so on. Each must be 0.3 to 30 seconds. Only record people who have agreed to it.
3. Convert phone recordings with [ffmpeg](https://ffmpeg.org), a free tool. The command is the same on Windows and Mac: `ffmpeg -i turn_1.m4a -ac 1 -ar 24000 turn_1.wav`
4. Run `answer` with `--calls my_callers.json --audio my_callers`.

## Put it on a phone line

- **Connect your telephony provider.** Record each caller turn until about a second of silence, then run `transcribe`, `ask_evon` and `call.reply`, and play the sentence. Keep one `Call` object for each phone call.
- **Make "agent" real.** The program says the sentence and marks the call `handed to a person`. It doesn't transfer anything. Connect that to your own queue, and don't promise a person when nobody is there.
- **Limit tries across calls.** Two failed checks end one call, but a caller can ring again. Count failures for each claim number and phone number on your side.
- **Ask your security team about the second check.** Four digits of a mobile number are easy to look up for someone who knows the policyholder. A one-time code sent to the registered number is stronger.
- **Replace `claims.json`** with a lookup in your claims system, inside `Call.lookup`. Keep the rule that both numbers must match.

This was tested on recorded caller turns made with Timbre 3 voices, **not** on a phone line, with real callers or with background noise. In the sample calls, Prisma wrote every claim number as digits. Digits written out as words, a request for a person, a failed check, a confused caller and the other four statuses were checked only with typed text ([Step 4c](#step-4-test-it-for-free)), without calling the three services.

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
| `Error: Timbre API returned 401` or `403` | The key is wrong or has expired. | Copy a fresh key from [app.gnani.ai](https://app.gnani.ai). |
| `Error: Prisma returned 401: ...` or `403` | Prisma did not accept the key. | Check the key in `.env`, or copy a fresh one from [app.gnani.ai](https://app.gnani.ai). |
| `Error: Set LLM_BASE_URL, LLM_MODEL in your .env file, or pass --no-llm.` | The two Evon lines are missing from `.env`. | Copy them from [.env.example](.env.example) into `.env`: `LLM_BASE_URL=https://api.vachana.ai/v1` and `LLM_MODEL=evon-v3.5`. |
| `Error: Evon returned 403. Your key needs LLM access.` | Your Gnani key can't use Evon yet. | Ask Gnani to turn on LLM access for your key at [app.gnani.ai](https://app.gnani.ai), or use `--no-llm` ([Step 4b](#step-4-test-it-for-free)). |
| `Error: Evon returned 403. The key is wrong or no longer active. ...` (or `401`) | The key was mistyped, deleted or switched off. | Copy a fresh key from [app.gnani.ai](https://app.gnani.ai) into `.env`. |
| `Error: Evon is busy (RateLimitError) on all 4 tries. Try again in a minute.` | Evon was busy and the program gave up after four tries. | Wait a minute and run it again. |
| `Error: Set LLM_API_KEY in your .env file to your key for ...` | `LLM_BASE_URL` points at another AI provider, and your Gnani key is never sent there. | Put that provider's key in `LLM_API_KEY`, or set `LLM_BASE_URL` back to `https://api.vachana.ai/v1`. |
| `Error from the LLM (Evon or the model in LLM_BASE_URL): ...` | Evon, or the AI service in `LLM_BASE_URL`, refused the request. The rest of the line says why. | Check `GNANI_API_KEY`, or `LLM_API_KEY` and `LLM_BASE_URL`, in `.env`. Or use `--no-llm` for the sample calls ([Step 4b](#step-4-test-it-for-free)). |
| `.env.txt` instead of `.env` (Windows) | Notepad added `.txt` when saving. | Run `ren .env.txt .env` in the terminal. |
| `Error: ... greeting in phone_lines.json must tell the caller they are talking to an AI, ...` | A greeting doesn't say it is an AI, or says it isn't. | Put back "I am an AI assistant" or `मैं एक एआई असिस्टेंट हूँ`. |
| `Error: The ... line '...' in phone_lines.json sounds like a promise (...)` | A sentence says what will happen to a claim or its money. | Say what has happened instead. |
| `Error: The ... line '...' in phone_lines.json must contain {...}, so the caller hears it.` | A sentence lost its amount, document, number or date. | Put the word in curly brackets back. |
| `Error: The ... line '...' in phone_lines.json has {...}, which the program can't fill in there.` or `has a curly bracket without its pair` | A word in curly brackets is misspelled or in the wrong sentence. | Compare with the file that came with this cookbook. |
| `Error: a check failed: ...` | [check_replies.py](check_replies.py) found a reply that breaks a rule. | The message says what the caller said and what the bot answered. Undo your last change, or fix it. |
| `Error: ... in phone_lines.json has no text for: ...` | A sentence is missing in one language. | Add it. Compare with the other language. |
| `Error: ta-IN in phone_lines.json is not ready to use. ...` | You added a language the program can't say numbers in. | Use Hindi and English only. |
| `Error: fallback_language in phone_lines.json must be one of: ...` | It names a language that isn't in the file. | Use `hi-IN` or `en-IN`. |
| `Error: '...' (...) is not a voice this cookbook uses. ...` | A voice name is misspelled. | Copy a name from [the list](#change-what-the-bot-says). |
| `Error: Unknown audio tag(s) [...]` | A tag is misspelled or not supported. | Use only the [13 tags](#change-what-the-bot-says). |
| `Error: claim_number '...' in claims.json must be 8 digits inside quotes.` (or `mobile_last4 ... 4 digits`) | The number has the wrong length, or no quotes. | Write it like `"45827713"`. |
| `Error: Claim ... is in claims.json twice. Keep one.` | Two claims have the same number. | Remove one. |
| `Error: Claim ...: unknown status '...'` or `kind must be health, motor or other` | A word the program doesn't know. | Use one from [the tables](#fill-in-your-claims). |
| `Error: Claim ...: IRDAI says the insurer collects health claim documents from the hospital, ...` | A health claim has the status `documents_needed`. | Use another status ([why](#the-rules-behind-it)). |
| `Error: Claim ...: list at least one entry in documents.` or `'...' has no name in the ... documents list.` | A document is missing, or has no spoken name. | Add it to the claim, and to `documents` in both languages. |
| `Error: Claim ...: amount_rupees must be a whole number above 0, without quotes.` or `Can't say ... in words.` | The amount is text, zero, or too large. | Write it like `42650`, up to 9999999. |
| `Error: Claim ...: received_on must be a date like 2026-12-09.` | A date is written another way. | Use `YYYY-MM-DD`. |
| `Error: claims.json has no claims. Add at least one.` | The list is empty. | Add a claim. |
| `Error: Missing field '...' in an input file. ...` | A field is missing or misspelled. | Compare your file with the one that came with this cookbook. |
| `Error: ... is not valid JSON: ...` | A comma, quote or bracket is missing or extra. | Look at the line number in the message. A comma goes between items, but not after the last one. |
| `Error: ...turn_1.wav is missing. Run make-sample first.` | A call has no recording in the `--audio` folder. | Run [Step 7](#step-7-optional-make-the-sample-callers-again), or add the recording ([how](#use-your-own-recordings)). |
| `Error: turn_1.wav must be a 16-bit mono WAV at 24000 Hz. ...` or `is not a WAV file this program can read` | The recording is in another format. | Convert it with ffmpeg ([how](#use-your-own-recordings)). |
| `Error: ... Each turn must be 0.3 to 30 seconds.` | A recording is too short or too long. | Trim it, or split it at a pause. |
| `Error: ... is not saved as UTF-8. ...` | A program saved the file in another format. | Open it in Notepad, choose **Save as**, and pick **UTF-8** under Encoding. |
| `Error: ... must start with { and end with }, ...` | The file holds a bare list or a single value. | Compare it with the file that came with this cookbook. |
| `... is not a date like 2026-12-24` | The date after `--today` is written another way. | Use `YYYY-MM-DD`. |
| Hindi looks like `à¤¹` in a file made with `>` (Windows) | PowerShell reads the program's text in an old format. | Run `[Console]::OutputEncoding = [Text.Encoding]::UTF8` first, in the same window. The files in `out/` are not affected. |
| `Error: sample_callers is the sample that comes with this cookbook, so it was not replaced. ...` | You ran `make-sample` without `--out`. Nothing was charged. | Add `--out out/sample_callers`. |
| `Error: sample_evon_turns.json has no saved notes for ...` | You used `--no-llm` with a call that has none. | Run without `--no-llm`. |
| `Retrying (1 of 3): ...` | A service was busy for a moment. | Nothing. The program tries again by itself. |
| The bot keeps asking for the number again | Prisma heard fewer or more than eight digits, or a digit Evon noted wasn't said. | Say one digit at a time. Check the `caller` line, and try the words with the `digits` command ([Step 4a](#step-4-test-it-for-free)). |

## How it works, in one picture

```mermaid
flowchart LR
  A[caller turn<br/>WAV] --> B[Prisma:<br/>words + language]
  B --> C[Evon: one tool call<br/>wants + digits]
  C --> D{digits really<br/>said?}
  D -- no --> R[ask again,<br/>then a person]
  D -- yes --> E[read back<br/>for a yes]
  E --> F{claim number and<br/>mobile digits match?}
  F -- no --> G[same reply<br/>for any mismatch]
  F -- yes --> H[status + next step<br/>from your files]
  R --> I[Timbre 3 speaks]
  G --> I
  H --> I
```

Reading it left to right:

1. **Prisma** writes down the caller's words and works out the language.
2. **Evon** turns the words into one tool call, `look_up_claim`, with what the caller wants and the digits.
3. **Digits really said?** The program finds the digits in the words by itself. A digit from Evon that the caller didn't say is not used. If the caller said exactly as many digits as were asked for, the program goes by its own reading.
4. **Read back for a yes.** Only the caller's own "yes" or `हाँ` moves the call on. A "no" with a corrected digit is read back again.
5. **Both numbers match?** If not, the reply is the same whichever one was wrong.
6. **Status and next step** come from your files, with amounts and dates turned into words by fixed rules.
7. **Timbre 3** speaks the sentence.

## For developers: how the code works

One file, [answer_claim_calls.py](answer_claim_calls.py). `Call` holds the whole conversation and uses no network, so you can test it without a key.

### Force one tool call, and give the model little to work with

Evon gets the question the bot just asked and the caller's words. It gets no claims and no earlier turns, so it can't repeat an old number or leak a claim.

```python
response = llm.chat.completions.create(
    model=os.environ["LLM_MODEL"].strip(), temperature=0, max_tokens=120, **thinking_off(),
    messages=messages, tools=[TOOL], tool_choice="required")
```

The text of the reply is never read, only the tool call's arguments. Without a usable tool call, the bot asks the caller again. `max_tokens` and the client's 30 second timeout stop a stalled request.

### Check the digits against the transcript

`heard_digits()` finds every digit in the caller's words: `डबल सात` is 77, "forty five" is 45, `पैंतालीस` is 45. Then each digit from Evon must be there, in the same order:

```python
def in_order(digits: str, heard: str) -> bool:
    rest = iter(heard)
    return all(d in rest for d in digits)
```

If the caller said exactly eight digits for the claim number, or four for the mobile number, and no "no" or "change", `reply()` uses `heard_digits()` and not Evon's note. So a digit that Evon drops doesn't cost the caller another try.

Extra digits are allowed, because callers correct themselves mid-sentence. The read-back catches a wrong pick. For a correction such as "the last digit is three", only the changed digits must have been said (`Call.corrected`).

### Look up with both numbers, or not at all

```python
claim = self.claims.get(number)
return claim if claim and claim["mobile_last4"] == last4 else None
```

`lookup` is the only way to a claim, and nothing in the reply or in `calls.json` says which number was wrong. The bot never says "claim number not found" at the read-back either.

### Let the caller's own words decide

Evon can note a "yes" or a "thank you" as something else, so `said_yes(text)` and `is_goodbye(...)` decide. A "yes" the caller didn't say counts for nothing. "Agent" is matched in the transcript as well as in Evon's note, so asking for a person works even if Evon misses it.

### End a call only when nothing is left

`is_goodbye()` takes out goodbyes, thanks and polite fillers such as "okay" and `जी`. If no other word is left, it is a goodbye. "No idea" and `समझ नहीं आया` leave a word behind, so they can't end a call, whatever Evon noted. A longer goodbye needs Evon's agreement too.

`is_confused()` catches "not clear" and `सुनाई नहीं दिया`, and the bot says its last answer again. The third time in a row, a person takes over.

### Answer "will I get the money?" from the status

`Call.will_it_be_paid()` gives the decision for the statuses in `FINAL`, and "I can't say" for the others. If you add a status, decide which group it belongs to. [check_replies.py](check_replies.py) asks this question for every status in both languages.

### Fail before paying

`load_lines` and `load_claims` check each greeting, look for promises and lost `{amount}` marks, and build the status sentence of every claim in every language before the first request.

### Commands and options

`digits "TEXT"`: show the digits found in a sentence.

`make-sample`: voice the sample callers with Timbre 3.

| Option | Default | Meaning |
|---|---|---|
| `--calls` | `sample_callers.json` | The callers and what they say |
| `--out` | `sample_callers` | Where to save the recordings |
| `--force` | off | Replace the sample that comes with this cookbook |

`answer`: answer every call.

| Option | Default | Meaning |
|---|---|---|
| `--calls` | `sample_callers.json` | Who calls, and how many turns |
| `--audio` | `sample_callers` | Folder with `CALL_ID/turn_N.wav` |
| `--claims` | `claims.json` | The claims |
| `--lines` | `phone_lines.json` | The sentences |
| `--out` | `out` | Where to save everything. Files from the last run are replaced |
| `--llm` / `--no-llm` | `--llm` | `--no-llm` replays the notes in `--replay` instead of asking Evon |
| `--replay` | `sample_evon_turns.json` | The saved notes used by `--no-llm` |
| `--today` | today's date | Pretend it is another day, such as `2026-12-24`. Dates in another year are said with the year |

Defaults are found next to the script, so it runs from any folder.

## Privacy

A claim can reveal an illness or an accident, so treat every call as sensitive.

**What leaves your computer:** Prisma gets each recording. Evon gets the caller's words, including the claim number and the four mobile digits. Timbre 3 gets the sentences to speak, including the status, the amount and the claim number. [claims.json](claims.json) itself is not sent anywhere.

**What stays in `out/`:** the recordings and the transcripts, with those same digits. Limit who can open the folder, and delete it when you no longer need it.

**Before real callers,** ask a qualified person what notice and consent your callers need under the DPDP Act and Rules, how long you may keep recordings, and what your agreement with each service must say. The greeting says the call is recorded, which may not be enough on its own.

The people, the insurer, and the claim and mobile numbers in this cookbook are made up. The Bima Bharosa number is real.

## Cost

The two sample calls, from the run in [Step 5](#step-5-answer-the-sample-calls-for-real):

| Service | Used | Cost |
|---|---|---|
| **Timbre 3** | 1,498 characters. The greeting is made once and used in both calls. | ₹2.70 |
| **Prisma** | 38.6 seconds of audio | ₹0.21 |
| **Evon** | 11 requests, 6,197 input and 476 output tokens (a token is a small piece of text an AI model is billed by) | ₹0.11 |
| **Total** | | **about ₹3.02** |

`make-sample` uses 440 more Timbre characters (₹0.79). You don't need it for the sample calls.

The rates this cookbook uses:

| Service | What it does | Price |
|---|---|---|
| **Timbre 3** (`timbre-v3.0`) | Text to speech | ₹18 per 10,000 characters (₹1.80 per 1,000). Tags count as characters, angle brackets included. |
| **Prisma REST** (`prisma-v3.0`) | Speech to text from a file | ₹20 per hour of audio (about ₹0.33 a minute) |
| **Evon** (`evon-v3.5`) | AI writing | Per 1 million tokens: ₹14 input, ₹55 output, ₹4 cached input |

Rates are from [app.gnani.ai](https://app.gnani.ai) as of 25 Nov 2026 and can change, so check there before you plan a budget. On a real line, save the greetings and other fixed sentences as sound files and pay for them once.

> **Last tested:** 24 Dec 2026 with `prisma-v3.0`, `evon-v3.5` and `timbre-v3.0`, Python 3.14. Tested on recorded caller turns made with Timbre 3 voices, not on a live phone line.

## Next steps

Other cookbooks that build on this one:

- **Clinic appointment booking by phone**, where Evon uses tools to change a calendar during a call
- **Hotel booking agent with LiveKit**, to talk to a bot live and interrupt it
- **Telecom plan advisor with Pipecat**, the same "the model never says a number" idea in a live pipeline

<details>
<summary><strong>Full script</strong> (the whole of answer_claim_calls.py, for reading on the web)</summary>

```python answer_claim_calls.py
"""Insurance claim status voice bot: hears the claim number in Hindi or English, checks the caller, says the status.

See which digits the program finds in a sentence (free, no key):
    python3 answer_claim_calls.py digits "six one nine four, double five, two eight"
Make the sample callers once (Timbre 3 voices two made-up callers):
    python3 answer_claim_calls.py make-sample
Answer the calls: Prisma hears each turn, Evon asks for the lookup, Timbre 3 speaks the reply:
    python3 answer_claim_calls.py answer
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import re
import shutil
import string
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

RATE = 24000  # callers and replies share it, so a whole call joins into one file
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

NUMBER_LENGTH = 8  # digits in a claim number
CHECK_LENGTH = 4  # digits of the registered mobile number used as the second check
MAX_FAILED_CHECKS = 2  # then a person takes over, so nobody can keep guessing
MAX_LOST = 3  # turns in a row the bot didn't understand, then a person takes over
HELPLINE = "155255"  # Bima Bharosa, IRDAI's grievance portal: https://bimabharosa.irdai.gov.in/Home/CallCenter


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


def shown(text: str) -> str:
    """A spoken line as printed on screen: without the audio tags."""
    return " ".join(TAG_RE.sub("", text).split())


# ---------------------------------------------------------------------------
# Numbers, by fixed rules. No digit, amount or date is ever written by an AI model.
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
ONES = ["zero", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine", "ten", "eleven", "twelve",
        "thirteen", "fourteen", "fifteen", "sixteen", "seventeen", "eighteen", "nineteen"]
TENS = ["", "", "twenty", "thirty", "forty", "fifty", "sixty", "seventy", "eighty", "ninety"]
# Other spellings of the same digits. A word that isn't here only means the bot asks again.
OTHER_SPELLINGS = {"o": 0, "oh": 0, "ज़ीरो": 0, "जीरो": 0, "सिफ़र": 0, "छः": 6, "छे": 6, "छै": 6, "पन्द्रह": 15,
                   "वन": 1, "टू": 2, "थ्री": 3, "फोर": 4, "फ़ाइव": 5, "फाइव": 5, "सिक्स": 6, "सेवन": 7, "एट": 8, "ऐट": 8,
                   "नाइन": 9}
REPEATS = {"double": 2, "डबल": 2, "डबुल": 2, "triple": 3, "ट्रिपल": 3, "ट्रिपिल": 3}
MONTHS = {
    "hi-IN": ["जनवरी", "फ़रवरी", "मार्च", "अप्रैल", "मई", "जून", "जुलाई", "अगस्त", "सितंबर", "अक्टूबर", "नवंबर", "दिसंबर"],
    "en-IN": ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October",
              "November", "December"],
}


def plain(text: str) -> str:
    """One spelling for what people and Prisma write in several ways: nukta dots, nasal marks, Hindi digits."""
    text = unicodedata.normalize("NFD", text.lower()).replace("\u093c", "").replace("\u0901", "\u0902")
    text = re.sub("[\u200b-\u200d]", "", text).replace("छ:", "छः").replace("’", "'")
    return text.translate(str.maketrans("०१२३४५६७८९", "0123456789"))


def words_of(text: str) -> list[str]:
    return re.findall(r"\d|[\u0900-\u0963]+|[a-z']+", plain(text))


DIGIT_WORDS = {plain(w): str(n) for n, w in enumerate(HINDI_0_99)} | {w: str(n) for n, w in enumerate(ONES)} \
    | {plain(w): str(n) for w, n in OTHER_SPELLINGS.items()}
TENS_WORDS = {w: n for n, w in enumerate(TENS) if w}
REPEAT_WORDS = {plain(w): n for w, n in REPEATS.items()}
# "बता दो" is "please tell me", not "tell 2".
NOT_TWO = {plain(w) for w in "बता कर दे भेज सुना करा दिला बोल".split()}


def heard_digits(text: str) -> str:
    """Every digit in what the caller said, in order: 'डबल सात, एक' is 771, 'forty five oh two' is 4502."""
    words, digits, times, i = words_of(text), "", 1, 0
    while i < len(words):
        word = words[i]
        found = word if word.isdigit() else DIGIT_WORDS.get(word, "")
        if word == "दो" and i and words[i - 1] in NOT_TWO:
            found = ""
        if word in TENS_WORDS:  # "forty five" is 45, "forty" alone is 40
            unit = DIGIT_WORDS.get(words[i + 1], "") if i + 1 < len(words) and words[i + 1] in ONES[1:10] else ""
            found, i = f"{TENS_WORDS[word]}{unit or 0}", i + bool(unit)
        if word in REPEAT_WORDS:
            times = REPEAT_WORDS[word]
        else:
            digits += found[:1] * times + found[1:]  # "double five" repeats the next digit
            times = 1
        i += 1
    return digits


def in_order(digits: str, heard: str) -> bool:
    """True if every digit was said, in this order. Extra digits may lie between them."""
    rest = iter(heard)
    return all(d in rest for d in digits)


def number_words(n: int, code: str) -> str:
    """42650 -> 'forty two thousand six hundred fifty' or 'बयालीस हज़ार छह सौ पचास'. Up to 99,99,999."""
    if not 0 <= n <= 9999999:
        raise ValueError(f"Can't say {n} in words. Use a whole number from 0 to 9999999.")
    hindi = code == "hi-IN"

    def small(x: int) -> str:
        if hindi:
            return HINDI_0_99[x]
        return ONES[x] if x < 20 else f"{TENS[x // 10]} {ONES[x % 10]}" if x % 10 else TENS[x // 10]

    lakhs, thousands, hundreds, units = n // 100000, n // 1000 % 100, n // 100 % 10, n % 100
    parts = []
    for amount, hindi_word, english_word in ((lakhs, "लाख", "lakh"), (thousands, "हज़ार", "thousand"),
                                             (hundreds, "सौ", "hundred")):
        if amount:
            parts.append(f"{small(amount)} {hindi_word if hindi else english_word}")
    if units or not parts:
        parts.append(small(units))
    return " ".join(parts)


def digit_words(digits: str, code: str) -> str:
    """'45827713' -> 'चार पाँच आठ दो, सात सात एक तीन': groups of four or fewer, easy to check by ear."""
    names = HINDI_0_99 if code == "hi-IN" else ONES
    size = 4 if len(digits) % 4 == 0 else 3
    groups = [digits[i:i + size] for i in range(0, len(digits), size)]
    return ", ".join(" ".join(names[int(d)] for d in group) for group in groups)


def date_words(value: str, code: str, today: dt.date) -> str:
    """'2026-12-09' -> 'nine December'. In any other year the year is said too: 'nine December twenty twenty six'."""
    day = dt.date.fromisoformat(value)
    words = f"{number_words(day.day, code)} {MONTHS[code][day.month - 1]}"
    if day.year == today.year:
        return words
    if code == "hi-IN":
        return f"{words} {number_words(day.year, code)}"
    century, rest = divmod(day.year, 100)
    if rest < 10:  # 2005 is "two thousand five"
        return f"{words} {number_words(day.year, code)}"
    return f"{words} {number_words(century, code)} {number_words(rest, code)}"


# ---------------------------------------------------------------------------
# The claims and the sentences: read and checked before anything is paid for
# ---------------------------------------------------------------------------
LINES = ("greeting", "ask_number", "read_back", "ask_check", "no_match", "not_heard", "ask_more", "no_promise",
         "complaint", "anything_else", "person", "goodbye")
STATUSES = ("received", "documents_needed", "survey", "under_review", "paid", "not_approved")
FINAL = ("paid", "not_approved")  # already decided: "will I get the money?" is answered with the decision
# What the program can fill in. The words in the first list must be there, or the caller misses a fact.
FILL_IN = {"read_back": (["number"], []), "complaint": (["helpline"], []),
           "status paid": (["amount", "updated"], ["received"]), "status documents_needed": (["documents"], ["received", "updated"])}
SAYS_AI = re.compile(r"\bAI\b|एआई|ए आई")
DENIES_AI = re.compile(r"\bnot (?:\w+ ){0,3}AI\b|(?:एआई|ए आई|\bAI)(?: असिस्टेंट)?(?: से)? नहीं", re.I)
# A promise is one sentence with an outcome in it (money, approval) and something that says it is still to come.
OUTCOME = re.compile(plain(
    r"\b(?:money|payment|paid|pay|amount|rupees|cash|refund\w*|settle\w*|approv\w+|reimburse\w*|credited|payout|"
    r"claim (?:will|shall|is going|is sure|should|gets|can expect))\b|पैसे|पैसा|रकम|राशि|भुगतान|पेमेंट|रुपये|रुपए|मंज़ूर|मंजूरी|सेटल|"
    r"क्लेम (?:पास|हो)|अप्रूव"))
STILL_TO_COME = re.compile(plain(
    r"\b(?:will|shall|going to|gonna|soon|shortly|expect\w*|guarantee\w*|definitely|certainly|surely|should|tomorrow|"
    r"on (?:its|the) way|about to|next (?:week|month)|within|in (?:a |the )?(?:next |few |\w+ )?(?:hours?|days?|weeks?|months?))\b|'ll\b|"
    r"जल्द|जल्दी|गारंटी|पक्का|ज़रूर|अगले|दिन में|दिनों में|दिन के अंदर|हफ़्ते|वाला है|वाले हैं|वाली है|"
    r"(?:ेगा|ेगी|ेंगे|ेंगी|ोगा|ोगी|ोंगे|एगा|एगी|एंगे|एंगी|येगा|येगी|येंगे)(?![\u0900-\u0963])"))
# "I can't say whether the claim will be settled" is the opposite of a promise.
CANT_SAY = re.compile(plain(r"\b(?:can't|cannot|can not|don't know)\b|नहीं (?:बता|कह) सक|पता नहीं"))


def promise_in(text: str) -> str:
    """The first sentence that says what will happen to a claim or its money, or ''."""
    for sentence in re.split(r"[।.!?]|<[^<>]+>", text):
        words = plain(sentence)
        if OUTCOME.search(words) and STILL_TO_COME.search(words) and not CANT_SAY.search(words):
            return sentence.strip()
    return ""


def check_fill_in(name: str, text: str, where: str) -> None:
    """Refuse a sentence that lost its {amount}, or has a word in brackets that nothing will fill in."""
    must, may = FILL_IN.get(name, ([], ["received", "updated"] if name.startswith("status ") else []))
    try:
        found = [field + (f":{spec}" if spec else "") + (f"!{change}" if change else "")
                 for _, field, spec, change in string.Formatter().parse(text) if field is not None]
    except ValueError:
        raise ValueError(f"{where} has a curly bracket without its pair.") from None
    for field in must:
        if field not in found:
            raise ValueError(f"{where} must contain {{{field}}}, so the caller hears it.")
    for field in found:
        if field not in must + may:
            raise ValueError(f"{where} has {{{field}}}, which the program can't fill in there.")


def load_json(path: Path) -> dict:
    try:
        data = json.loads(path.read_text(encoding="utf-8-sig"))  # -sig: PowerShell and Notepad can add a hidden mark
    except json.JSONDecodeError as err:
        raise ValueError(f"{path.name} is not valid JSON: {err}") from None
    except UnicodeDecodeError:
        raise ValueError(f"{path.name} is not saved as UTF-8. Open it in Notepad, choose Save as, "
                         "and pick UTF-8 under Encoding.") from None
    if not isinstance(data, dict):
        raise ValueError(f"{path.name} must start with {{ and end with }}, like the file that came with this cookbook.")
    return data


def load_lines(path: Path) -> dict:
    lines = load_json(path)
    for code, lang in lines["languages"].items():
        if code not in MONTHS:
            raise ValueError(f"{code} in {path.name} is not ready to use. This program can say numbers in "
                             f"{' and '.join(MONTHS)} only.")
        check_voice(lang["voice"], f"{path.name}, {code}")
        for kind, group, names in (("", lang, LINES), ("status ", lang["status"], STATUSES),
                                   ("next_step ", lang["next_step"], STATUSES)):
            missing = [n for n in names if not str(group.get(n, "")).strip()]
            if missing:  # a caller must never get silence because one sentence is missing
                raise ValueError(f"{code} in {path.name} has no text for: {', '.join(missing)}.")
            for name in names:
                check_tags(group[name])
                where = f"The {code} line '{kind}{name}' in {path.name}"
                check_fill_in(kind + name, group[name], where)
                if found := promise_in(group[name]):
                    raise ValueError(f"{where} sounds like a promise ('{found}'). Say what has happened, not what will.")
        greeting = lang["greeting"]
        if not SAYS_AI.search(greeting) or DENIES_AI.search(greeting):
            raise ValueError(f"The {code} greeting in {path.name} must tell the caller they are talking to an AI, "
                             "for example \"I am an AI assistant\" or \"मैं एक एआई असिस्टेंट हूँ\".")
    if lines["fallback_language"] not in lines["languages"]:
        raise ValueError(f"fallback_language in {path.name} must be one of: {', '.join(lines['languages'])}.")
    return lines


def load_claims(path: Path, lines: dict, today: dt.date) -> dict:
    """Read claims.json and build every sentence once, so a mistake shows up now and not during a call."""
    claims: dict[str, dict] = {}
    for claim in load_json(path)["claims"]:
        number = claim["claim_number"]
        for field, length in (("claim_number", NUMBER_LENGTH), ("mobile_last4", CHECK_LENGTH)):
            if not re.fullmatch(rf"[0-9]{{{length}}}", str(claim[field])) or not isinstance(claim[field], str):
                raise ValueError(f"{field} {claim[field]!r} in {path.name} must be {length} digits inside quotes.")
        if number in claims:
            raise ValueError(f"Claim {number} is in {path.name} twice. Keep one.")
        if claim["status"] not in STATUSES:
            raise ValueError(f"Claim {number}: unknown status '{claim['status']}'. Use one of: {', '.join(STATUSES)}.")
        if claim["kind"] not in ("health", "motor", "other"):
            raise ValueError(f"Claim {number}: kind must be health, motor or other.")
        if claim["status"] == "documents_needed":
            if not claim.get("documents"):
                raise ValueError(f"Claim {number}: list at least one entry in documents.")
            if claim["kind"] == "health":  # IRDAI master circular of 5 Sep 2024, health part, para 3(iii)3
                raise ValueError(f"Claim {number}: IRDAI says the insurer collects health claim documents from the "
                                 "hospital, not from the policyholder. Use another status.")
            for code, lang in lines["languages"].items():
                for document in claim["documents"]:
                    if document not in lang["documents"]:
                        raise ValueError(f"Claim {number}: '{document}' has no name in the {code} documents list.")
        if claim["status"] == "paid" and (type(claim.get("amount_rupees")) is not int or claim["amount_rupees"] < 1):
            raise ValueError(f"Claim {number}: amount_rupees must be a whole number above 0, without quotes.")
        for field in ("received_on", "updated_on"):
            try:
                dt.date.fromisoformat(claim[field])
            except (TypeError, ValueError):
                raise ValueError(f"Claim {number}: {field} must be a date like 2026-12-09.") from None
        for code, lang in lines["languages"].items():
            status_line(claim, lang, code, today)
        claims[number] = claim
    if not claims:
        raise ValueError(f"{path.name} has no claims. Add at least one.")
    return claims


def what_happened(claim: dict, lang: dict, code: str, today: dt.date) -> str:
    """The status sentence. Every fact in it comes from claims.json."""
    joiner = " और " if code == "hi-IN" else " and "
    facts = {"received": date_words(claim["received_on"], code, today),
             "updated": date_words(claim["updated_on"], code, today),
             "documents": joiner.join(lang["documents"][d] for d in claim.get("documents", [])),
             "amount": number_words(claim.get("amount_rupees", 0), code)}
    return lang["status"][claim["status"]].format(**facts)


def status_line(claim: dict, lang: dict, code: str, today: dt.date) -> str:
    """What happened, then the next step."""
    return f"{what_happened(claim, lang, code, today)} {lang['next_step'][claim['status']]}"


# ---------------------------------------------------------------------------
# One call: what to say next. No AI model and no network in here.
# ---------------------------------------------------------------------------
def word_test(words: str):
    """A test for any of these words or phrases, in the plain spelling, as whole words."""
    choices = "|".join(re.escape(plain(w)) for w in words.split("|"))
    pattern = re.compile(rf"(?<![\w\u0900-\u0963])(?:{choices})(?![\w\u0900-\u0963])")
    return lambda text: bool(pattern.search(plain(text)))


said_yes = word_test("yes|yeah|yep|right|correct|ok|okay|sure|हाँ|हां|जी|सही|ठीक|बिल्कुल|करेक्ट|यस|राइट")
said_no = word_test("no|nope|not|never|isn't|isnt|don't|dont|didn't|didnt|can't|cant|cannot|couldn't|couldnt|haven't|havent|"
                    "hasn't|hasnt|won't|wont|doesn't|doesnt|wasn't|wasnt|wrong|incorrect|नहीं|नही|मत|गलत|ग़लत|नो|नॉट|रॉन्ग")
has_more = word_test("but|question|how|what|when|why|where|which|who|help|wait|problem|लेकिन|पर|मगर|सवाल|पूछना|कैसे|क्या|"
                     "कब|क्यों|कहाँ|कौन|कितना|कितने|मदद|रुकिए|रुको|दिक्कत|परेशानी|हेल्प|प्रॉब्लम")
to_change = word_test("change|fix|correct it|correction|बदलना|बदलो|बदलिए|सही करना|सही कीजिए|सही करो|ठीक करना|ठीक कीजिए|ठीक करो")
about_mobile = word_test("mobile|phone|मोबाइल|फ़ोन|फोन")
about_claim = word_test("claim|क्लेम|claim number|पहले वाला")
asks_again = word_test("repeat|say that again|say it again|say again|once again|one more time|come again|pardon|what did you say|"
                       "दोबारा|दुबारा|फिर से|एक बार और|रिपीट|क्या कहा|क्या बोला|क्या बोले|क्या बोली")
about_hearing = word_test("understand|understood|hear|heard|clear|get that|get it|get you|follow|sure|know|idea|"
                          "समझ|समझा|समझी|सुनाई|सुना|सुन|आवाज़|आवाज|साफ़|क्लियर|पता|मालूम")
unclear = word_test("unclear|confused|confusing|कन्फ्यूज़|कन्फ्यूज")
names_person = word_test("agent|person|human|someone|somebody|operator|representative|executive|"
                         "एजेंट|एजेन्ट|इंसान|इन्सान|आदमी|ऑपरेटर|अधिकारी|कस्टमर केयर|किसी से")
wants_talk = word_test("talk|speak|connect|transfer|give me|want|need|get me|बात|मिलाइए|मिलाओ|जोड़िए|ट्रांसफर|चाहिए|कनेक्ट")
NO_PERSON = re.compile(plain(r"\b(?:don't|dont|do not|no need)\b.*\b(?:agent|person|human|someone|somebody)\b"
                             r"|(?:एजेंट|इंसान|किसी से)(?: से)?(?: बात)? (?:नहीं|मत)"))

# A goodbye is a sentence with nothing in it but these phrases. "समझ नहीं आया" and "no idea" have other words
# left over, so they never end a call.
HANG_UP = plain(r"\b(?:good ?bye|bye(?: bye)?)\b|अलविदा|बाय(?: बाय)?|(?:फ़ोन )?रखत[ाी] हूँ")
THANKS = plain(r"\b(?:thank you|thanks)(?: (?:so|very) much| a lot| again)?(?: for (?:your|the) (?:help|call|time))?\b|धन्यवाद|शुक्रिया|(?:थैंक यू|थैंक्यू|थैंक्स)"
               r"(?: (?:सो|वेरी) मच)?|नमस्ते|नमस्कार")
ALL_DONE = plain(r"\bthat(?:'s| is|s| will be|'ll be) (?:all|it)(?: for (?:now|today))?\b|\bnothing(?: else| more)?\b|"
                 r"\bno (?:more|other) questions?\b|\bi'?m (?:good|done|fine)\b|\bhave a (?:nice|good|great) day\b|"
                 r"(?:और )?कुछ (?:और )?नहीं(?: (?:पूछना|चाहिए|जानना)(?: है)?)?|(?:और )?नहीं पूछना(?: है)?|"
                 r"(?:बस )?इतना ही(?: था| है)?|बस")
PLAIN_NO = plain(r"\b(?:no|nope)\b|नहीं|नही|नो")
FILLER = plain(r"\b(?:ok|okay|alright|all right|fine|great|yes|yeah|and|then|so|now|sir|madam|ma'am)\b|"
               r"ठीक है|ओके|अच्छा|जी|हाँ|तो|फिर|चलिए|चलो|सर|मैडम|आपका|बहुत|बताने के लिए|मदद के लिए|कॉल के लिए")


def left_after(text: str, *phrases: str) -> str:
    """What is left of a sentence when these phrases are taken out as whole words. '|' marks each gap."""
    words = " ".join(words_of(text))
    for phrase in phrases:
        words = re.sub(rf"(?<![\w\u0900-\u0963])(?:{phrase})(?![\w\u0900-\u0963])", "|", words)
    return words


def is_goodbye(text: str, wants: str) -> bool:
    """A clear end to the call, or a plain 'no' to 'anything else?'. Anything else keeps the caller on the line."""
    if "?" in text or heard_digits(text):
        return False
    ending = left_after(text, HANG_UP, THANKS, ALL_DONE, PLAIN_NO)
    if "|" not in ending:
        return False
    if not re.search(r"[^\s|]", left_after(text, HANG_UP, THANKS, ALL_DONE, PLAIN_NO, FILLER).replace("'", "")):
        return True
    # "I will send the bill then, thank you": only with Evon's agreement, a polite ending and nothing negative in it.
    rest = left_after(text, HANG_UP, THANKS)
    return wants == "goodbye" and rest.rstrip().endswith("|") and not said_no(rest) and not has_more(rest) \
        and not re.search(plain(r"\bnothing\b|चाहिए"), rest)


def is_confused(text: str) -> bool:
    """'समझ नहीं आया', 'not clear', 'can you repeat that?': the caller needs to hear it again."""
    return asks_again(text) or unclear(text) or (about_hearing(text) and said_no(text) and not has_more(text))


def asks_person(text: str) -> bool:
    """'agent', or 'can I talk to someone'. 'My agent told me the claim number is ...' is not a request."""
    return names_person(text) and not NO_PERSON.search(plain(text)) and (wants_talk(text) or len(words_of(text)) <= 3)


class Call:
    """One caller. `lookup` is the only way to a claim, and it needs both numbers."""

    def __init__(self, claims: dict, lang: dict, code: str, today: dt.date):
        self.claims, self.lang, self.code, self.today = claims, lang, code, today
        self.waiting_for = "claim_number"  # then yes_or_no, mobile_digits, question
        self.number = ""
        self.claim: dict | None = None
        self.failed = self.lost = 0
        self.answer = ""  # the last thing the caller was told, to say again if they didn't follow
        self.outcome = ""  # set when the call is over

    def lookup(self, number: str, last4: str) -> dict | None:
        """The claim if both numbers match. A wrong claim number and a failed check look the same from outside."""
        claim = self.claims.get(number)
        return claim if claim and claim["mobile_last4"] == last4 else None

    def ask(self) -> str:
        """The question the call is waiting on."""
        if self.waiting_for == "yes_or_no":
            return self.lang["read_back"].format(number=digit_words(self.number, self.code))
        return self.lang[{"claim_number": "ask_number", "mobile_digits": "ask_check"}.get(self.waiting_for, "ask_more")]

    def person(self, reason: str) -> str:
        self.outcome = f"handed to a person ({reason})"
        return self.lang["person"]

    def again(self) -> str:
        self.lost += 1
        if self.lost >= MAX_LOST:
            return self.person("not understood")
        return f"{self.lang['not_heard']} {self.ask()}"

    def tell(self, answer: str) -> str:
        """An answer, then 'anything else?', so a plain no is a clear reply."""
        self.answer = f"{answer} {self.lang['anything_else']}"
        return self.answer

    def status(self) -> str:
        return self.tell(status_line(self.claim, self.lang, self.code, self.today))

    def complaint(self) -> str:
        return self.lang["complaint"].format(helpline=digit_words(HELPLINE, self.code))

    def will_it_be_paid(self) -> str:
        """'Will I get the money, and when?' A decided claim gets its decision, never 'I can't say'."""
        if self.claim["status"] == "not_approved":
            return self.tell(f"{what_happened(self.claim, self.lang, self.code, self.today)} {self.complaint()}")
        if self.claim["status"] in FINAL:
            return self.status()
        return self.tell(self.lang["no_promise"])

    def corrected(self, digits: str, heard: str) -> bool:
        """'No, the last digit is three': the changed digits must be the ones the caller just said."""
        changed = "".join(new for old, new in zip(self.number, digits) if new != old)
        return len(digits) == NUMBER_LENGTH and bool(changed) and in_order(changed, heard)

    def reply(self, text: str, noted: dict) -> str:
        """Take the caller's words and what Evon noted. Returns the sentence to say."""
        wants, heard = str(noted.get("caller_wants", "other")), heard_digits(text)
        digits = re.sub(r"\D", "", str(noted.get("digits") or ""))
        # Evon can drop or change a digit ("ग्यारह बासठ" noted as 1122). If the caller said exactly as many digits as were
        # asked for, and corrected nothing, their own words are used. The claim number is still read back.
        wanted = {"claim_number": NUMBER_LENGTH, "mobile_digits": CHECK_LENGTH}.get(self.waiting_for)
        if len(heard) == wanted and not said_no(text) and not to_change(text):
            digits = heard
        if asks_person(text) or wants == "person":
            return self.person("asked for one")
        line = self.step(text, wants, digits, heard)
        if line is None:
            return self.again()
        if not is_confused(text):
            self.lost = 0
        return line

    def is_over(self, text: str, wants: str) -> bool:
        if self.waiting_for == "question":
            return is_goodbye(text, wants)
        # Before the status, "नमस्ते" is a hello and "ठीक है, धन्यवाद" is a yes, so it takes a real goodbye.
        if not re.search(r"[^\s|]", left_after(text, plain("नमस्ते|नमस्कार"), FILLER)):
            return False
        return wants == "goodbye" and is_goodbye(text, wants) and "|" in left_after(text, HANG_UP, THANKS, ALL_DONE) \
            and ("|" in left_after(text, HANG_UP) or not said_yes(text))

    def step(self, text: str, wants: str, digits: str, heard: str) -> str | None:
        """The next line, or None if this turn didn't answer the question."""
        if self.is_over(text, wants):
            self.outcome = "answered" if self.claim else "ended by the caller"
            return self.lang["goodbye"]
        if is_confused(text) and not heard:
            self.lost += 1  # counted, so a caller who stays lost gets a person
            if self.lost >= MAX_LOST:
                return self.person("not understood")
            return self.answer if self.waiting_for == "question" else self.ask()
        if wants == "complaint":  # general information, so no check is needed
            if self.claim:
                return self.tell(self.complaint())
            return f"{self.complaint()} {self.ask()}"
        if self.waiting_for == "yes_or_no":
            if self.corrected(digits, heard):
                self.number = digits
                return self.ask()
            if said_no(text) or to_change(text):
                self.waiting_for = "claim_number"
                return self.ask()
            # The caller's own "yes" decides. A yes from the model alone doesn't count.
            if said_yes(text) and wants != "no" and digits in ("", self.number) and "?" not in text and not has_more(text):
                self.waiting_for = "mobile_digits"
                return self.ask()
            return None
        if self.waiting_for == "mobile_digits":
            if len(digits) >= 10 and digits == heard:  # the whole mobile number: its last four are enough
                digits = digits[-CHECK_LENGTH:]
            if len(digits) == NUMBER_LENGTH and in_order(digits, heard):  # "wait, the claim number is ..."
                self.number, self.waiting_for = digits, "yes_or_no"
                return self.ask()
            if (said_no(text) or to_change(text)) and about_claim(text) and not about_mobile(text):
                self.waiting_for = "claim_number"
                return self.ask()
            if len(digits) != CHECK_LENGTH or not in_order(digits, heard):
                return None
            self.claim = self.lookup(self.number, digits)
            if self.claim:
                self.waiting_for = "question"
                return self.status()
            self.failed += 1
            if self.failed >= MAX_FAILED_CHECKS:
                return self.person("details did not match")
            self.waiting_for = "claim_number"
            return self.lang["no_match"]
        if len(digits) == NUMBER_LENGTH and in_order(digits, heard):  # the first claim, or another one
            self.number, self.claim, self.waiting_for = digits, None, "yes_or_no"
            return self.ask()
        if self.claim:
            if wants in ("status", "next_step"):
                return self.status()
            if wants == "when_or_whether":
                return self.will_it_be_paid()
        return None


# ---------------------------------------------------------------------------
# Prisma: one REST request per caller turn, with the language detected for you
# ---------------------------------------------------------------------------
STT_URL = "https://api.vachana.ai/stt/v3"
STT_MODEL = "prisma-v3.0"


def read_wav(path: Path) -> bytes:
    try:
        w = wave.open(str(path), "rb")
    except (wave.Error, EOFError):
        raise ValueError(f"{path.name} is not a WAV file this program can read. Convert it with: "
                         f"ffmpeg -i {path.name} -ac 1 -ar {RATE} new.wav") from None
    with w:
        if (w.getnchannels(), w.getsampwidth(), w.getframerate()) != (1, 2, RATE):
            raise ValueError(f"{path.name} must be a 16-bit mono WAV at {RATE} Hz. Convert it with: "
                             f"ffmpeg -i {path.name} -ac 1 -ar {RATE} new.wav")
        return w.readframes(w.getnframes())


def write_wav(path: Path, pcm: bytes) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(path), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(RATE)
        w.writeframes(pcm)


def seconds(pcm: bytes) -> float:
    return len(pcm) / 2 / RATE


def transcribe(path: Path, key: str) -> tuple[str, str]:
    """One turn, up to 30 s. Returns the words and the language Prisma heard."""
    import requests

    form = {"model": STT_MODEL, "language_code": "indic-auto", "format": "transcribe"}
    for attempt in range(1, TRIES + 1):
        with open(path, "rb") as f:
            try:
                response = requests.post(STT_URL, headers={"X-API-Key-ID": key},
                                         files={"audio_file": (path.name, f, "audio/wav")}, data=form, timeout=60)
                problem = "" if response.status_code == 200 else f"Prisma returned {response.status_code}"
            except requests.RequestException as err:  # a dropped connection: send the turn again
                response, problem = None, f"could not reach Prisma ({err.__class__.__name__})"
        if not problem:
            answer = response.json()
            return (answer.get("transcript") or "").strip(), answer.get("detected_language_code") or ""
        if response is not None and response.status_code != 429 and response.status_code < 500:
            hint = " Check GNANI_API_KEY." if response.status_code in (401, 403) else ""
            raise ValueError(f"Prisma returned {response.status_code}: {response.text[:200]}{hint}")
        if attempt == TRIES:
            raise ValueError(f"{problem[0].upper()}{problem[1:]} on all {TRIES} tries. Try again in a minute.")
        print(f"  Retrying ({attempt} of {TRIES - 1}): {problem}. Waiting {2 * attempt}s.")
        time.sleep(2 * attempt)


def pick_language(detected: str, text: str, lines: dict) -> str:
    """Prisma's language code first, then the letters the words came back in, then the fallback."""
    spoken = detected.split(",")[0].strip()
    if spoken in lines["languages"]:
        return spoken
    if not spoken:
        letters = "hi-IN" if re.search("[\u0900-\u097f]", text) else "en-IN" if re.search("[a-zA-Z]", text) else ""
        if letters in lines["languages"]:
            return letters
    return lines["fallback_language"]


# ---------------------------------------------------------------------------
# Evon: turns one caller sentence into one tool call. It never writes a word the caller hears.
# ---------------------------------------------------------------------------
SYSTEM = (
    "You note what a caller says on an insurance claim status line, in Hindi or English. "
    "Call look_up_claim once for the caller's latest words. Never guess a digit. "
    "digits: only digits the caller said, as 0-9. 'double five' or 'डबल पाँच' is 55. "
    "If the caller corrects the number read back to them, give the whole corrected number. "
    "If they correct themselves, keep the corrected digits. Empty if they said none."
)
TOOL = {"type": "function", "function": {
    "name": "look_up_claim",
    "description": "Note the caller's latest words. The program checks them, looks up the claim and answers.",
    "parameters": {"type": "object", "required": ["caller_wants", "digits"], "properties": {
        "caller_wants": {"type": "string", "enum": ["status", "yes", "no", "next_step", "when_or_whether", "complaint",
                                                    "person", "goodbye", "other"],
                         "description": "status = gives a number or asks for the status; yes or no = says if the number "
                                        "read back is right; when_or_whether = asks "
                                        "when money comes or if the claim will be approved; complaint = how to complain; "
                                        "person = wants a human; goodbye = ends the call"},
        "digits": {"type": "string"}}}}}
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
    return os.getenv("GNANI_API_KEY", "").strip()


def make_llm():
    missing = [k for k in ("LLM_BASE_URL", "LLM_MODEL") if not os.getenv(k, "").strip()]
    if missing:
        raise ValueError(f"Set {', '.join(missing)} in your .env file, or pass --no-llm.")
    import logging

    from openai import OpenAI

    logging.getLogger("httpx").setLevel(logging.WARNING)  # don't log request URLs
    return OpenAI(base_url=os.environ["LLM_BASE_URL"].strip(), api_key=llm_api_key(), max_retries=0, timeout=30)


def ask_evon(llm, usage: dict, call: Call, text: str) -> dict:
    """One request: the question the bot asked and the caller's words. No claim data and no earlier turns."""
    import openai

    asked = {"claim_number": f"for the {NUMBER_LENGTH}-digit claim number",
             "yes_or_no": f"if claim number {call.number} is right",
             "mobile_digits": f"for the last {CHECK_LENGTH} digits of the mobile number",
             "question": "if there is anything else, after telling the claim status"}[call.waiting_for]
    messages = [{"role": "system", "content": SYSTEM},
                {"role": "user", "content": f"The bot asked {asked}.\nCaller: {text}"}]
    for attempt in range(1, EVON_TRIES + 1):
        wait = LAST_EVON[0] + 1.1 - time.monotonic()  # Evon allows about 1 request per second per key
        if wait > 0:
            time.sleep(wait)
        LAST_EVON[0] = time.monotonic()
        try:
            response = llm.chat.completions.create(
                model=os.environ["LLM_MODEL"].strip(), temperature=0, max_tokens=120, **thinking_off(),
                messages=messages, tools=[TOOL], tool_choice="required")
            break
        except (openai.RateLimitError, openai.InternalServerError, openai.APIConnectionError) as err:
            if attempt == EVON_TRIES:
                raise ValueError(f"Evon is busy ({err.__class__.__name__}) on all {EVON_TRIES} tries. "
                                 "Try again in a minute.") from None
            print(f"  Retrying ({attempt} of {EVON_TRIES - 1}): Evon is busy. Waiting {5 * attempt}s.")
            time.sleep(5 * attempt)
        except openai.APIStatusError as err:
            hint = ("" if err.status_code not in (401, 403)
                    else " Your key needs LLM access." if "scope" in str(err).lower()
                    else " The key is wrong or no longer active. Copy a fresh one from https://app.gnani.ai into .env.")
            raise ValueError(f"Evon returned {err.status_code}.{hint}") from None
    usage["calls"] += 1
    usage["input"] += getattr(response.usage, "prompt_tokens", 0) or 0
    usage["output"] += getattr(response.usage, "completion_tokens", 0) or 0
    try:
        noted = json.loads(response.choices[0].message.tool_calls[0].function.arguments)
        return noted if isinstance(noted, dict) else {}
    except (TypeError, IndexError, ValueError):  # no usable tool call: the bot asks the caller again
        return {}


# ---------------------------------------------------------------------------
# Commands
# ---------------------------------------------------------------------------
def turn_file(audio: Path, call: dict, n: int) -> Path:
    return audio / call["id"] / f"turn_{n}.wav"


def cmd_digits(args) -> None:
    digits = heard_digits(args.text)
    print(f"  digits  {digits or '(none)'}")
    print(f"  count   {len(digits)} (a claim number has {NUMBER_LENGTH})")
    if digits:
        for code in MONTHS:
            print(f"  {code}   {digit_words(digits, code)}")


def cmd_make_sample(args) -> None:
    keep_sample(args.out, HERE / "sample_callers", args.force)
    calls = load_json(args.calls)["calls"]
    for call in calls:
        check_voice(call["voice"], call["id"])
        for text in call["turns"]:
            check_tags(text)
    client, billable = TimbreClient(), 0
    for call in calls:
        for n, text in enumerate(call["turns"], start=1):
            client.synthesize(text, voice=call["voice"], language=call["language"], audio_config=AUDIO,
                              output_file=turn_file(args.out, call, n))
            billable += len(text)
            print(f"  {call['id']:<14} turn {n}  {seconds(read_wav(turn_file(args.out, call, n))):4.1f}s  {text}")
    print(f"Saved {sum(len(c['turns']) for c in calls)} caller turns to {args.out}. Billable characters: {billable}")


def save_json(path: Path, value) -> None:
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def keep_earlier(out: Path, names: list[str]) -> None:
    """Copy an earlier run's results to out/earlier_1, earlier_2 ... before this run writes over them."""
    old = [out / name for name in names if (out / name).exists()]
    if not old:
        return
    n = 1
    while (out / f"earlier_{n}").exists():
        n += 1
    folder = out / f"earlier_{n}"
    folder.mkdir()
    for path in old:
        shutil.copy2(path, folder / path.name)
    print(f"Note: {out} already has results. A copy of them is now in {folder}.")


def cmd_answer(args) -> None:
    lines = load_lines(args.lines)
    claims = load_claims(args.claims, lines, args.today)
    calls = load_json(args.calls)["calls"]
    audio: dict[tuple, bytes] = {}
    for call in calls:
        for n in range(1, len(call["turns"]) + 1):
            path = turn_file(args.audio, call, n)
            if not path.exists():
                raise ValueError(f"{path} is missing. Run make-sample first.")
            audio[call["id"], n] = read_wav(path)  # every file is opened before the first paid request
            if not 0.3 <= seconds(audio[call["id"], n]) <= 30:
                raise ValueError(f"{path} is {seconds(audio[call['id'], n]):.1f} s. Each turn must be 0.3 to 30 seconds.")
    replay = {} if args.llm else load_json(args.replay)
    if missing := [] if args.llm else [c["id"] for c in calls if len(replay.get(c["id"], [])) < len(c["turns"])]:
        raise ValueError(f"{args.replay.name} has no saved notes for {', '.join(missing)}.")
    client = TimbreClient()
    llm = make_llm() if args.llm else None

    args.out.mkdir(parents=True, exist_ok=True)
    keep_earlier(args.out, ["calls.json", "turns.json", *(f"{c['id']}.wav" for c in calls)])
    spoken: dict[tuple, bytes] = {}  # the greeting is the same in every call, so it is paid for once
    log, turns, everything = [], {}, b""
    usage, heard_seconds, billable = {"calls": 0, "input": 0, "output": 0}, 0.0, 0
    gap = bytes(int(0.5 * RATE) * 2)

    def say(text: str, code: str) -> bytes:
        nonlocal billable
        check_tags(text)
        if (text, code) not in spoken:
            path = args.out / "clips" / f"{len(spoken) + 1:02d}.wav"
            client.synthesize(text, voice=lines["languages"][code]["voice"], language=code, audio_config=AUDIO,
                              output_file=path)
            spoken[text, code] = read_wav(path)
            billable += len(text)
        return spoken[text, code]

    for sample in calls:
        print(f"Call {sample['id']}:")
        sound, call, entry = b"", None, {"call": sample["id"], "outcome": "", "turns": []}
        log.append(entry)
        turns[sample["id"]] = []
        for code, lang in lines["languages"].items():  # nobody knows the caller's language yet
            sound += say(lang["greeting"], code) + gap
            print(f"  bot     {shown(lang['greeting'])}")
        for n in range(1, len(sample["turns"]) + 1):
            text, detected = transcribe(turn_file(args.audio, sample, n), client.api_key)
            heard_seconds += seconds(audio[sample["id"], n])
            if not args.llm and os.getenv("TIMBRE_DRY_RUN"):  # the pretend Prisma always hears the same sentence
                text, detected = replay[sample["id"]][n - 1]["heard"], replay[sample["id"]][n - 1]["detected"]
            if call is None:  # the language of the first turn is the language of the call
                code = pick_language(detected, text, lines)
                call = Call(claims, lines["languages"][code], code, args.today)
            if not text:
                noted = {}
            elif llm:
                noted = ask_evon(llm, usage, call, text)
            else:
                noted = replay[sample["id"]][n - 1]["noted"]
            line = call.reply(text, noted)
            sound += audio[sample["id"], n] + gap + say(line, call.code) + gap
            turns[sample["id"]].append({"heard": text, "detected": detected, "noted": noted})
            entry["turns"].append({"heard": text, "noted": noted, "said": shown(line)})
            entry["outcome"] = call.outcome or "not finished"
            print(f"  caller  {text or '(nothing heard)'}\n    evon  {json.dumps(noted, ensure_ascii=False)}\n"
                  f"  bot     {shown(line)}", flush=True)
            save_json(args.out / "calls.json", log)  # after every turn, so a stopped run keeps what happened
            save_json(args.out / "turns.json", turns)
            if call.outcome:
                break
        write_wav(args.out / f"{sample['id']}.wav", sound)
        everything += sound + gap * 2
        print(f"  -> {entry['outcome']}, {seconds(sound):.0f} s")
    print(f"Saved {len(calls)} calls to {args.out}. Billable characters: {billable}. "
          f"Prisma audio: {heard_seconds:.1f} s. "
          f"Evon: {usage['calls']} calls, {usage['input']} input and {usage['output']} output tokens.")


def a_date(value: str) -> dt.date:
    try:
        return dt.date.fromisoformat(value)
    except ValueError:
        raise argparse.ArgumentTypeError(f"{value} is not a date like 2026-12-24") from None


def main() -> None:
    for stream in (sys.stdout, sys.stderr):  # Windows can't print Hindi to a file or a pipe without this
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = parser.add_subparsers(dest="command", required=True)
    d = sub.add_parser("digits", help="show the digits the program finds in a sentence (free)")
    d.add_argument("text", help="the sentence, in quotes")
    m = sub.add_parser("make-sample", help="voice the sample callers with Timbre 3")
    m.add_argument("--calls", type=Path, default=HERE / "sample_callers.json")
    m.add_argument("--out", type=Path, default=HERE / "sample_callers")
    m.add_argument("--force", action="store_true", help="replace the sample that comes with this cookbook")
    a = sub.add_parser("answer", help="answer every sample call")
    a.add_argument("--calls", type=Path, default=HERE / "sample_callers.json", help="who calls, and how many turns")
    a.add_argument("--audio", type=Path, default=HERE / "sample_callers",
                   help="folder with CALL_ID/turn_N.wav for every turn")
    a.add_argument("--claims", type=Path, default=HERE / "claims.json")
    a.add_argument("--lines", type=Path, default=HERE / "phone_lines.json")
    a.add_argument("--out", type=Path, default=HERE / "out")
    a.add_argument("--llm", action=argparse.BooleanOptionalAction, default=True,
                   help="--no-llm replays the notes saved in --replay instead of asking Evon (free)")
    a.add_argument("--replay", type=Path, default=HERE / "sample_evon_turns.json")
    a.add_argument("--today", type=a_date, default=dt.date.today(),
                   help="pretend it is another day, such as 2026-12-24 (dates in another year are said with the year)")
    args = parser.parse_args()
    {"digits": cmd_digits, "make-sample": cmd_make_sample, "answer": cmd_answer}[args.command](args)


if __name__ == "__main__":
    run(main)
```

</details>
