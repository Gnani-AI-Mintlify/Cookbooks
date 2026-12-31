# Outbound campaign from a CSV

> **Reading this in VS Code, Notepad or TextEdit?** You're looking at the raw text, full of symbols like `#`, `**`, `|` and `` ``` ``. In **VS Code**, press **Ctrl + Shift + V** (Mac: **Cmd + Shift + V**) to see the formatted page, with real headings, bold text, tables and clickable links. On GitHub the page is formatted automatically.

Turn a spreadsheet of customers into an outbound call campaign: clean the list, take out everyone who asked not to be called, see exactly who is left, then launch, pause and stop it from the terminal.

> **See the result first:** open [sample_call_plan.md](sample_call_plan.md). It is the list you check before any call: 4 of the 16 sample rows would be called, and 12 are left out, each with a reason.

> **Not tested on the live service.** This program can make real phones ring, so it was only run against a pretend Campaign Manager on one computer, written from [Gnani's documentation](https://docs.gnani.ai/getting-started-campaign-manager-api). No real list was uploaded and no real call was made. See [What was tested, and what wasn't](#what-was-tested-and-what-wasnt).

> **Based on RBI's and TRAI's own pages, as of 24 December 2026.** The calling rules in this guide are general information, not legal advice. Rules change, so check the latest official guidelines before you use this with real people. See [The calling rules in India](#the-calling-rules-in-india).

| | |
|---|---|
| **Time needed** | About 20 minutes for the practice campaign |
| **Difficulty** | Intermediate. No coding, but you check a call list with care |
| **Language of the sample** | English settings and names. The spoken language belongs to your Gnani agent, which you set up in the Gnani app |
| **What else you need** | Nothing for the practice campaign. For real calls: a Campaign Manager key, a tested voice agent, a calling number, and a qualified person who has checked the calling rules |

## Contents

1. [Pause or stop the calls now](#pause-or-stop-the-calls-now)
2. [What this does, in plain words](#what-this-does-in-plain-words)
3. [What was tested, and what wasn't](#what-was-tested-and-what-wasnt)
4. [What's in this folder](#whats-in-this-folder)
5. [Before you start (one time only)](#before-you-start-one-time-only)
6. [How to copy the commands in this guide](#how-to-copy-the-commands-in-this-guide)
7. [Run it, step by step](#run-it-step-by-step)
8. [The calling rules in India](#the-calling-rules-in-india)
9. [Make it your own](#make-it-your-own)
10. [Go live](#go-live)
11. [If something goes wrong](#if-something-goes-wrong)
12. [How it works, in one picture](#how-it-works-in-one-picture)
13. [For developers: how the code works](#for-developers-how-the-code-works)
14. [Privacy](#privacy)
15. [Next steps](#next-steps)

## Pause or stop the calls now

Type this in a terminal in this folder, with `(.venv)` at the start of the line ([Step 1b](#step-1-make-a-private-python-space)).

**Pause.** You can carry on later:

**Windows:**

```powershell
python run_campaign.py pause
```

**Mac:**

```bash
python3 run_campaign.py pause
```

**Stop for good.** This also works before the first call, when pause doesn't:

**Windows:**

```powershell
python run_campaign.py stop --yes
```

**Mac:**

```bash
python3 run_campaign.py stop --yes
```

**You should see** `The campaign is paused.` or `The campaign is stopped.` Anything else means calls may still be going out. If you used `--out` when you launched, add the same `--out` here. `launch` prints the exact pause command for you.

**If a command fails:** open the Gnani app, go to **Deploy > Campaigns** and pause it there, or phone your Gnani contact.

## What this does, in plain words

Kesar Setu Finance, a made-up lender in Nagpur, wants a voice agent to remind customers about a late instalment (EMI). It has a list of customers in Excel. Some have asked not to be called, some never agreed to calls, one is grieving, and some numbers are wrong. A call to any of them does harm.

An **outbound campaign** is a set of phone calls made by a voice agent to a list of people. Gnani's **Campaign Manager** makes the calls. This program prepares the list, and uses Gnani's **outbound voice campaign API** (a way for programs to talk to the Campaign Manager) to set up, launch and pause the campaign.

**You give it three small files:**

| File | What's in it | Example |
|---|---|---|
| [contacts.csv](contacts.csv) | The customers, one per line. A CSV is a simple spreadsheet that Excel can open. | `LN-1001`, Asha Verma, ₹4,250 due, agreed to calls on 12 April 2025 |
| [dnd.csv](dnd.csv) | Your **do-not-call list** (DND means "do not disturb"): numbers you must never call. | `0000000103`, "Asked not to be called" |
| [campaign.json](campaign.json) | The settings: which agent, which day, which hours. | `"call_from": "10:00"` |

**What happens, in order:**

| Command | What it does | Can a phone ring? |
|---|---|---|
| `check` | Cleans the list on your computer and shows who would be called, and who is left out and why. | No |
| `create` | Uploads the do-not-call list, then the cleaned contacts, and makes a draft campaign with the do-not-call list attached. | No |
| `launch` | Checks everything again and shows the final list. | No |
| `launch --really-call` | The same, then asks you to type `CALL 4 PEOPLE`. | **Yes**, from the start time in your settings |
| `pause`, `resume`, `stop` | Holds, continues or ends the campaign. | `resume --really-call` only |

**One "no" covers the whole customer.** If any row for a customer says no, is on hold, or is on the do-not-call list, none of their rows is called. Rows belong to the same customer when they share a `customer_ref` or a phone number. Capitals and spaces don't matter: `LN-1015` and `ln-1015 ` are the same. **Each customer gets at most one call per campaign**, plus one retry if you allow it.

**The amount is uploaded exactly as in your file,** because the agent may say it aloud. The program reads the finished upload back and compares every row with your file before it sends anything.

**The do-not-call list works twice.** The program removes those numbers before anything leaves your computer. It also attaches the list to the campaign, so the Campaign Manager can block them too. If that list fails, loses a number or isn't attached, **the launch is refused**.

**You get:**

| You get | What it is |
|---|---|
| `call_plan.md` | Who would be called, who is left out and why, in a form you can show to your manager. |
| `left_out.csv` | The people left out, as a spreadsheet, so you can fix mistakes. |
| `campaign_state.json` | The campaign's id. `pause` and `stop` need it, so keep it. |

## What was tested, and what wasn't

| Tested | How |
|---|---|
| Cleaning the list, the call plan, every refusal to launch, launch, pause, resume and stop | 79 checks against [dry_run.py](dry_run.py), a pretend Campaign Manager written from the documentation. Run them yourself: `python dry_run.py selftest` |

**Not tested: the live Campaign Manager.** One harmless request, to list campaigns, was sent with an ordinary Gnani speech key. The answer was `401` (key refused). Campaign Manager keys are set up separately by Gnani. So these points come **only from the documentation**:

- That the real service accepts these uploads and settings, and answers the way the pages show.
- That it blocks numbers on an attached do-not-call list.
- That `pause` stops new calls, and how fast. The pages don't say what happens to a call that is already in progress.
- That dialling ends exactly at your end time. The pages don't spell this out.

**The documentation doesn't say how phone numbers must be written in an uploaded list.** The sample uses `+91` and 10 digits. **Ask Gnani before your first campaign.** If the format is wrong, the do-not-call list might not match.

So make your first live campaign a test with one or two of your own colleagues' phones. See [Go live](#go-live).

## What's in this folder

| File | What it is | Do you need to change it? |
|---|---|---|
| [run_campaign.py](run_campaign.py) | **The program itself.** You run this. | No |
| [dry_run.py](dry_run.py) | **The tester.** Runs the program against a pretend Campaign Manager on your own computer. No phone can ring. | No |
| [contacts.csv](contacts.csv) | **The customers:** 16 made-up rows, most with a problem the program must catch. | **Yes**, to use your own ([how](#write-your-own-contacts)) |
| [dnd.csv](dnd.csv) | **The do-not-call list:** 3 made-up numbers. | **Yes**, to use your own ([how](#write-your-own-do-not-call-list)) |
| [campaign.json](campaign.json) | **The settings:** agent, day, hours and limits. | **Yes**, for real calls ([how](#change-the-settings)) |
| [sample_call_plan.md](sample_call_plan.md) | The call plan for the sample files, so you know what to expect. | No |
| [.env.example](.env.example) | **A template for your private Campaign Manager key.** You copy it to a file called `.env`. | Only for real calls ([how](#2-add-your-campaign-manager-key)) |
| [requirements.txt](requirements.txt) | The list of Python add-ons this program needs. | No |
| `out/` | Appears after your first run. The call plan and the campaign's id are saved here. | No |
| `.venv/` | Appears after [Step 1](#step-1-make-a-private-python-space). Python's private copy of the add-ons. | No |

**Every phone number in the sample starts with `00000`.** No Indian mobile number does, so they can't reach anyone, and the program refuses them on the real service.

**Everything you need for the practice campaign is in this folder.** You don't need any other folder or download besides Python and the add-ons from [Step 2](#step-2-install-the-add-ons).

## Before you start (one time only)

You need two things. If you have already done this for another cookbook, skip to [How to copy the commands](#how-to-copy-the-commands-in-this-guide). You don't need a key for the practice campaign.

### 1. Python 3.10 or newer

Python is the language this program is written in.

- **Windows:** download it from [python.org/downloads](https://www.python.org/downloads/). When the installer opens, **tick "Add python.exe to PATH"** at the bottom before you click **Install**.
- **Mac:** download it from [python.org/downloads](https://www.python.org/downloads/) and run the installer.

### 2. A terminal open in this folder

A **terminal** is a window where you type commands.

- **Windows:** open this folder (`070-csv-call-campaign`) in File Explorer. Click the address bar at the top, type `powershell` and press **Enter**. A blue or black window opens, already inside this folder.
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

These steps run a **practice campaign**. Every command starts with `dry_run.py`, which means: use the pretend Campaign Manager. Nothing leaves your computer and no phone rings.

All steps happen in **the same terminal window** you opened in [Before you start](#2-a-terminal-open-in-this-folder).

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

**Windows:** PowerShell blocks this command by default, so first run **one** of these two. If you already chose Option B, skip this part.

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

> **Important:** every time you open a **new** terminal to use this cookbook, run **1b** again (on Windows, with Option A first, unless you chose Option B). You don't need to repeat 1a.
>
> **Windows:** if you still see "running scripts is disabled on this system", see [If something goes wrong](#if-something-goes-wrong).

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

### Step 3: Check the list

**Windows:**

```powershell
python dry_run.py run_campaign.py check --out out/test
```

**Mac:**

```bash
python3 dry_run.py run_campaign.py check --out out/test
```

**You should see** who would be called and who would not (your date will be tomorrow's):

```text
Will be called (4):
  LN-1001   Asha Verma       +91 00000 00101  ₹4,250 due
  LN-1002   Bharat Nair      +91 00000 00102  ₹1,800 due
  LN-1009   Harish Gowda     +91 00000 00109  ₹3,650 due
  LN-1013   Latha Menon      +91 00000 00113  ₹1,25,430.50 due
Left out (12):
  LN-1003   Chitra Rao       on the do-not-call list
  LN-1004   Dev Malhotra     phone number is not a 10-digit Indian mobile number
  LN-1005   Esha Kulkarni    no consent recorded
  LN-1006   Farhan Ali       consent has no valid date or source
  LN-1007   Gita Das         on hold: Family bereavement
  LN-1008   Asha Verma       same number as LN-1001
  LN-1010   Indu Pillai      nothing is due
  LN-1011   Jatin Shah       two customers share this number
  LN-1012   Kiran Shah       two customers share this number
  LN-1014   Mohan Sethi      on the do-not-call list
  LN-1015   Nisha Pawar      another row for this customer or number can't be called
  ln-1015   Nisha Pawar      no consent recorded
Calls: Fri 25 Dec 2026, 10:00 to 18:00, Indian time.
Saved call_plan.md and left_out.csv to out\test.
Nothing was uploaded and nobody was called.
[dry run] Pretend service: 0 request(s). Nothing left this computer and no phone rang.
```

(On a Mac the folder is shown as `out/test`.) **Read both lists.** This is the most important step: look for people who shouldn't be called, and for people left out because of a typing mistake.

| Reason | Why the program leaves them out |
|---|---|
| on the do-not-call list | They said no. |
| no consent recorded, or no valid date or source | You can't show that they agreed. |
| on hold | Someone wrote a reason in the `hold` column, such as a bereavement or a complaint. |
| two customers share this number | The wrong person could hear about someone else's debt. |
| another row for this customer or number can't be called | A "no", a hold or a do-not-call match on one row counts for all of that customer's rows. |
| same number as LN-1001, or one call per customer | One customer should not get two calls. The first row in the file is used. |
| two names have this customer_ref | The program can't tell who the row is about. |
| phone number is not a 10-digit Indian mobile number | It is too short, foreign, a landline, or damaged by Excel. |
| nothing is due | The amount is zero. |
| amount_due is not a clear amount in rupees | It is empty, below zero, has more than two decimals, or isn't a plain number. |
| customer_ref or customer_name is empty | The row is not complete. |

### Step 4: Make a draft campaign

**Windows:**

```powershell
python dry_run.py run_campaign.py create --out out/test
```

**Mac:**

```bash
python3 dry_run.py run_campaign.py create --out out/test
```

**You should see** the same list again, then:

```text
...
Do-not-call list ready: 3 numbers, none rejected.
Contact list ready: 4 people.
Do-not-call list attached. Draft campaign made: c1dffbcd-8eb2-4623-958c-a657cdc100c0
Nobody has been called. Next, see the final list: python dry_run.py run_campaign.py launch --out "out\test"
[dry run] Pretend service: 14 request(s). Nothing left this computer and no phone rang.
```

Your campaign will have a different id. The do-not-call list goes first. If it fails, no customer's details are sent at all.

### Step 5: Launch it

**Where to type this:** in the same terminal window as Steps 1 to 4. Check the line still starts with `(.venv)`. If you closed the window, open a new terminal in this folder ([how](#2-a-terminal-open-in-this-folder)) and run [Step 1b](#step-1-make-a-private-python-space) first.

**5a. Look at the final list.** Without `--really-call`, `launch` only shows it:

**Windows:**

```powershell
python dry_run.py run_campaign.py launch --out out/test
```

**Mac:**

```bash
python3 dry_run.py run_campaign.py launch --out out/test
```

**You should see** the list, then:

```text
...
Do-not-call list: attached and ready, 3 numbers.
Nobody has been called. To launch, run the same command with --really-call at the end.
[dry run] Pretend service: 2 request(s). Nothing left this computer and no phone rang.
```

**5b. Launch.** This is still practice, so no phone rings:

**Windows:**

```powershell
python dry_run.py run_campaign.py launch --really-call --out out/test
```

**Mac:**

```bash
python3 dry_run.py run_campaign.py launch --really-call --out out/test
```

When it asks, type `CALL 4 PEOPLE` in capitals and press **Enter**. Anything else cancels. **You should see:**

```text
...
To launch, type CALL 4 PEOPLE and press Enter: CALL 4 PEOPLE
The campaign is now scheduled.
TO PAUSE ONCE IT IS CALLING:  python dry_run.py run_campaign.py pause --out "out\test"
To cancel it for good:        python dry_run.py run_campaign.py stop --out "out\test"
[dry run] Pretend service: 5 request(s). Nothing left this computer and no phone rang.
```

`scheduled` means the calls begin at the start time, by themselves. You don't need to keep the terminal open.

### Step 6: Practise the pause

Practise this before you need it. The pretend campaign starts tomorrow, so first move the pretend clock forward:

**Windows:**

```powershell
python dry_run.py skip-to-start --out out/test
```

**Mac:**

```bash
python3 dry_run.py skip-to-start --out out/test
```

**You should see** `[dry run] The pretend clock now says ...`. Now pause:

**Windows:**

```powershell
python dry_run.py run_campaign.py pause --out out/test
```

**Mac:**

```bash
python3 dry_run.py run_campaign.py pause --out out/test
```

**You should see:**

```text
The campaign is paused. A call already in progress may still finish.
[dry run] Pretend service: 1 request(s). Nothing left this computer and no phone rang.
```

To check, ask for the status:

**Windows:**

```powershell
python dry_run.py run_campaign.py status --out out/test
```

**Mac:**

```bash
python3 dry_run.py run_campaign.py status --out out/test
```

**You should see:**

```text
EMI reminder 20261224-152047: paused, not calling right now.
  Starts             Fri 25 Dec 2026, 10:00
  Ends               Fri 25 Dec 2026, 18:00
  People             4
  Do-not-call lists  1 attached
[dry run] Pretend service: 1 request(s). Nothing left this computer and no phone rang.
```

Then try `resume --really-call`, which asks for the same confirmation as `launch`, and `stop`, which ends the campaign for good.

> **Pause works only after the calls have started.** Before the start time, the API can't pause a campaign, and the program tells you to use `stop`.

### Step 7: See it refuse a bad do-not-call list

This makes the pretend service reject the do-not-call list:

**Windows:**

```powershell
python dry_run.py --break dnd-fails run_campaign.py create --out out/test_bad
```

**Mac:**

```bash
python3 dry_run.py --break dnd-fails run_campaign.py create --out out/test_bad
```

**You should see** the list of people, then:

```text
...
Error: The do-not-call list is 'failed', not 'ready'. The campaign can't be launched. Run create --again to upload it again.
[dry run] Pretend service: 4 request(s). Nothing left this computer and no phone rang.
```

Now try to launch it anyway:

**Windows:**

```powershell
python dry_run.py run_campaign.py launch --really-call --out out/test_bad
```

**Mac:**

```bash
python3 dry_run.py run_campaign.py launch --really-call --out out/test_bad
```

**You should see** `Error: There is no finished draft in out\test_bad. Run create first.` There is nothing to launch, so nobody can be called.

### Step 8: Look at the files

Open the `out` folder inside this folder, then the `test` folder. You'll find:

| File | What it is | How to open it |
|---|---|---|
| `call_plan.md` | **Start here.** Who would be called, and who is left out and why. | Any text editor. It looks best in VS Code (press **Ctrl + Shift + V**, or **Cmd + Shift + V** on a Mac, to see it formatted). |
| `left_out.csv` | The people left out. | Double-click to open it in Excel or Numbers. |
| `campaign_state.json` | The campaign's id. **Don't delete it while a campaign is running.** | You don't need to open it. |
| `standin.json` | The pretend service's memory. Only practice runs make it. | You don't need to open it. |

## The calling rules in India

> **Based on RBI's and TRAI's own pages, as of 24 December 2026.** This is general information, not legal advice. Rules change, so check the latest official guidelines before you use this with real people. Your compliance officer or lawyer can tell you which ones apply to you.

Each row is from the official page it links to:

| Topic | What the official page says | Source |
|---|---|---|
| **Calling hours** | Banks and finance companies (NBFCs) must not call borrowers about overdue loans before 8:00 a.m. or after 7:00 p.m. Persistent, threatening and anonymous calls are not allowed either. | RBI directions for [NBFCs](https://www.rbi.org.in/scripts/BS_ViewMasDirections.aspx?id=12942) (paragraph 100) and [commercial banks](https://www.rbi.org.in/Scripts/BS_ViewMasDirections.aspx?id=13140) (paragraph 445) |
| **Microfinance loans** | Shorter hours: not before 9:00 a.m. or after 6:00 p.m. These paragraphs are deleted on 1 January 2027, when the new rules in the next row start. | The same directions (paragraph 91 for NBFCs, 410 for banks) |
| **New from 1 January 2027** | Contact only between 08:00 and 19:00, unless the borrower asked for another time. Respect a request to avoid certain times. Avoid occasions such as a bereavement, a medical emergency or a wedding. Don't call too often. Note the time and number of calls, record them, keep the recordings for six months and tell the borrower. | RBI amendments of 6 August 2026 for [NBFCs](https://www.rbi.org.in/scripts/NotificationUser.aspx?Id=13672&Mode=0) and [commercial banks](https://www.rbi.org.in/scripts/NotificationUser.aspx?Id=13665&Mode=0) |
| **The number you call from** | Lenders regulated by RBI must make service and transactional calls from numbers in the **1600 series**, even when the customer has agreed to calls. The last dates were 1 January 2026 for commercial banks, 1 February for large NBFCs, payments banks and small finance banks, and 1 March for the rest. | [TRAI direction, 19 November 2025](https://www.trai.gov.in/sites/default/files/2025-11/Direction_19112025_0.pdf) |
| **Automated calls** | Calls made by software, including artificial voices, are "A2P" calls. The sender must declare them, and the numbers used, to its telecom company in advance. Undeclared calls are treated as spam. | [TRAI Third Amendment, 18 September 2026](https://www.trai.gov.in/sites/default/files/2026-09/Regulation_18092026.pdf) (regulation 4) |
| **Consent** | A service call to your **own customer** about a product they have doesn't need "explicit consent", if it promotes nothing. Adding any promotion makes it a promotional call. Where explicit consent is needed, it must be in the telecom Consent Register. | The same amendment, and the [Second Amendment, 12 February 2025](https://trai.gov.in/sites/default/files/2025-02/Regulation_12022025.pdf) |
| **Do not disturb (DND)** | People can block commercial calls by registering on 1909. The block covers promotional calls, and service calls that need explicit consent. | [TRAI questions and answers](https://www.trai.gov.in/faqcategory/unsolicited-commercial-communicationsucc) and the Second Amendment |

**What the official pages leave open:**

- **Which kind of call a loan reminder is.** The TRAI texts above don't name loan recovery calls. The answer decides which consent and DND rules apply to you.
- **The exact day the A2P rule started.** The text says 60 days after publication in the Gazette. Treat it as already in force.
- **Lenders other than banks and NBFCs.** RBI has separate directions for them. Look up yours.

> **Many web pages still quote RBI's recovery agent circular of 12 August 2022.** RBI now lists it as [withdrawn](https://rbi.org.in/Scripts/NotificationUserWithdrawnCircularDOR.aspx). Use the directions above.

**Ask your qualified person or your telecom company:**

- **Is our consent valid?** This program only checks that your file has a "yes", a date and a source. It can't check that the consent is real or registered. India's data protection law (the DPDP Act 2023) applies too.
- **Who checks the national DND register?** [dnd.csv](dnd.csv) is **your own** list of people who said no. It doesn't replace the national register.
- **What must the agent say?** For example who is calling, that the call is recorded, and how to complain or reach a person.

**How the program's defaults follow these rules:**

| Rule | What the program does |
|---|---|
| Hours | Refuses anything outside 08:00 to 19:00. The sample uses 10:00 to 18:00, which also fits the shorter microfinance hours. |
| Consent | Needs a "yes", a date and a source for **every** person. This is stricter than the service-call rule above, on purpose. |
| People who said no | Needs a do-not-call list for every campaign, and blocks the launch if the list isn't attached. |
| Too many calls | One retry at most in a campaign. It doesn't remember earlier campaigns, so count those yourself. |
| Bereavement and other bad times | Leaves out anyone with a note in the `hold` column. |
| 1600 numbers, A2P declaration, recording | **Not checked.** The program can't see these. You must arrange them. |

**The program can't make a campaign legal by itself.**

## Make it your own

### Write your own contacts

Make a copy of [contacts.csv](contacts.csv), call it `my_contacts.csv`, and open it in Excel, Google Sheets or a text editor. Keep the first line with the column names, and keep every column.

| Column | What it means | Rules |
|---|---|---|
| `customer_ref` | Your customer number | **Needed.** Use the **same one on every row** for a customer. |
| `customer_name` | The customer's name | **Needed.** |
| `phone_number` | An Indian mobile number | **Needed.** With or without `+91`, `91`, `0`, spaces and dashes. |
| `amount_due` | The amount in rupees | **Needed**, and more than 0. Like `4250`, `125430.50` or `₹1,25,430.50`. Two decimals at most. |
| `consent` | Did they agree to these calls? | Must be `yes`. Anything else means no call. |
| `consent_date` | When they agreed | Like `2025-04-12`, `12-04-2025` or `12/04/2025` (day first). Not in the future. |
| `consent_source` | Where they agreed | Like `Loan agreement`. |
| `hold` | A reason not to call right now | Leave empty to allow the call. Any text blocks it. |

- **A customer with two loans?** Only the first row is used, so put the total in one row.
- **Loan numbers instead of customer numbers?** Then one person can have several refs. If the phone numbers differ too, the program can't tell that they are the same person, and a "no" on one loan won't stop a call about the other. Use one number per customer.
- **Extra columns are not used.** The program points them out. If you keep complaints in a column of your own, copy them into `hold`.

> **Excel can ruin phone numbers.** It drops the first 0 and turns long numbers into `9.19E+11`. Before you paste numbers, select the column and set its format to **Text**. When you finish, choose **File > Save As** and pick **CSV UTF-8 (Comma delimited)**.

A blank template, if you use a text editor. **Put double quotes around any text that has a comma in it:**

```text
customer_ref,customer_name,phone_number,amount_due,consent,consent_date,consent_source,hold
YOUR-REF,CUSTOMER NAME,10-DIGIT NUMBER,1500,yes,2025-04-12,Loan agreement,
```

### Write your own do-not-call list

Make a copy of [dnd.csv](dnd.csv) and call it `my_dnd.csv`. It needs one column, `phone_number`. `reason` is for you and is never uploaded.

**One unreadable number stops the program.** Skipping it could mean calling someone who said no. An empty list stops it too.

**Someone says "don't call me" while a campaign is running?** Run `pause`, then `stop`. Add the number to your do-not-call list. **Take out everyone who was already called today**, because a new campaign starts from the first person again. The program doesn't know who was reached, so look that up in the Gnani app. Then run `create --again` and launch the new draft. The program refuses to resume a campaign with an old list.

### Change the settings

Make a copy of [campaign.json](campaign.json), call it `my_campaign.json`, and open it in any text editor (Notepad, TextEdit, VS Code).

| Setting | What it means | Example from the sample |
|---|---|---|
| `name` | The campaign's name, up to 24 characters. The program adds the date and time. | `EMI reminder` |
| `agent_id` | The voice agent that talks to people. The `agents` command lists yours. | `bot-42` |
| `persona_id` | The voice, only if your agent has more than one. | (empty) |
| `calling_number` | The number the calls come from (the API calls it a *trunk*). Ask Gnani for it. | `SAMPLE_TRUNK` |
| `call_day` | `today`, `tomorrow` or a date like `2027-01-15`. One day only. | `tomorrow` |
| `call_from`, `call_until` | Indian time, between `08:00` and `19:00`. The start must be at least 35 minutes away. | `10:00`, `18:00` |
| `max_people` | A safety limit. The program stops if more people would be called. | `10` |
| `phone_style` | How numbers are written in the upload: `+91`, `91` or `plain`. **Confirm it with Gnani.** | `+91` |
| `end_calls_after` | Call outcomes after which this person isn't called again. | `Promise to Pay` |
| `try_again_after` | Call outcomes that allow one more try. `[]` means never. | `No Answer` |
| `try_again_minutes` | How long to wait before that try. 15 or more. | `120` |
| `rules_checked_by` | The qualified person who checked the rules, and when. | `SAMPLE - nobody yet` |

**Keep the punctuation exactly like the example:** double quotes around words, none around `10` and `120`, and a comma after every line except the last one.

### Check your files first

**Windows:**

```powershell
python run_campaign.py check --contacts my_contacts.csv --dnd my_dnd.csv --settings my_campaign.json
```

**Mac:**

```bash
python3 run_campaign.py check --contacts my_contacts.csv --dnd my_dnd.csv --settings my_campaign.json
```

`check` works on your computer only. It needs no key and sends nothing.

### Tips for a careful campaign

- **Start with a few people.** Listen to the calls before you raise `max_people`.
- **Be there when it starts.** Keep the pause command ready in an open terminal.
- **Don't call the same people twice.** The program doesn't remember earlier campaigns. Take out the people you have already reached.
- **Update the do-not-call list last,** just before `create`, so it includes today's requests.
- **Put people on hold early.** A complaint, an illness or a dispute is a reason for a person to call, not a machine.

## Go live

**This makes real phones ring.** It was not tested on the live service ([details](#what-was-tested-and-what-wasnt)), so go slowly.

### 1. Get what you need

- [ ] A **Campaign Manager key** from Gnani, with the permissions `campaigns`, `contact_lists` and `suppression_lists`. It belongs to a user who is an `org_admin`.
- [ ] A **voice agent** that you built and tested in the Gnani app. It should say who is calling, use the customer's details only after it knows it has the right person, and accept "don't call me again".
- [ ] A **calling number** that is allowed for this kind of call.
- [ ] Gnani's answer on the **phone number format**, and on what happens to calls in progress when you pause.
- [ ] A **qualified person's** check of [the calling rules](#the-calling-rules-in-india), with their name in `rules_checked_by`.

### 2. Add your Campaign Manager key

This is a password that lets the program make calls in your company's name. It is **not** the `vach_` key from the other cookbooks.

**Make your own copy of the key template:**

**Windows:**

```powershell
copy .env.example .env
```

**Mac:**

```bash
cp .env.example .env
```

**Open it in a text editor:**

**Windows:**

```powershell
notepad .env
```

**Mac:**

```bash
open -e .env
```

**Paste your key** right after `GNANI_CAMPAIGN_KEY=`. No quotes and no spaces. **Save the file and close the editor.**

> **Mac:** files that start with a dot are hidden. Press **Cmd + Shift + .** in Finder to see them.

### 3. Find your agent

**Windows:**

```powershell
python run_campaign.py agents
```

**Mac:**

```bash
python3 run_campaign.py agents
```

This only reads. **You should see** each agent's id, its voices if it has more than one, and its call outcomes. With the pretend service it looks like this:

```text
bot-42  Collections Bot
  outcomes: Promise to Pay, Already Paid, Do Not Call, No Answer, Call Back Later
```

Copy the id and the outcomes you need into `my_campaign.json`, exactly as written.

### 4. Test with your own phones

Make a contacts file with one or two colleagues who agreed to be called. Put another colleague's number in the do-not-call list. Then run these one at a time:

**Windows:**

```powershell
python run_campaign.py create --contacts my_contacts.csv --dnd my_dnd.csv --settings my_campaign.json
```

**Mac:**

```bash
python3 run_campaign.py create --contacts my_contacts.csv --dnd my_dnd.csv --settings my_campaign.json
```

**Windows:**

```powershell
python run_campaign.py launch --really-call --contacts my_contacts.csv --dnd my_dnd.csv --settings my_campaign.json
```

**Mac:**

```bash
python3 run_campaign.py launch --really-call --contacts my_contacts.csv --dnd my_dnd.csv --settings my_campaign.json
```

Before you type the confirmation, open **Deploy > Campaigns** in the Gnani app and check that the draft shows the right people, hours, number and do-not-call list.

When the calls start, listen to one, then [pause](#pause-or-stop-the-calls-now) and check that no new call comes.

> **This doesn't fully test the attached list.** The program removes do-not-call numbers before the upload, so the Campaign Manager never sees them among the contacts. To test its own blocking, set up a small campaign in the Gnani app with a colleague's number in both lists.

### 5. Your first real list

Use a new `--out` folder for each campaign, so an older campaign's id is never lost. Add the same `--out` to every command, `pause` included. Start with 10 people or fewer.

## If something goes wrong

**Calls going out that shouldn't? [Pause first](#pause-or-stop-the-calls-now), then read this table.**

| You see | What it means | How to fix it |
|---|---|---|
| `running scripts is disabled on this system` (Windows) | Windows blocks the activate command by default. | Run Option A or Option B from [Step 1b](#step-1-make-a-private-python-space), then run `.venv\Scripts\activate` again. If it is still blocked, your company may control this setting: type `cmd`, press **Enter**, and run `.venv\Scripts\activate` there. |
| `python is not recognized` or the Microsoft Store opens (Windows) | Python isn't installed, or "Add python.exe to PATH" wasn't ticked. | Run the Python installer again, choose **Modify**, and tick **Add Python to environment variables**. Then close and reopen the terminal. |
| `command not found: python` (Mac) | A Mac calls it `python3`. | Use the **Mac** boxes in this guide, which all say `python3`. |
| `No module named 'dotenv'` or `No module named 'requests'` | The add-ons aren't installed, or `(.venv)` isn't active. | Run [Step 1b](#step-1-make-a-private-python-space), then [Step 2](#step-2-install-the-add-ons) again. |
| **While calls may be going out** | | |
| `Error: NOT PAUSED ...` or `NOT STOPPED ...` | The service refused. The rest of the line says why. | Run it again, or use **Deploy > Campaigns** in the Gnani app. |
| `Error: ... THE CAMPAIGN MAY STILL BE CALLING. ...` | No clear answer came back. | Run it again at once, or use the Gnani app. |
| `Error: ... THE CAMPAIGN MAY BE RUNNING. ...` | The launch got no clear answer. | Run `status`. If it says `scheduled`, run `stop`. If it says `ongoing`, run `pause`. |
| `Error: The campaign has not started yet, and the API can only pause a running one. ...` | It is before the start time. | Run `stop` to cancel it for good. |
| `Error: No campaign is saved in ...` | The program doesn't know which campaign you mean. | Add the `--out` folder you launched with, or `--id` and the id from the Gnani app. |
| `Error: Not stopped. To halt calls for now, run pause.` | You typed something other than `STOP`. | Run it again and type `STOP`, or use `stop --yes`. |
| **Your files** | | |
| `Error: File not found: ...` | The file name is misspelled, or the file is in another folder. | Check the name. Windows can hide the ending, so `my_dnd.csv` may really be `my_dnd.csv.csv`. |
| `Error: my_contacts.csv is not saved as UTF-8. ...` | Excel saved a plain "CSV". | Save it again as **CSV UTF-8**. |
| `Error: my_contacts.csv has semicolons or tabs between its columns, ...` | Excel uses semicolons on some computers. | Save it as **CSV UTF-8 (Comma delimited)**. If that doesn't help, open it in Google Sheets and choose **File > Download > Comma-separated values**. |
| `Error: ... a double quote is missing ...` or `... a cell runs over more than one line. ...` | One missing quote can hide the rows below it, and one of them could be a person who said no. | Look at that line and the ones above it. |
| `Error: ... has two columns called '...'. ...` | The program can't know which one is right. | Keep one. |
| `NOTE: the column '...' in your contacts is not used. ...` | The program ignores that column. | If it holds reasons not to call, copy them into `hold`. |
| `Error: Line 5 of your contacts would be uploaded wrongly, ...` | The last check of the upload found a difference. | Nothing was sent. Look at that row, and report it as a fault in this cookbook. |
| `Error: my_contacts.csv needs a column called 'customer_name'. ...` | A column name is missing or misspelled. | Copy the first line from [contacts.csv](contacts.csv). |
| `Error: my_contacts.csv, line 5: this row has a different number of columns ...` | A name or a source has a comma in it, or a column is missing. | Put double quotes around the text. Excel does this by itself. |
| `Error: my_dnd.csv, line 5: '12345' is not a 10-digit Indian mobile number. ...` | A do-not-call number can't be read. | Correct it. Don't just delete it: find out who it was. |
| `Error: my_dnd.csv has no numbers. ...` | The do-not-call list is empty. | Add your opt-outs. If there are none yet, put one of your office numbers in it. |
| `Error: Nobody in my_contacts.csv can be called (...)` | Every row was left out, for the reasons in brackets. | Fix the rows, if they really may be called. |
| `Error: 40 people would be called, but max_people in ... is 10. ...` | The list is longer than your safety limit. | Check the list. Raise `max_people` only if you mean it. |
| `Error: my_campaign.json has a punctuation mistake: ...` | A comma or quote is missing near that line. | Compare it with [campaign.json](campaign.json). |
| `Error: my_campaign.json has a setting the program doesn't know: ...` | A setting's name is misspelled. | Compare it with [campaign.json](campaign.json). |
| `Error: my_campaign.json needs a '...' in double quotes.` or `'...' ... must be ...` | A setting is missing or has the wrong form. | See [Change the settings](#change-the-settings). |
| `Error: The name in my_campaign.json can have up to 24 characters. ...` or `my_campaign.json needs at least one outcome in 'end_calls_after' ...` | The name is too long, or an outcome is missing or listed twice. | See [Change the settings](#change-the-settings). |
| `Error: Calling hours 10:00 to 20:30 are not allowed. ...` | The hours go outside 08:00 to 19:00. | Choose hours inside that window. |
| `Error: The calls would start at ..., which is past or too soon. ...` | The API needs 30 minutes' notice, and the program adds 5. | Change `call_day` or `call_from`. |
| `Error: call_day '...' is not a day. ...` | The day can't be read. | Use `today`, `tomorrow` or a date like `2027-01-15`. |
| **Before the launch** | | |
| `Error: The do-not-call list is 'failed', not 'ready'. ...`, `... was not fully accepted ...` or `... is not attached ...` | The do-not-call list isn't fully in place, so the launch is refused. | Run `create --again`. If it repeats, ask Gnani. |
| `Error: The contact list is 'failed', not 'ready'. ...` | The contacts could not be processed. | Run `create --again`. |
| `Error: There is no finished draft in ...` | `create` didn't finish, or you used another `--out`. | Run `create`, with the same `--out`. |
| `Error: Your contacts, do-not-call list or settings have changed since the upload, ...` | The draft no longer matches your files. | Run `create --again`. For a paused campaign, `stop` it first. |
| `Error: The start, ..., is less than 30 minutes away or past. ...` or `The calling window ended at ...` | The draft is too old. | Run `create --again`. |
| `Error: The campaign has a different contact list ...`, `... different agent or calling number ...`, `... says it has 9 people ...` or `The campaign's startDate is ...` | The campaign was changed somewhere else, or the service stored something different. | Look at it in the Gnani app, then run `create --again`. |
| `Error: The campaign is '...', and this needs 'draft'.` (or `'paused'`) | It was already launched, stopped or finished. | Run `status`. |
| `Error: This folder already has a campaign (...)` or `The campaign in this folder is ...` | One folder holds one campaign, so its id is never lost. | Use another `--out` folder, or `create --again` for a new draft. |
| `Error: The text did not match, so nobody was called.` | The confirmation was typed differently. | Run it again and type the line exactly, in capitals. |
| `Error: These are the made-up sample contacts. ...` | You left out `dry_run.py`, or `--contacts`. | For practice, start with `dry_run.py`. For real calls, use your own file. |
| `Error: Before a real campaign, a qualified person must check ...` | `rules_checked_by` still says SAMPLE. | Have the rules checked first. Then put that person's name there. |
| `Error: A person has to type the confirmation, ...` | The launch was started by a script or a schedule. | Run it yourself in a terminal. |
| **The key and the service** | | |
| `Error: Set GNANI_CAMPAIGN_KEY in your environment or in a .env file.` | The program can't find your key. | Check there is a file named exactly `.env` in this folder. See [Add your key](#2-add-your-campaign-manager-key). |
| `Error: GNANI_CAMPAIGN_KEY has spaces or unusual characters in it. ...` | The key was pasted with something extra. | Paste it again. |
| `Error: The Campaign Manager refused the key (401). ...` | The key is wrong, or isn't a Campaign Manager key. | Ask your Gnani contact for one. |
| `Error: The key is not allowed to do this (403) ...` | The key lacks a permission. | Ask for the three permissions in the message. |
| `Error: No agent has the id '...'`, `Agent '...' has more than one voice ...` or `The agent has no call outcome '...'` | A setting doesn't match your agent. | Run `agents` and copy the names exactly. |
| `Error: The Campaign Manager returned 409: ...` (or another number) | The service refused the request. The rest of the line says why. | Fix what it names. For 409 (already exists), run `create --again`. |
| `Error: The Campaign Manager gave no clear answer: ...` | The service or your internet is down. During `create`, nobody is called. | Check your connection and run it again. |
| `Error: The Campaign Manager's answer could not be read.` or `Missing field '...' ...` | The service answered in a way the documentation doesn't show. | Look at the campaign in the Gnani app before you do anything else, then ask Gnani. |
| `Error: CAMPAIGN_API_URL can only be ...` | That setting points somewhere else. | Remove the `CAMPAIGN_API_URL` line from your `.env` file. |
| `Retrying (1 of 3): ... Trying again in 2s.` | The service was busy. | Nothing. The program tries again by itself. |
| `.env.txt` instead of `.env` (Windows) | Notepad added `.txt` when saving. | Run `ren .env.txt .env` in the terminal. |

## How it works, in one picture

```mermaid
flowchart LR
  A[contacts.csv<br/>dnd.csv<br/>campaign.json] --> B[Check and clean<br/>on your computer]
  B --> C[You read<br/>the call plan]
  C --> D[Upload the<br/>do-not-call list]
  D --> E[Upload the<br/>cleaned contacts]
  E --> F[Draft campaign,<br/>list attached]
  F --> G[Check again, and<br/>you type the phrase]
  G --> H[Calls go out]
  H --> I[Pause or stop]
```

Reading it left to right:

1. **Your three files** are the customers, the people who said no, and the settings.
2. **Check and clean on your computer** leaves out everyone who must not be called, before anything is sent.
3. **You read the call plan** and look for mistakes.
4. **Upload the do-not-call list** comes first. If one number is rejected, everything stops here.
5. **Upload the cleaned contacts** sends only the people in the plan.
6. **Draft campaign, list attached** calls nobody.
7. **Check again, and you type the phrase** asks the service what it really has, and compares it with your plan.
8. **Calls go out** from the start time to the end time on that one day.
9. **Pause or stop** works from any terminal in this folder.

## For developers: how the code works

Everything is in one file, [run_campaign.py](run_campaign.py), with `requests` and no SDK. It follows the [Campaign Manager API guide](https://docs.gnani.ai/getting-started-campaign-manager-api).

| Part of the file | What it does |
|---|---|
| `read_rows()`, `clean_phone()`, `load_settings()`, `load_dnd()` | Read and check the input. Every error names the file and, where it can, the line. |
| `why_not()`, `sort_contacts()` | Decide who can be called. Rows that share a ref or a number form one person, and a "no" on one row blocks them all. |
| `CampaignApi` | The HTTP client: the `x-api-key` header, retries, and one error message from several shapes. |
| `clean_amount()`, `plain_amount()`, `check_contacts_text()` | Exact amounts with `Decimal`, and the comparison of the finished upload with your file. |
| `upload()`, `wait_until_ready()`, `check_dnd_list()` | Send a list, wait for `ready`, and insist that every do-not-call number was accepted. |
| `create()` | Do-not-call list, contacts, draft, attach, verify. Carries on where it stopped if it is run again. |
| `check_campaign()` | Reads the campaign back and compares it with what was uploaded. |
| `start_calls()`, `halt()` | `launch` and `resume`; `pause` and `stop`. |
| [dry_run.py](dry_run.py) (separate file) | A local HTTP server that acts like the Campaign Manager. It blocks every other connection and runs the script unchanged. |

### The requests

| Command | Request |
|---|---|
| `agents` | `GET /v1/agents`, `GET /v1/dispositions?agentId=` |
| `create` | `POST /v1/exclusion-lists`, `POST /v1/contact-lists` (CSV uploads), `GET` on each until `ready`, `POST /v1/campaigns`, `PUT /v1/campaigns/{id}/exclusion-lists/{listId}`, `GET /v1/campaigns/{id}` |
| `launch` | `GET` the campaign and the list twice, then `POST /v1/campaigns/{id}/start` |
| `pause`, `resume`, `stop` | `POST /v1/campaigns/{id}/pause`, `/resume`, `/cancel` |

The address is `https://platform.inya.ai`. The program accepts only that one, or `127.0.0.1` for the tester, and doesn't follow redirects, so the key goes nowhere else.

### Launch only what was checked

`create` saves a fingerprint (a SHA-256 hash) of the cleaned contacts, the do-not-call list and the settings. `launch` works it out again from your files. If anyone opted out in between, or any setting changed, the two differ and the launch is refused. (`tomorrow` stays the day it meant when you ran `create`. `launch` shows that date.) `check_campaign()` then asks the API for the state, the attached list, the contact list, the audience size, the times and, if the answer has them, the agent and calling number. It runs once before the question and once after, because the question may wait for an hour.

### Never repeat a request that might have worked

```python
problem, again = f"no answer ({err.__class__.__name__})", repeat
```

If a connection drops during `POST .../start`, the campaign may be running. So creating and starting are not repeated, except after a 429, which means the request wasn't carried out. The program says `MAY BE RUNNING` and sends you to `status`. Pausing twice is harmless, so `pause` and `stop` are repeated, with short waits.

### One day only

Campaigns can last several days, with separate calling hours. The documentation doesn't show the exact form of those hours, so this program makes one-day campaigns, and `startDate` and `endDate` are the limits. For a second day, make a second campaign.

### Where the documentation is silent or disagrees with itself

Read on 24 December 2026. Check these on your first live run:

| Point | What this program does |
|---|---|
| The phone format in uploaded lists isn't stated. | `phone_style` setting, `+91` by default |
| The path for stopping appears as `/v1/campaigns/{id}/cancel` and, in one table, with `/campaign-manager/platform` before it. | Uses `/v1/campaigns/{id}/cancel`, as on the [stop page](https://docs.gnani.ai/stop-campaign) |
| Errors are shown in several shapes. | `error_text()` reads all of them |
| Stop answers without the `response` wrapper that the others have. | Accepts both |
| The app has types for do-not-call lists (such as DND or Paid). The upload has no field for it. | Leaves it out. Check the type in the app |
| No request lists your calling numbers. | You ask Gnani, or look in the app |
| Attaching a list to a **running** campaign gives no sign when it is finished. | Never does it. Stop, then `create --again` |

### Test the failures

`python dry_run.py selftest` runs all 79 checks in about a minute. To see one failure, use `--break` with one of these names:

| Name | What goes wrong |
|---|---|
| `dnd-fails` | The do-not-call list fails to process |
| `dnd-rejects-one` | One do-not-call number is rejected |
| `dnd-not-attached` | The campaign comes back without the list |
| `busy` | The service answers 429 twice |
| `no-launch-answer` | The launch works, but the answer is lost |
| `no-pause` | Pausing fails |

### Commands and options

| Command | Meaning |
|---|---|
| `check` | Check the files offline and write the call plan |
| `agents` | List agents, voices and call outcomes |
| `create` | Upload both lists and make a draft. `--again` makes a new one from the current files |
| `launch` | Show the final list. `--really-call` asks for the confirmation and starts |
| `pause` | Pause a running campaign |
| `resume` | Show the list. `--really-call` asks for the confirmation and carries on |
| `stop` | End a campaign for good. `--yes` skips the question |
| `status` | Show the state, times, people and attached lists |

| Option | Default | Meaning |
|---|---|---|
| `--contacts` | `contacts.csv` | The customers (`check`, `create`, `launch`, `resume`) |
| `--dnd` | `dnd.csv` | The do-not-call list (same commands) |
| `--settings` | `campaign.json` | The settings (same commands) |
| `--out` | `out` | Where the plan and the campaign's id are saved (all but `agents`) |
| `--id` | from `--out` | Another campaign's id (`pause`, `stop`, `status`) |

Defaults are found next to the script, so it runs from any folder.

## Privacy

That someone has a loan overdue is private. The program uploads only the phone number, name, reference and amount of the people who will be called, plus the bare numbers on your do-not-call list. Consent details, hold reasons and the people left out stay on your computer.

The files in `out/` hold names, numbers and amounts. Keep them on your own systems, share them only with people who need them, and delete them when the law and your policy allow. Never upload them, or your `.env`, to GitHub. All the people and numbers in the sample are made up.

> **Last tested:** 24 Dec 2026 against the pretend Campaign Manager in [dry_run.py](dry_run.py), Python 3.14, on Windows. **The live API was not run.**

## Next steps

Other Gnani cookbooks that go with this one:

- **Post-call QA scorecards**, to score the recorded calls after a campaign
- **Real-time compliance monitor for calls**, for live alerts when a required line is skipped or a banned phrase is said
- **Multilingual call-archive pipeline for banks and call centres**, to keep recorded calls searchable with account numbers and names hidden

<details>
<summary><strong>Full script</strong> (the whole of run_campaign.py, for reading on the web)</summary>

```python run_campaign.py
"""Turn a CSV of contacts into an outbound call campaign with the Gnani Campaign Manager API.

Check the files (offline, nobody is called):
    python3 run_campaign.py check
Upload the contacts and the do-not-call list, and make a draft (nobody is called):
    python3 run_campaign.py create
Start calling, after you type a confirmation:
    python3 run_campaign.py launch --really-call
Pause it, straight away:
    python3 run_campaign.py pause
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import io
import json
import os
import re
import sys
import time
import unicodedata
from datetime import date, datetime, timedelta, timezone
from decimal import Decimal
from pathlib import Path
from urllib.parse import quote, urlparse

import requests
from dotenv import load_dotenv

# Default files live next to this script, so it works from any folder.
HERE = Path(__file__).resolve().parent
for folder in (HERE, HERE.parent):  # .env in this folder, or in the main cookbooks folder
    load_dotenv(folder / ".env")

API = "https://platform.inya.ai"
IST = timezone(timedelta(hours=5, minutes=30))  # India has one time zone and no summer time
# RBI's hours for loan recovery calls, checked on 24 Dec 2026 (sources in the README). Settings can only be narrower.
# Microfinance loans had shorter hours, 09:00 to 18:00, until 31 Dec 2026.
EARLIEST, LATEST = "08:00", "19:00"
NOTICE = timedelta(minutes=30)  # the API refuses a start time closer than this
WAIT_SECONDS = 150  # the API's own upload job gives up after 2 minutes
PHONE_STYLES = {"+91": "+91", "91": "91", "plain": ""}
CONTACT_COLUMNS = ("customer_ref", "customer_name", "phone_number", "amount_due",
                   "consent", "consent_date", "consent_source", "hold")
SETTINGS = ("name", "agent_id", "persona_id", "calling_number", "call_day", "call_from", "call_until", "max_people",
            "phone_style", "end_calls_after", "try_again_after", "try_again_minutes", "rules_checked_by")


class NoAnswer(ValueError):
    """No clear answer from the API, so the request may or may not have worked."""


def run(main) -> None:
    """Run a script's main(). A failure prints one clear line instead of a traceback."""
    try:
        main()
    except (ValueError, OSError, KeyError) as err:
        if isinstance(err, KeyError):
            message = f"Missing field {err} in an input file or in the API's answer."
        elif isinstance(err, FileNotFoundError) and err.filename:
            message = f"File not found: {err.filename}"
        else:
            message = str(err)
        sys.exit(f"Error: {message}")
    except KeyboardInterrupt:
        sys.exit("Stopped. If a campaign was already launched it is still running: use the pause command.")


# ---------------------------------------------------------------------------
# Input: the settings, the contacts and the do-not-call list
# ---------------------------------------------------------------------------

def on_test_server() -> bool:
    return urlparse(os.getenv("CAMPAIGN_API_URL", API)).hostname == "127.0.0.1"


def now() -> datetime:
    pretend = os.getenv("CAMPAIGN_TEST_NOW", "")  # the tester can move the clock, a real run can't
    return datetime.fromisoformat(pretend) if pretend and on_test_server() else datetime.now(IST)


def read_text(path: Path) -> str:
    try:
        return path.read_text(encoding="utf-8-sig")  # Excel puts an invisible mark (BOM) at the start
    except UnicodeDecodeError:
        raise ValueError(f"{path.name} is not saved as UTF-8. In Excel, use Save As and choose "
                         "'CSV UTF-8 (Comma delimited)'.") from None


def read_rows(path: Path, needed: tuple) -> list[dict]:
    """The rows of a CSV. Anything unclear stops the program: a row that is lost here could be a person who said no."""
    reader = csv.DictReader(io.StringIO(read_text(path)), strict=True)
    rows = []
    try:
        columns = reader.fieldnames or []
        if len(columns) == 1 and re.search(r"[;\t|]", columns[0]):
            raise ValueError(f"{path.name} has semicolons or tabs between its columns, not commas. In Excel, use Save As and "
                             "choose 'CSV UTF-8 (Comma delimited)'. If you still get semicolons, use Google Sheets: "
                             "File > Download > Comma-separated values.")
        missing = [c for c in needed if c not in columns]
        if missing:
            raise ValueError(f"{path.name} needs a column called '{missing[0]}'. The first line must hold the column names.")
        twice = [c for c in columns if c and columns.count(c) > 1]
        if twice:
            raise ValueError(f"{path.name} has two columns called '{twice[0]}'. Keep one of them.")
        for row in reader:
            if None in row or None in row.values():
                raise ValueError(f"{path.name}, line {reader.line_num}: this row has a different number of columns from "
                                 "the first line. Put double quotes around text that has a comma in it.")
            if any("\n" in v for v in row.values()):  # one missing quote can swallow the rows below it
                raise ValueError(f"{path.name}, line {reader.line_num}: a cell runs over more than one line. Look for a "
                                 "missing double quote at or above this line.")
            row = {k: " ".join(v.split()) for k, v in row.items()}
            if any(row.values()):
                rows.append({**row, "line": reader.line_num})
    except csv.Error:
        raise ValueError(f"{path.name}, line {reader.line_num}: a double quote is missing or in the wrong place, at or "
                         "above this line.") from None
    return rows


def clean_phone(text: str) -> str:
    """The 10 digits of an Indian mobile number, or "" when it isn't one."""
    if re.search(r"[^0-9+()\s-]", text):  # letters, or 9.19E+11 when Excel has rounded the number
        return ""
    if "+" in text and not re.match(r"\s*\(?\+\s*91", text):  # +65 9876 5432 also has 10 digits
        return ""
    digits = re.sub(r"[^0-9]", "", text)
    if "+" in text and len(digits) != 12:  # +91 98765432 has 10 digits, but it is a number with 2 missing
        return ""
    for prefix in ("91", "0"):
        if len(digits) == 10 + len(prefix) and digits.startswith(prefix):
            digits = digits[len(prefix):]
    # Real mobile numbers start with 6 to 9. 00000 marks the made-up numbers in the sample files.
    return digits if re.fullmatch(r"[6-9][0-9]{9}|00000[0-9]{5}", digits) else ""


def clean_date(text: str) -> date | None:
    for pattern in ("%Y-%m-%d", "%d-%m-%Y", "%d/%m/%Y"):
        try:
            return datetime.strptime(text, pattern).date()
        except ValueError:
            pass
    return None


def clean_amount(text: str) -> Decimal | None:
    """The exact amount in rupees, or None when it isn't clear. Decimal, because a float changes some amounts."""
    match = re.fullmatch(r"₹? ?([0-9]+|[0-9]{1,3}(?:,[0-9]{2,3})*,[0-9]{3})(\.[0-9]{1,2})?", text)
    return Decimal(match[1].replace(",", "") + (match[2] or "")) if match else None


def plain_amount(amount: Decimal) -> str:
    """How the amount is uploaded: 4250 or 125430.50, never 1.2e+06."""
    return f"{amount:.0f}" if amount == amount.to_integral_value() else f"{amount:.2f}"


def show_amount(amount: Decimal) -> str:
    """₹1,25,430.50, with commas as in India."""
    rupees, dot, paise = plain_amount(amount).partition(".")
    return "₹" + re.sub(r"(?<=[0-9])(?=(?:[0-9]{2})*[0-9]{3}$)", ",", rupees) + dot + paise


def same_key(text: str) -> str:
    """'LN-1001', 'ln-1001 ' and 'LN- 1001' are the same customer."""
    text = unicodedata.normalize("NFKC", text)
    return "".join(c for c in text if not c.isspace() and unicodedata.category(c) != "Cf").casefold()


def load_settings(path: Path) -> dict:
    try:
        s = json.loads(read_text(path))
    except json.JSONDecodeError as err:
        raise ValueError(f"{path.name} has a punctuation mistake: {err}") from None
    if not isinstance(s, dict):
        raise ValueError(f"{path.name} must start with {{ and end with }}, like the sample.")
    unknown = sorted(set(s) - set(SETTINGS))
    if unknown:
        raise ValueError(f"{path.name} has a setting the program doesn't know: '{unknown[0]}'. Check the spelling.")
    for field in ("name", "agent_id", "calling_number", "call_day", "call_from", "call_until", "rules_checked_by"):
        if not isinstance(s.get(field), str) or not s[field].strip():
            raise ValueError(f"{path.name} needs a '{field}' in double quotes.")
    if len(s["name"]) > 24:
        raise ValueError(f"The name in {path.name} can have up to 24 characters. The program adds the date and time.")
    for field in ("call_from", "call_until"):
        if not re.fullmatch(r"([01]\d|2[0-3]):[0-5]\d", s[field]):
            raise ValueError(f"'{field}' in {path.name} must be a 24-hour time with 5 characters, like 09:30 or 18:00.")
    if not EARLIEST <= s["call_from"] < s["call_until"] <= LATEST:
        raise ValueError(f"Calling hours {s['call_from']} to {s['call_until']} are not allowed. Stay between {EARLIEST} "
                         f"and {LATEST} Indian time, with call_from before call_until.")
    if s.get("phone_style") not in PHONE_STYLES:
        raise ValueError(f"'phone_style' in {path.name} must be one of: {', '.join(PHONE_STYLES)}.")
    for field, low in (("max_people", 1), ("try_again_minutes", 15)):
        if type(s.get(field)) is not int or s[field] < low:
            raise ValueError(f"'{field}' in {path.name} must be a whole number, {low} or more, without quotes.")
    outcomes = []
    for field in ("end_calls_after", "try_again_after"):
        if not isinstance(s.get(field), list) or not all(isinstance(o, str) and o.strip() for o in s[field]):
            raise ValueError(f"'{field}' in {path.name} must be a list of call outcomes, like [\"No Answer\"].")
        outcomes += s[field]
    if not s["end_calls_after"] or len(set(outcomes)) != len(outcomes):
        raise ValueError(f"{path.name} needs at least one outcome in 'end_calls_after', and no outcome twice.")
    return s


def calling_window(settings: dict) -> tuple[datetime, datetime]:
    """One day only. The end time is then a hard stop, so no call can fall in the night between two days."""
    today = now().date()
    day = {"today": today, "tomorrow": today + timedelta(days=1)}.get(settings["call_day"].lower())
    day = day or clean_date(settings["call_day"])
    if not day:
        raise ValueError(f"call_day '{settings['call_day']}' is not a day. Use today, tomorrow or a date like 2027-01-15.")
    start, end = (datetime.fromisoformat(f"{day}T{settings[k]}:00+05:30") for k in ("call_from", "call_until"))
    if start < now() + NOTICE + timedelta(minutes=5):  # 5 minutes for the uploads
        raise ValueError(f"The calls would start at {show_time(start)}, which is past or too soon. The start must be at "
                         "least 35 minutes away. Change call_day or call_from.")
    return start, end


def show_time(t: datetime) -> str:
    return f"{t.astimezone(IST):%a %d %b %Y, %H:%M}"


def show_phone(digits: str) -> str:
    return f"+91 {digits[:5]} {digits[5:]}"


def load_dnd(path: Path) -> set[str]:
    rows = read_rows(path, ("phone_number",))
    for row in rows:  # skipping a bad row here could mean calling someone who said no
        if not clean_phone(row["phone_number"]):
            raise ValueError(f"{path.name}, line {row['line']}: '{row['phone_number']}' is not a 10-digit Indian mobile "
                             "number. Every number in the do-not-call list must be readable, so nothing was sent.")
    if not rows:
        raise ValueError(f"{path.name} has no numbers. A campaign never runs without a do-not-call list. If nobody has "
                         "opted out yet, put one of your own office numbers in it.")
    return {clean_phone(r["phone_number"]) for r in rows}


def why_not(row: dict, dnd: set[str]) -> tuple[str, bool]:
    """Why a row can't be called ("" if it can), and whether it also rules out this person's other rows."""
    given = clean_date(row["consent_date"])
    # These come first: a "no" counts for the person, even in a row with a bad phone number.
    if row["phone"] in dnd:
        return "on the do-not-call list", True
    if row["consent"].lower() != "yes":
        return "no consent recorded", True
    if not given or given > now().date() or not row["consent_source"]:
        return "consent has no valid date or source", True
    if row["hold"]:
        return f"on hold: {row['hold']}", True
    if not row["phone"]:
        return "phone number is not a 10-digit Indian mobile number", False
    if not same_key(row["customer_ref"]) or not same_key(row["customer_name"]):
        return "customer_ref or customer_name is empty", False
    amount = clean_amount(row["amount_due"])
    if amount is None:
        return "amount_due is not a clear amount in rupees", False
    return ("", False) if amount > 0 else ("nothing is due", False)


def sort_contacts(rows: list[dict], dnd: set[str]) -> tuple[list[dict], list[dict]]:
    """Split the rows into people to call and rows to leave out, each left-out row with a reason."""
    parent: dict[tuple, tuple] = {}

    def person(key: tuple) -> tuple:
        """Rows that share a customer_ref or a number, directly or through another row, end at the same key."""
        while parent.setdefault(key, key) != key:
            parent[key] = parent[parent[key]]
            key = parent[key]
        return key

    names: dict[tuple, set] = {}
    for row in rows:
        row["phone"] = clean_phone(row["phone_number"])
        row["reason"], row["blocks"] = why_not(row, dnd)
        ref, name = same_key(row["customer_ref"]), same_key(row["customer_name"])
        keys = [key for key in (("ref", ref), ("phone", row["phone"])) if key[1]] or [("line", row["line"])]
        parent[person(keys[-1])] = person(keys[0])
        row["key"] = keys[0]
        for key in keys:
            names.setdefault(key, set()).update({name} - {""})
    blocked = {person(row["key"]) for row in rows if row["blocks"]}
    chosen: dict[tuple, dict] = {}
    for row in rows:
        if row["reason"]:
            continue
        who = person(row["key"])
        first = chosen.get((who, same_key(row["customer_name"])))
        if len(names[("phone", row["phone"])]) > 1:  # calling the wrong person tells them someone else's business
            row["reason"] = "two customers share this number"
        elif len(names[row["key"]]) > 1:
            row["reason"] = "two names have this customer_ref"
        elif who in blocked:
            row["reason"] = "another row for this customer or number can't be called"
        elif first:
            row["reason"] = (f"same number as {first['customer_ref']}" if first["phone"] == row["phone"]
                             else f"one call per customer, already on line {first['line']}")
        else:
            chosen[who, same_key(row["customer_name"])] = row
    return [r for r in rows if not r["reason"]], [r for r in rows if r["reason"]]


def load_plan(contacts: Path, dnd_path: Path, settings_path: Path) -> dict:
    """Read and check all three files. Nothing is sent."""
    settings, dnd = load_settings(settings_path), load_dnd(dnd_path)
    rows = read_rows(contacts, CONTACT_COLUMNS)
    unused = [c for c in (rows[0] if rows else {}) if c not in CONTACT_COLUMNS and c != "line" and any(r[c] for r in rows)]
    call, skip = sort_contacts(rows, dnd)
    if not call:
        reasons = "; ".join(sorted({r["reason"] for r in skip})) or "the file has no rows"
        raise ValueError(f"Nobody in {contacts.name} can be called ({reasons}).")
    if len(call) > settings["max_people"]:
        raise ValueError(f"{len(call)} people would be called, but max_people in {settings_path.name} is "
                         f"{settings['max_people']}. Raise it only if you meant to call this many.")
    facts = [[[r["customer_ref"], r["customer_name"], r["phone"], r["amount_due"]] for r in call], sorted(dnd), settings]
    return {"settings": settings, "dnd": dnd, "call": call, "skip": skip, "unused": unused,
            "fingerprint": hashlib.sha256(json.dumps(facts, sort_keys=True).encode()).hexdigest()}


def refuse_sample_data(plan: dict) -> None:
    """The sample files work with the tester only."""
    if on_test_server():
        return
    if any(r["phone"].startswith("00000") for r in plan["call"]):
        raise ValueError("These are the made-up sample contacts. Use your own contacts file for a real campaign.")
    if plan["settings"]["rules_checked_by"].upper().startswith("SAMPLE"):
        raise ValueError("Before a real campaign, a qualified person must check the latest calling rules for your case. "
                         "Then put their name in 'rules_checked_by' in your settings file.")


# ---------------------------------------------------------------------------
# What the user sees before anything happens
# ---------------------------------------------------------------------------

def print_people(plan: dict, start: datetime, end: datetime, reasons: bool = False) -> None:
    print(f"Will be called ({len(plan['call'])}):")
    for r in plan["call"]:
        print(f"  {r['customer_ref']:<9} {r['customer_name']:<16} {show_phone(r['phone'])}  "
              f"{show_amount(clean_amount(r['amount_due']))} due")
    print(f"Left out ({len(plan['skip'])})" + (":" if reasons else ". Run check to see why."))
    for r in plan["skip"] if reasons else []:
        print(f"  {r['customer_ref'] or 'line ' + str(r['line']):<9} {r['customer_name']:<16} {r['reason']}")
    for column in plan["unused"]:
        print(f"NOTE: the column '{column or '(no name)'}' in your contacts is not used. If it says why someone must not be "
              "called, put that in 'hold'.")
    print(f"Calls: {show_time(start)} to {end:%H:%M}, Indian time.")


def safe_cell(text: str) -> str:
    """A leading = + - or @ would make Excel run the text as a formula."""
    return "'" + text if text[:1] in ("=", "+", "-", "@") else text


def save_plan(out: Path, plan: dict, start: datetime, end: datetime) -> None:
    out.mkdir(parents=True, exist_ok=True)
    s = plan["settings"]
    lines = ["# Call plan", "", f"**{len(plan['call'])} people would be called, {len(plan['skip'])} rows are left out.**",
             "", f"- Campaign: {s['name']}", f"- Calls: {show_time(start)} to {end:%H:%M}, Indian time",
             f"- Do-not-call list: {len(plan['dnd'])} numbers", f"- Calling rules checked by: {s['rules_checked_by']}",
             "", "## Will be called", "", "| Ref | Name | Number | Due |", "|---|---|---|---|"]
    lines += [f"| {r['customer_ref']} | {r['customer_name']} | {show_phone(r['phone'])} | "
              f"{show_amount(clean_amount(r['amount_due']))} |" for r in plan["call"]]
    lines += ["", "## Left out", "", "| Line | Ref | Name | Why |", "|---|---|---|---|"]
    lines += [f"| {r['line']} | {r['customer_ref']} | {r['customer_name']} | {r['reason']} |" for r in plan["skip"]]
    (out / "call_plan.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    with (out / "left_out.csv").open("w", encoding="utf-8-sig", newline="") as f:  # -sig: Excel shows Hindi correctly
        writer = csv.writer(f)
        writer.writerow(["line", "customer_ref", "customer_name", "phone_number", "reason"])
        writer.writerows([r["line"], *(safe_cell(r[k]) for k in ("customer_ref", "customer_name", "phone_number", "reason"))]
                         for r in plan["skip"])


# ---------------------------------------------------------------------------
# The Campaign Manager API
# ---------------------------------------------------------------------------

def error_text(response) -> str:
    """The API documents several error shapes. Find the message in any of them."""
    try:
        body = response.json()
    except ValueError:
        return response.text[:200]
    if not isinstance(body, dict):
        return str(body)[:200]
    error = body.get("error")
    message = body.get("message") or (error.get("message") if isinstance(error, dict) else error) or body.get("detail")
    if isinstance(message, list):  # validation errors: one entry per field
        message = "; ".join(f"{'.'.join(map(str, d.get('loc', [])))}: {d.get('msg')}" for d in message)
    return str(message or body)[:300]


class CampaignApi:
    def __init__(self) -> None:
        self.url = os.getenv("CAMPAIGN_API_URL", API).rstrip("/")
        if self.url != API and not on_test_server():
            raise ValueError(f"CAMPAIGN_API_URL can only be {API}, so your key never goes anywhere else.")
        self.key = os.getenv("GNANI_CAMPAIGN_KEY", "").strip()
        if not self.key:
            raise ValueError("Set GNANI_CAMPAIGN_KEY in your environment or in a .env file.")
        if any(c.isspace() for c in self.key) or not self.key.isascii():
            raise ValueError("GNANI_CAMPAIGN_KEY has spaces or unusual characters in it. Paste it again.")

    def call(self, method: str, path: str, repeat: bool = False, longest_wait: int = 60, **kwargs) -> dict | list:
        """One request. Only repeat=True is sent again after a dropped connection, because the first one may have worked."""
        for attempt in range(1, 5):
            wait = 2 * attempt
            try:
                r = requests.request(method, self.url + path, headers={"x-api-key": self.key},
                                     timeout=(10, 60), allow_redirects=False, **kwargs)
            except requests.RequestException as err:
                problem, again = f"no answer ({err.__class__.__name__})", repeat
            else:
                if r.status_code < 300:
                    try:
                        body = r.json()
                    except ValueError:
                        raise NoAnswer("The Campaign Manager's answer could not be read.") from None
                    # Most answers wrap the data in "response". Some, such as stop, send it bare.
                    return body["response"] if isinstance(body, dict) and "response" in body else body
                if r.status_code == 401:
                    raise ValueError("The Campaign Manager refused the key (401). It needs its own key, set up by Gnani. "
                                     "The vach_ key for voices and speech may not work here.")
                if r.status_code == 403:
                    raise ValueError(f"The key is not allowed to do this (403): {error_text(r)}. It needs the permissions "
                                     "campaigns, contact_lists and suppression_lists, and an org_admin user.")
                if r.status_code != 429 and r.status_code < 500:
                    raise ValueError(f"The Campaign Manager returned {r.status_code}: {error_text(r)}")
                problem = f"returned {r.status_code}"
                again = repeat or r.status_code == 429  # 429 means it was not carried out
                if r.headers.get("Retry-After", "").isdigit():
                    wait = int(r.headers["Retry-After"])
            if not again or attempt == 4:
                raise NoAnswer(f"The Campaign Manager gave no clear answer: {problem}.")
            wait = min(wait, longest_wait)
            print(f"  Retrying ({attempt} of 3): {problem}. Trying again in {wait}s.", file=sys.stderr)
            time.sleep(wait)
        raise AssertionError("unreachable")

    def campaign(self, campaign_id: str) -> dict:
        return self.call("GET", f"/v1/campaigns/{quote(campaign_id, safe='')}", repeat=True)

    def agents(self) -> list[dict]:
        found, page = [], 1
        while True:
            answer = self.call("GET", "/v1/agents", repeat=True, params={"page": page, "pageSize": 100})
            found += answer["data"]
            if page >= answer.get("totalPages", 1):
                return found
            page += 1


def csv_text(columns: list[str], rows: list[list[str]]) -> str:
    text = io.StringIO(newline="")
    csv.writer(text).writerows([columns, *rows])
    return text.getvalue()


def check_contacts_text(text: str, plan: dict, prefix: str) -> None:
    """Read the finished upload back and compare it with your own file. The agent speaks these amounts."""
    sent = list(csv.DictReader(io.StringIO(text, newline="")))
    for row, ready in zip(plan["call"], sent, strict=True):
        original = Decimal(re.sub(r"[₹, ]", "", row["amount_due"]))
        if (not re.fullmatch(r"[0-9]+(\.[0-9]{2})?", ready["amount_due"]) or Decimal(ready["amount_due"]) != original
                or ready["phone_number"] != prefix + row["phone"] or ready["customer_ref"] != row["customer_ref"]
                or ready["customer_name"] != row["customer_name"]):
            raise ValueError(f"Line {row['line']} of your contacts would be uploaded wrongly, so nothing was sent.")


def upload(api: CampaignApi, kind: str, name: str, text: str) -> str:
    """Send a CSV as a new contact list or exclusion list. Returns its id."""
    field = {"contact-lists": "contactListId", "exclusion-lists": "exclusionListId"}[kind]
    return api.call("POST", f"/v1/{kind}", data={"name": name},
                    files={"file": (f"{kind}.csv", text.encode("utf-8"), "text/csv")})[field]


def wait_until_ready(api: CampaignApi, kind: str, list_id: str) -> dict:
    deadline = time.monotonic() + WAIT_SECONDS
    while True:
        details = api.call("GET", f"/v1/{kind}/{quote(list_id, safe='')}", repeat=True)
        if details["status"] == "ready":
            return details
        what = "do-not-call list" if kind == "exclusion-lists" else "contact list"
        if details["status"] == "failed" or time.monotonic() > deadline:
            raise ValueError(f"The {what} is '{details['status']}', not 'ready'. The campaign can't be launched. "
                             "Run create --again to upload it again.")
        time.sleep(0 if on_test_server() else 3)


def check_dnd_list(details: dict, expected: int) -> None:
    """Every number must have been accepted. One rejected row could be one person called against their wish."""
    if details["status"] != "ready" or details.get("validRows") != expected or details.get("rejectedRows") != 0:
        raise ValueError(f"The do-not-call list was not fully accepted: status {details['status']}, "
                         f"{details.get('validRows')} of {expected} numbers valid, {details.get('rejectedRows')} rejected. "
                         "The campaign can't be launched.")


def segment(settings: dict) -> dict:
    """Who calls, from which number, and what happens after each outcome."""
    rules = [{"dispositions": settings["end_calls_after"], "action": "exit_campaign"}]
    if settings["try_again_after"]:
        rules.append({"dispositions": settings["try_again_after"], "action": "retry",
                      "retryAfterS": settings["try_again_minutes"] * 60, "maxRetries": 1})
    result = {"name": "Everyone", "agentId": settings["agent_id"],
              "callingNumber": {"trunk": settings["calling_number"], "isRotationEnabled": False},
              "retryRules": {"maxRetriesPerContact": 1, "maxRetriesPerDay": 1, "dispositionRules": rules}}
    if settings.get("persona_id"):
        result["personaId"] = settings["persona_id"]
    return result


def check_agent(api: CampaignApi, settings: dict) -> None:
    agent = next((a for a in api.agents() if a["agentId"] == settings["agent_id"]), None)
    if not agent:
        raise ValueError(f"No agent has the id '{settings['agent_id']}'. Run the agents command to see yours.")
    if agent.get("voicePersonas") and not settings.get("persona_id"):
        raise ValueError(f"Agent '{agent['name']}' has more than one voice. Run the agents command and put the id of the "
                         "voice you want in 'persona_id'.")
    labels = [d["label"] for d in api.call("GET", "/v1/dispositions", repeat=True, params={"agentId": agent["agentId"]})]
    unknown = [o for o in settings["end_calls_after"] + settings["try_again_after"] if o not in labels]
    if unknown:
        raise ValueError(f"The agent has no call outcome '{unknown[0]}'. Its outcomes are: {', '.join(labels)}.")


# ---------------------------------------------------------------------------
# The commands
# ---------------------------------------------------------------------------

def state_path(out: Path) -> Path:
    return out / "campaign_state.json"


def load_state(out: Path) -> dict:
    path = state_path(out)
    return json.loads(read_text(path)) if path.exists() else {}


def save_state(out: Path, state: dict) -> None:
    out.mkdir(parents=True, exist_ok=True)
    state_path(out).write_text(json.dumps(state, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def next_command(args, command: str) -> str:
    """The exact command to type next, so nobody has to look it up while calls are going out."""
    python = "python" if os.name == "nt" else "python3"
    tester = "dry_run.py " if on_test_server() else ""
    folder = "" if args.out == HERE / "out" else f' --out "{args.out}"'
    return f"{python} {tester}run_campaign.py {command}{folder}"


def check(args) -> dict:
    plan = load_plan(args.contacts, args.dnd, args.settings)
    start, end = calling_window(plan["settings"])
    print_people(plan, start, end, reasons=args.command == "check")
    save_plan(args.out, plan, start, end)
    print(f"Saved call_plan.md and left_out.csv to {args.out}.")
    return {**plan, "start": start, "end": end}


def show_agents(args) -> None:
    api = CampaignApi()
    for a in api.agents():
        print(f"{a['agentId']}  {a['name']}")
        for persona in a.get("voicePersonas") or []:
            print(f"  voice: {json.dumps(persona, ensure_ascii=False)}")
        labels = api.call("GET", "/v1/dispositions", repeat=True, params={"agentId": a["agentId"]})
        print(f"  outcomes: {', '.join(d['label'] for d in labels) or 'none'}")


def create(args) -> None:
    """Upload both lists and make a draft. A draft never calls anyone."""
    plan = check(args)
    refuse_sample_data(plan)
    api, settings = CampaignApi(), plan["settings"]
    state = load_state(args.out)
    if state.get("ready"):
        old = api.campaign(state["campaign_id"])["state"]
        if old in ("scheduled", "ongoing", "paused"):
            raise ValueError(f"The campaign in this folder is {old}. Stop it first, or use another --out folder. "
                             "Its id is needed to pause it, so it is not replaced.")
        if not args.again:
            raise ValueError(f"This folder already has a campaign ({old}). Run launch, or run create --again to make "
                             "a new one from your current files.")
        state = {}
    same_run = state.get("fingerprint") == plan["fingerprint"] and state.get("start") == plan["start"].isoformat()
    if not same_run or args.again:  # otherwise carry on where a stopped create left off
        # The time makes every name and file different: the API refuses a list it has seen before.
        state = {"run": f"{now():%Y%m%d-%H%M%S}", "fingerprint": plan["fingerprint"], "people": len(plan["call"]),
                 "dnd_numbers": len(plan["dnd"]), "start": plan["start"].isoformat(), "end": plan["end"].isoformat()}
    run_id, prefix = state["run"], PHONE_STYLES[settings["phone_style"]]
    people = csv_text(["phone_number", "customer_name", "customer_ref", "amount_due", "run"],  # only what the agent needs
                      [[prefix + r["phone"], r["customer_name"], r["customer_ref"],
                        plain_amount(clean_amount(r["amount_due"])), run_id] for r in plan["call"]])
    check_contacts_text(people, plan, prefix)
    check_agent(api, settings)

    # The do-not-call list goes first. If it fails, no contact has left this computer.
    if "dnd_id" not in state:
        state["dnd_id"] = upload(api, "exclusion-lists", f"{settings['name']} DND {run_id}",
                                 csv_text(["phone_number", "run"], [[prefix + p, run_id] for p in sorted(plan["dnd"])]))
        save_state(args.out, state)
    check_dnd_list(wait_until_ready(api, "exclusion-lists", state["dnd_id"]), state["dnd_numbers"])
    print(f"Do-not-call list ready: {state['dnd_numbers']} numbers, none rejected.")

    if "contacts_id" not in state:
        state["contacts_id"] = upload(api, "contact-lists", f"{settings['name']} {run_id}", people)
        save_state(args.out, state)
    wait_until_ready(api, "contact-lists", state["contacts_id"])
    print(f"Contact list ready: {state['people']} people.")

    if "campaign_id" not in state:
        campaign = api.call("POST", "/v1/campaigns", json={
            "name": f"{settings['name']} {run_id}", "audienceSource": "audienceList",
            "contactListId": state["contacts_id"], "segments": [segment(settings)],
            "schedule": {"startDate": state["start"], "endDate": state["end"], "timezone": "Asia/Kolkata"}})
        state["campaign_id"] = campaign["campaignId"]
        save_state(args.out, state)
    api.call("PUT", f"/v1/campaigns/{state['campaign_id']}/exclusion-lists/{state['dnd_id']}", repeat=True)
    check_campaign(api, state, "draft", settings)
    state["ready"] = True
    save_state(args.out, state)
    print(f"Do-not-call list attached. Draft campaign made: {state['campaign_id']}")
    print(f"Nobody has been called. Next, see the final list: {next_command(args, 'launch')}")


def check_campaign(api: CampaignApi, state: dict, expected: str, settings: dict) -> None:
    """Ask the API what it really has. Anything unexpected blocks the launch."""
    campaign = api.campaign(state["campaign_id"])
    if campaign["state"] != expected:
        raise ValueError(f"The campaign is '{campaign['state']}', and this needs '{expected}'.")
    if state["dnd_id"] not in (campaign.get("suppressionListIds") or []):
        raise ValueError("The do-not-call list is not attached to the campaign, so it can't be launched. "
                         "Run create again.")
    if campaign.get("contactListId") != state["contacts_id"]:
        raise ValueError("The campaign has a different contact list from the one this program uploaded. "
                         "Run create --again.")
    if (campaign.get("totalAudience") or 0) > state["people"]:
        raise ValueError(f"The campaign says it has {campaign['totalAudience']} people, not {state['people']}. "
                         "Run create --again.")
    wanted = segment(settings)
    for got in campaign.get("segments") or []:
        trunk = (got.get("callingNumber") or wanted["callingNumber"]).get("trunk")
        if (got.get("agentId", wanted["agentId"]), trunk) != (wanted["agentId"], wanted["callingNumber"]["trunk"]):
            raise ValueError("The campaign has a different agent or calling number from your settings. Run create --again.")
    for field, wanted in (("startDate", state["start"]), ("endDate", state["end"])):
        got = campaign.get(field)
        if not got or datetime.fromisoformat(got.replace("Z", "+00:00")) != datetime.fromisoformat(wanted):
            raise ValueError(f"The campaign's {field} is {got}, not {wanted}. Run create --again.")
    check_dnd_list(api.call("GET", f"/v1/exclusion-lists/{state['dnd_id']}", repeat=True), state["dnd_numbers"])


def check_time(state: dict, resuming: bool) -> None:
    start, end = datetime.fromisoformat(state["start"]), datetime.fromisoformat(state["end"])
    if resuming and not now() < end:
        raise ValueError(f"The calling window ended at {show_time(end)}. Run create --again for another day.")
    if not resuming and start < now() + NOTICE:
        raise ValueError(f"The start, {show_time(start)}, is less than 30 minutes away or past. Run create --again.")


def start_calls(args) -> None:
    """launch and resume: the only two commands that make phones ring."""
    resuming = args.command == "resume"
    if args.really_call and not on_test_server() and not sys.stdin.isatty():
        raise ValueError("A person has to type the confirmation, so this can't run from a script or a schedule.")
    state = load_state(args.out)
    if not state.get("ready"):
        raise ValueError(f"There is no finished draft in {args.out}. Run create first.")
    plan = load_plan(args.contacts, args.dnd, args.settings)
    if plan["fingerprint"] != state["fingerprint"]:
        raise ValueError("Your contacts, do-not-call list or settings have changed since the upload, so the campaign is "
                         "out of date. " + ("Run stop, then create --again." if resuming else "Run create --again."))
    refuse_sample_data(plan)
    check_time(state, resuming)
    api = CampaignApi()
    expected = "paused" if resuming else "draft"
    check_campaign(api, state, expected, plan["settings"])
    start, end = datetime.fromisoformat(state["start"]), datetime.fromisoformat(state["end"])
    print_people(plan, start, end)
    save_plan(args.out, plan, start, end)  # a later check may have written another day into call_plan.md
    print(f"Do-not-call list: attached and ready, {state['dnd_numbers']} numbers.")
    if not args.really_call:
        print(f"Nobody has been called. To {args.command}, run the same command with --really-call at the end.")
        return
    phrase = f"CALL {state['people']} PEOPLE"
    try:
        typed = input(f"To {args.command}, type {phrase} and press Enter: ").strip()
    except EOFError:
        typed = ""
    if typed != phrase:
        raise ValueError("The text did not match, so nobody was called.")
    check_time(state, resuming)  # again: the question may have waited for an hour
    check_campaign(api, state, expected, plan["settings"])
    try:
        campaign = api.call("POST", f"/v1/campaigns/{state['campaign_id']}/{'resume' if resuming else 'start'}")
    except NoAnswer as err:
        raise ValueError(f"{err} THE CAMPAIGN MAY BE RUNNING. Run status now, and pause or stop if it is.") from None
    print(f"The campaign is now {campaign.get('state', 'in an unknown state: run status')}.")
    print(f"TO PAUSE ONCE IT IS CALLING:  {next_command(args, 'pause')}")
    print(f"To cancel it for good:        {next_command(args, 'stop')}")


def campaign_id(args) -> str:
    found = args.id or load_state(args.out).get("campaign_id")
    if not found:
        raise ValueError(f"No campaign is saved in {args.out}. Add --id and the campaign's id, or --out and its folder.")
    return quote(found, safe="")


def halt(args, action: str, done: str, already: tuple) -> None:
    """Pause or stop. No file checks and no questions: when calls must end, nothing may stand in the way."""
    api, found = CampaignApi(), campaign_id(args)
    help_text = "Try again now, or do it in the Gnani app (Deploy > Campaigns), or phone your Gnani contact."
    try:
        state = api.call("POST", f"/v1/campaigns/{found}/{action}", repeat=True, longest_wait=5).get("state")
    except NoAnswer as err:
        raise ValueError(f"{err} THE CAMPAIGN MAY STILL BE CALLING. {help_text}") from None
    except ValueError as err:
        try:
            state = api.campaign(found)["state"]  # a second try can find it already paused
        except (ValueError, KeyError):
            raise ValueError(f"NOT {done.upper()}. {err} {help_text}") from None
        if state == "scheduled":
            raise ValueError("The campaign has not started yet, and the API can only pause a running one. "
                             "To cancel it for good, run stop.") from None
        if state not in already:
            raise ValueError(f"NOT {done.upper()}, the campaign is '{state}'. {err}") from None
    if state not in already:
        raise ValueError(f"NOT {done.upper()}: the API answered, but the campaign is '{state}'. {help_text}")
    print(f"The campaign is {state}. A call already in progress may still finish.")


def pause(args) -> None:
    halt(args, "pause", "paused", ("paused", "stopped", "completed"))


def stop(args) -> None:
    if not args.yes:
        try:
            typed = input("Stopping is for good: this campaign can never be started again. Type STOP and press Enter: ")
        except EOFError:
            typed = ""
        if typed.strip().upper() != "STOP":
            raise ValueError("Not stopped. To halt calls for now, run pause.")
    halt(args, "cancel", "stopped", ("stopped", "completed"))


def status(args) -> None:
    c = CampaignApi().campaign(campaign_id(args))
    print(f"{c['name']}: {c['state']}, {'calling now' if c.get('isDialing') else 'not calling right now'}.")
    for label, field in (("Starts", "startDate"), ("Ends", "endDate")):
        if c.get(field):
            print(f"  {label:<18} {show_time(datetime.fromisoformat(c[field].replace('Z', '+00:00')))}")
    print(f"  {'People':<18} {c.get('totalAudience')}")
    print(f"  {'Do-not-call lists':<18} {len(c.get('suppressionListIds') or [])} attached")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = parser.add_subparsers(dest="command", required=True)
    commands = {}
    for name, function, text in (
            ("check", check, "check the files and show who would be called (offline)"),
            ("agents", show_agents, "list your agents and their call outcomes"),
            ("create", create, "upload both lists and make a draft campaign (calls nobody)"),
            ("launch", start_calls, "show the final list, and start calling with --really-call"),
            ("pause", pause, "pause a running campaign straight away"),
            ("resume", start_calls, "carry on with a paused campaign, with --really-call"),
            ("stop", stop, "stop a campaign for good"),
            ("status", status, "show what the campaign is doing")):
        p = commands[name] = sub.add_parser(name, help=text)
        p.set_defaults(function=function)
        if name != "agents":
            p.add_argument("--out", type=Path, default=HERE / "out", help="where results and the campaign's id are saved")
        if name in ("check", "create", "launch", "resume"):
            p.add_argument("--contacts", type=Path, default=HERE / "contacts.csv")
            p.add_argument("--dnd", type=Path, default=HERE / "dnd.csv", help="the do-not-call list")
            p.add_argument("--settings", type=Path, default=HERE / "campaign.json")
        if name in ("launch", "resume"):
            p.add_argument("--really-call", action="store_true", help="ask for the confirmation, then start calling")
        if name in ("pause", "stop", "status"):
            p.add_argument("--id", help="a campaign's id, if it is not the one saved in --out")
    commands["create"].add_argument("--again", action="store_true", help="make a new campaign from the current files")
    commands["stop"].add_argument("--yes", action="store_true", help="don't ask, stop at once")
    args = parser.parse_args()
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")  # so an old Windows terminal can't stop on ₹
    args.function(args)
    if args.command == "check":
        print("Nothing was uploaded and nobody was called.")


if __name__ == "__main__":
    run(main)
```

</details>
