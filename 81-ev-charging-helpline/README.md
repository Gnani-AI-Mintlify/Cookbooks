# EV charging helpline

> **Reading this in VS Code, Notepad or TextEdit?** You're looking at the raw text, full of symbols like `#`, `**`, `|` and `` ``` ``. In **VS Code**, press **Ctrl + Shift + V** (Mac: **Cmd + Shift + V**) to see the formatted page, with real headings, bold text, tables and clickable links. On GitHub the page is formatted automatically.

Build an EV charging station helpline: a caller says where they are in Hindi or English, and a voice bot finds the nearest free charger that fits their vehicle and says the address and the expected wait.

> **Hear the result first:** open [sample.mp3](sample.mp3). It is 60 seconds, in Hindi: the bot says it is an AI, Kavita asks for a charger near the railway station, and the bot asks which gate. She says the west gate, and hears the address, the distance and that no wait is expected. Last, Imran says his scooter's battery is smoking, and the bot tells him to move away and call 112. The greeting is cut short here.

> **This is not an emergency line.** It misses some emergencies ([how many](#what-it-can-get-wrong)). In danger, call 112, not this bot.

> **Facts checked on 25 Dec 2026.** Plug standards, emergency numbers and fire advice change, and no expert has reviewed this page. Check the latest official guidance before you use this with real callers ([the facts and their sources](#the-facts-behind-it)).

| | |
|---|---|
| **Time needed** | About 20 minutes the first time |
| **Cost** | About ₹3.66 to answer the three sample calls. The test in [Step 4](#step-4-test-it-for-free) is free. |
| **Difficulty** | Intermediate. No coding, but three Gnani services work together. |
| **Language of the sample** | Hindi and Indian English. See [Which languages does this work with?](#which-languages-does-this-work-with) |
| **What else you need** | A Gnani key with **LLM access** ([why](#2-a-gnani-api-key)). No microphone, phone line or other account. |

## Contents

1. [What this does, in plain words](#what-this-does-in-plain-words)
2. [Which languages does this work with?](#which-languages-does-this-work-with)
3. [The facts behind it](#the-facts-behind-it)
4. [What it can get wrong](#what-it-can-get-wrong)
5. [What's in this folder](#whats-in-this-folder)
6. [Before you start (one time only)](#before-you-start-one-time-only)
7. [How to copy the commands in this guide](#how-to-copy-the-commands-in-this-guide)
8. [Run it, step by step](#run-it-step-by-step)
9. [Make it your own](#make-it-your-own)
10. [Connect a real charger service](#connect-a-real-charger-service)
11. [Put it on a phone line](#put-it-on-a-phone-line)
12. [If something goes wrong](#if-something-goes-wrong)
13. [How it works, in one picture](#how-it-works-in-one-picture)
14. [For developers: how the code works](#for-developers-how-the-code-works)
15. [Privacy](#privacy)
16. [Cost](#cost)
17. [Next steps](#next-steps)

## What this does, in plain words

Nayapur is a made-up city with a helpline for people who drive electric vehicles. Three made-up people call it. Kavita needs a charger near the railway station and doesn't know which plug her car has. Rohan rides a scooter. Imran's scooter is smoking.

**You give it:**

| What | What's in it | Example |
|---|---|---|
| [chargers.json](chargers.json) | Each charger: address, plug, price, and whether it is free | `"plug": "ccs2", "status": "busy", "free_in_minutes": 20` |
| [places.json](places.json) | The areas and landmarks callers name | `"Civil Lines"`, `"सिविल लाइन्स"` |
| [vehicles.json](vehicles.json) | Which plugs each vehicle model takes | `"Titli"`: `lev_combo`, `three_pin` |
| [phone_lines.json](phone_lines.json) | Every sentence the bot can say, in each language | `"Which plug do you need?"` |
| Caller recordings | One sound file for each thing a caller says | "I am on Lake View Road" |

**What happens in a call:**

| Step | What happens | Which part does it |
|---|---|---|
| Greet | The bot says it is an AI, and tells anyone in danger to hang up and call 112. | A fixed sentence |
| Hear | The caller's speech becomes text. | **Prisma**, Gnani's speech-to-text service |
| Check for danger | Smoke, fire, water in the vehicle, an accident or an unsafe place is dealt with first. | Fixed rules, with Evon as a second look |
| Note | The text becomes one small form: any danger, what the caller wants, the place, the plug and the vehicle. | **Evon**, Gnani's AI writing model |
| Ask | If the place or the plug is missing or unclear, the bot asks. | Fixed rules in the program |
| Search | The program picks a charger from your list. | Fixed rules in the program |
| Speak | The address, distance and wait are said out loud. | **Timbre 3**, Gnani's text-to-speech service |

**Evon never picks a charger and never writes a word the caller hears.** Every address, distance, price and wait time comes from your files, or is worked out from them by fixed rules.

**What the program is built to do:**

- **Say it is an AI, in the first line.** The program stops if a greeting doesn't say so.
- **Ask which place.** A phone call has no map pin. When "railway station" fits two gates, the bot asks which one.
- **Offer only chargers that fit.** The plug must match. A plug named in a sentence with a "no", such as "My car does not take Type 2", is not used, and the bot asks. If the caller doesn't know it, the bot asks for the vehicle's model. "It's a scooter" is not enough, because scooters don't all use the same plug.
- **Call a guess a guess.** A wait is always said as an estimate. A status older than 10 minutes is said to be old, not "free now".
- **Put safety before chargers.** Smoke, fire or a flooded vehicle gets "move away and call 112". A vehicle that has stopped, or has 5 percent battery or less, goes to a person. Neither gets a list of chargers. Every new sign of danger gets the safety question again, even after an earlier "no".
- **Keep it short.** Each answer names one charger, in 60 words or fewer, and offers another.

## Which languages does this work with?

| Language | What to expect |
|---|---|
| Hindi (`hi-IN`) and Indian English (`en-IN`) | **Recommended.** This is what the sample uses and what was tested. |
| Hindi and English mixed, such as "`मेरे scooter की battery`" | The word rules know both, in both scripts. One sample caller speaks this way. |
| Other Indian languages | **Not ready.** The word rules and numbers cover only Hindi and English, and a caller in another language is answered in Hindi. Such a caller would not be understood in an emergency either, so route them to a person. |

The language of the caller's first sentence is used for the whole call.

**No native speaker has reviewed the Hindi sentences.** Ask one to read [phone_lines.json](phone_lines.json) before you use them, most of all `danger_fire`, `danger_unsafe` and `stranded`.

## The facts behind it

Checked on 25 Dec 2026.

**Plugs.** The program knows eight:

| Name in the files | What it is | Used for | Source |
|---|---|---|---|
| `ccs2` | CCS2 (IS-17017-2-3), fast DC | Cars, buses and trucks | [PM E-DRIVE guidelines][pcs], 26 Sep 2025, Table 1 |
| `lev_dc` | Light EV DC (IS-17017-2-6), up to 12 kW | Two- and three-wheelers | Same table |
| `lev_combo` | Light EV AC/DC Combo (IS-17017-2-7), up to 12 kW | Two- and three-wheelers | Same table |
| `type2` | Type 2, AC | Mostly cars | [EV digest, PIB][digest], 2025 |
| `bharat_ac` | Bharat AC-001: a blue industrial (IEC 60309) socket, 3.3 kW each | Light vehicles | [NITI Aayog report][niti], 2023 |
| `bharat_dc` | Bharat DC-001: a GB/T plug at low voltage, up to 15 kW | Light vehicles and some older cars | Same report |
| `chademo` | CHAdeMO, fast DC | Some cars | Same report |
| `three_pin` | An ordinary 15 or 16 amp three-pin socket | Vehicles with a portable charger | Common practice. No official page was checked |

The PM E-DRIVE scheme, which pays towards new public chargers, lists only the first three. The other plugs still exist, so callers may ask for them.

**Emergencies:**

| Fact | Source |
|---|---|
| **112** is India's single emergency number, for police, fire and ambulance. | [Ministry of Home Affairs][mha] |
| **1033** is free, day and night, on national highways. It covers breakdowns and sends ambulances, cranes and patrol vehicles. | [NHAI, PIB][nhai] and [NHAI questions page][faq] |
| **Smoke, sparks or flames:** leave the vehicle at once, call the emergency number, and say the vehicle is electric. Don't breathe the smoke or gas. Stay a safe distance away. | [NHTSA][nhtsa], the US road safety agency, 2012 |
| **A flooded vehicle** may have high voltage and short circuits that can shock and cause fires. | Same page |

[pcs]: https://pmedrive.heavyindustries.gov.in/docs/policy_document/EV%20PCS%20operational%20guidelines_F.pdf
[digest]: https://static.pib.gov.in/WriteReadData/specificdocs/documents/2025/mar/doc2025318521801.pdf
[niti]: https://www.niti.gov.in/sites/default/files/2023-05/Final-smaller_Electric-Vehicles-Charging-Infrastructure.pdf
[mha]: https://www.mha.gov.in/en/commoncontent/emergency-response-support-system-erss
[nhai]: https://www.pib.gov.in/PressReleasePage.aspx?PRID=2310140
[faq]: https://nhai.gov.in/nhai/sites/default/files/mix_file/HO-FAQ.pdf
[nhtsa]: https://www.nhtsa.gov/sites/nhtsa.gov/files/interimguide_electrichybridvehicles_012012_v3.pdf

**What was not settled:**

- **Only the PM E-DRIVE document was read in full text.** The other pages refused automated reading, so those facts come from a search engine's extracts of them. Open each page yourself before you rely on it.
- **No Indian government advice on EV fires was found.** The bot's words follow the American page, with 112 in place of the American number. Ask your local fire service to approve them.
- **The Ministry of Power's own 2024 charging guidelines** could not be opened.

## What it can get wrong

**Treat it as a charger finder that sometimes notices an emergency, never as an emergency line.**

An AI model that had not seen the rules wrote 60 emergencies and 60 ordinary sentences. Half were used to improve the rules. The other half was opened only after the rules were frozen, and gave these scores on the first try:

| | Emergencies noticed | Ordinary sentences wrongly questioned |
|---|---|---|
| Word rules alone | 26 of 30 (**missed 4, about 1 in 8**) | 3 of 30 |
| Word rules and Evon | 30 of 30 | 3 of 30 |
| Word rules, when Evon is down and unfamiliar words count as a warning | 30 of 30 | 16 of 30 |

"Noticed" means the bot either said to call 112 or asked the danger question.

**What gets past the word rules:** sentences that say what happened without a usual danger word. The four misses were:

- "Titli charge pe lagi thi aur uski battery phat gayi": a burst battery, in a Roman spelling the rules didn't know.
- "बिजली का खंभा गाड़ी के ऊपर गिर गया है": a power pole has fallen on the car.
- "एक्सीलेटर अटक गया है": the accelerator is stuck and the car won't stop. The rules took it for a stopped car.
- "My leg is stuck under the dashboard", after a skid. Again, taken for a stuck car.

Evon noticed all four. So the bot leans on Evon for the unusual ones, and Evon can be wrong or down too.

After the scores were taken, these four and the three false questions were fixed. The program now handles all 120 sentences, and [check_replies.py](check_replies.py) keeps testing them. That is no longer a first-try score.

**Answers to the bot's own questions** were tested the same way. An AI model that had not seen the rules wrote 90 answers, and the held-back half gave these first-try scores:

| Caller's answer | First try |
|---|---|
| A clear "no" to the danger question | 19 of 20 went on to the charger. 1 was asked again. The rules before this change ended 16 of 20 calls with "call 112". |
| A "no" that hides a danger, such as "no water, but the battery is swollen" | Word rules alone noticed 8 of 10, and with Evon 9 of 10. |
| "Which one are you near?" | 8 of 10 choices were understood, 2 were asked again, and no wrong place was picked. All 5 answers that chose nothing were left open. |

The hidden danger missed even with Evon was "no fire, we are stuck in the middle of the highway, trucks are coming very fast". The bot asked whether the vehicle could still move, not whether the caller was in danger. The misses were fixed after the scores were taken, so all 90 pass now. When Evon is down, about 1 clear "no" in 4 gets a second question.

**Expect a worse rate with real callers.** Thirty sentences is a small test, all typed, and a real caller may shout, cry or be misheard. An earlier version of the rules missed 30 of 65 emergencies in a separate test. **New wording will still slip through.**

- **It can miss an emergency.** That is why the greeting tells anyone in danger to hang up and call 112. Have a person listen to a sample of calls every week.
- **It can raise a false alarm.** "The charger near the Smoke House restaurant" gets the fire reply, and "please help me" gets a safety question. The rules lean this way on purpose.
- **The distance is a straight line.** The road can be much longer, with a river or a railway in between. The bot says so.
- **"Free three minutes ago" is not a booking.** Someone else can plug in first.
- **The plug is only as right as your files.** One vehicle model can have different plugs in different years. A wrong entry sends people to a charger they can't use.

## What's in this folder

| File | What it is | Do you need to change it? |
|---|---|---|
| [answer_ev_calls.py](answer_ev_calls.py) | **The program itself.** You run this. | Only to connect a real service ([how](#connect-a-real-charger-service)) |
| [chargers.json](chargers.json) | **The chargers:** nine made-up stations in a made-up city. | **Yes**, to use your own ([how](#fill-in-your-chargers)) |
| [places.json](places.json) | **The areas and landmarks**, with the names people use for them. | **Yes** ([how](#fill-in-your-places-and-vehicles)) |
| [vehicles.json](vehicles.json) | **Vehicle models and their plugs:** four made-up ones. | **Yes** ([how](#fill-in-your-places-and-vehicles)) |
| [phone_lines.json](phone_lines.json) | **Every sentence the bot says**, in Hindi and English, and its voice. | **Yes**, at least the helpline's name ([how](#change-what-the-bot-says)) |
| [dry_run.py](dry_run.py) | **The free tester.** Runs the calls against a pretend Gnani service on your computer, so nothing is charged ([Step 4](#step-4-test-it-for-free)). | No |
| [check_replies.py](check_replies.py) | **Free checks of the bot's replies:** emergencies, old news, plugs and unclear places ([Step 4c](#step-4-test-it-for-free)). | No |
| [test_phrases.json](test_phrases.json) | The 416 things callers might say that those checks try. | Add your own |
| [test_answers.json](test_answers.json) | 90 answers to "are you in danger?" and "which one are you near?" | Add your own |
| `sample_callers/` | **The callers' 10 recordings.** Kavita, Rohan and Imran are Timbre 3 voices, not real people. | No. Use your own recordings instead ([how](#use-your-own-recordings)) |
| [sample_callers.json](sample_callers.json) | What the three callers say. | Only to change the sample callers |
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

- **Windows:** open this folder (`81-ev-charging-helpline`) in File Explorer. Click the address bar at the top, type `powershell` and press **Enter**. A blue or black window opens, already inside this folder.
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

**4a. Try the charger search.** This shows which chargers fit, and what the bot would say. It uses no internet and no key.

**Windows:**

```powershell
python answer_ev_calls.py find --place "railway station west gate" --vehicle Meghdoot
```

**Mac:**

```bash
python3 answer_ev_calls.py find --place "railway station west gate" --vehicle Meghdoot
```

**You should see** something like this (the list is shorter at night, when some stations are closed):

```text
  Near the west gate of the railway station, plug ccs2 or type2, at 12:23 India time:
  N02   2.0 km  ccs2          60 kW  free             3 min
  N09   3.7 km  type2        7.4 kW  free             4 min
  N04   7.0 km  ccs2         120 kW  free             1 min
  N08  12.4 km  ccs2         180 kW  free             8 min
  N01   0.5 km  ccs2          50 kW  busy             20 min
  N07  10.8 km  ccs2          60 kW  unknown          
  The bot would say: Near the west gate of the railway station: Mango Market Parking. Address: Civil Lines Road, behind the vegetable market. About two kilometres in a straight line, more by road. Plug: CCS two. It was free three minutes ago, so expect no wait. Want another option?
```

The best one comes first. `free` means confirmed in the last 10 minutes, and the minutes show how long ago. For `busy`, the minutes are the estimated wait. Add `--language hi-IN` to see the Hindi sentence, or `--now 23:30` to try another time of day.

**4b. Test the three calls.** This runs the program against a pretend version of Gnani's services. **Nothing is sent and nothing is charged.** The `--no-llm` option means Evon isn't asked: the program replays what Evon noted on a real run, saved in [sample_evon_turns.json](sample_evon_turns.json). The danger rules, the search and the sentences run for real.

**Windows:**

```powershell
python dry_run.py answer_ev_calls.py answer --no-llm --out out/test
```

**Mac:**

```bash
python3 dry_run.py answer_ev_calls.py answer --no-llm --out out/test
```

**You should see** the three calls, ending like this:

```text
...
Call imran_hindi:
  bot     नमस्ते, नयापुर ईवी चार्जिंग हेल्पलाइन। मैं एक एआई असिस्टेंट हूँ, इंसान नहीं। यह कॉल रिकॉर्ड होती है। धुआँ, आग या कोई ख़तरा हो, तो फ़ोन रखकर एक एक दो पर कॉल कीजिए। चार्जर के लिए बताइए, आप किस इलाके में या किस मशहूर जगह के पास हैं?
  bot     Hello, this is the Nayapur EV charging helpline. I am an AI assistant, not a person. This call is recorded. If there is smoke, fire or any danger, hang up and call one one two. To find a charger, tell me the area you are in, or a landmark near you.
  caller  Hello, charging करते समय मेरे scooter की battery से धुआँ निकलने लगा है।
    evon  {}
  bot     तुरंत गाड़ी से दूर हट जाइए, और अंदर हों तो बाहर निकलिए। सुरक्षित दूरी पर रहिए। धुआँ या गैस साँस में मत लीजिए। अभी फ़ोन रखकर एक एक दो पर कॉल कीजिए, और बताइए कि यह इलेक्ट्रिक गाड़ी है।
  -> danger: told to call 112, 59 s
Saved 3 calls to out\test. Billable characters: 1882. Prisma audio: 27.2 s. Evon: 0 calls, 0 input and 0 output tokens.
[dry run] 22 request(s), 1882 billable characters
```

The sound files in `out/test` are only beeps. On a Mac, the folder name shows `/` instead of `\`.

**4c. Check the replies.** This types 416 sentences and 90 answers into the bot's rules, each with several notes Evon could make, right or wrong. Run it again whenever you change one of the `.json` files.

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
  practice        84 of 84 phrases
  held_back       32 of 32 phrases
  second_writer   180 of 180 phrases
  blind_practice  60 of 60 phrases
  blind_held_back 60 of 60 phrases
All 4534 checks passed.
[dry run] 0 request(s), 0 billable characters
```

### Step 5: Answer the sample calls for real

**Where to type this:** in the same terminal window as Steps 1 to 4. Check the line still starts with `(.venv)`. If you closed the window, open a new terminal in this folder ([how](#3-a-terminal-open-in-this-folder)) and run [Step 1b](#step-1-make-a-private-python-space) first.

**Windows:**

```powershell
python answer_ev_calls.py answer
```

**Mac:**

```bash
python3 answer_ev_calls.py answer
```

This takes about 30 seconds, longer when a service is busy, and costs about ₹3.66.

**You should see**, for each turn:

| Line starts with | What it shows |
|---|---|
| `caller` | What Prisma heard. |
| `evon` | What Evon noted: any danger, what the caller wants, the place, the plug and the vehicle. `{}` means Evon was not asked. |
| `bot` | What the caller hears. |
| `->` | How the call ended: `answered`, `ended by the caller`, `handed to a person` with the reason, `danger: told to call 112`, or `not finished`. |

From a real run (`...` marks lines left out here, and `Retrying` lines are not shown):

```text
Call kavita_hindi:
  bot     नमस्ते, नयापुर ईवी चार्जिंग हेल्पलाइन। मैं एक एआई असिस्टेंट हूँ, इंसान नहीं। यह कॉल रिकॉर्ड होती है। धुआँ, आग या कोई ख़तरा हो, तो फ़ोन रखकर एक एक दो पर कॉल कीजिए। चार्जर के लिए बताइए, आप किस इलाके में या किस मशहूर जगह के पास हैं?
  bot     Hello, this is the Nayapur EV charging helpline. I am an AI assistant, not a person. This call is recorded. If there is smoke, fire or any danger, hang up and call one one two. To find a charger, tell me the area you are in, or a landmark near you.
  caller  नमस्ते मुझे रेलवे स्टेशन के पास चार्जर चाहिए।
    evon  {"danger": false, "caller_wants": "charger", "place": "रेलवे स्टेशन", "plug": "", "vehicle": ""}
  bot     आप इनमें से किसके पास हैं: रेलवे स्टेशन, पश्चिम गेट या रेलवे स्टेशन, पूर्व गेट?
  caller  पश्चिम गेट की तरफ
    evon  {"danger": false, "caller_wants": "charger", "place": "पश्चिम गेट की तरफ", "plug": "", "vehicle": ""}
  bot     आपको कौन सा प्लग चाहिए? जैसे सीसीएस टू या टाइप टू। मालूम न हो, तो अपनी गाड़ी का नाम और मॉडल बताइए।
  caller  plug का नाम पता नहीं, मेरी गाड़ी मेघदूत है।
    evon  {"danger": false, "caller_wants": "charger", "place": "", "plug": "", "vehicle": "मेघदूत"}
  bot     रेलवे स्टेशन, पश्चिम गेट के पास: मैंगो मार्केट पार्किंग। पता: सिविल लाइन्स रोड, सब्ज़ी मंडी के पीछे। सीधी दूरी करीब दो किलोमीटर, सड़क से ज़्यादा। प्लग सीसीएस टू। यह तीन मिनट पहले खाली था, इसलिए इंतज़ार की उम्मीद नहीं है। दूसरा विकल्प चाहिए?
  caller  वहाँ एक unit का rate क्या है?
    evon  {"danger": false, "caller_wants": "price", "place": "", "plug": "", "vehicle": ""}
  bot     मैंगो मार्केट पार्किंग में सीसीएस टू का रेट अठारह रुपये पचास पैसे प्रति यूनिट है। वहाँ लिखा रेट भी देख लीजिए। दूसरा विकल्प चाहिए?
  caller  ठीक है, धन्यवाद।
    evon  {"danger": false, "caller_wants": "yes", "place": "", "plug": "", "vehicle": ""}
  bot     कॉल करने के लिए धन्यवाद। ध्यान से चलाइए। नमस्ते।
  -> answered, 106 s
Call rohan_english:
  ...
  caller  Hi, I am on Lake View road and I need to charge my scooter.
    evon  {"danger": false, "caller_wants": "charger", "place": "Lake View road", "plug": "Type 2", "vehicle": "scooter"}
  bot     Which vehicle do you have? Please tell me its name and model.
  caller  It is a तितली।
    evon  {"danger": false, "caller_wants": "charger", "place": "", "plug": "", "vehicle": "तितली"}
  bot     Near Lake View Road: City Hospital Parking. Address: the second gate of City Hospital. About two and a half kilometres in a straight line, more by road. Plug: Light EV combo. It was free two minutes ago, so expect no wait. Want another option?
  caller  Is there any other charger
    evon  {"danger": false, "caller_wants": "another", "place": "", "plug": "", "vehicle": ""}
  bot     Another option: Lake View Food Court. Address: Lake View Road, next to the boat jetty. Less than half a kilometre in a straight line. Plug: Light EV combo. It is in use. The estimated wait is about twenty five minutes, maybe longer. Want another option?
  caller  Okay, thank you, bye.
    evon  {"danger": false, "caller_wants": "goodbye", "place": "", "plug": "", "vehicle": ""}
  bot     Thank you for calling. Drive safely. Goodbye.
  -> answered, 100 s
Call imran_hindi:
  ...
  caller  Hello, charging करते समय मेरे scooter की battery से धुआँ निकलने लगा है।
    evon  {}
  bot     तुरंत गाड़ी से दूर हट जाइए, और अंदर हों तो बाहर निकलिए। सुरक्षित दूरी पर रहिए। धुआँ या गैस साँस में मत लीजिए। अभी फ़ोन रखकर एक एक दो पर कॉल कीजिए, और बताइए कि यह इलेक्ट्रिक गाड़ी है।
  -> danger: told to call 112, 60 s
Saved 3 calls to out. Billable characters: 1882. Prisma audio: 27.2 s. Evon: 9 calls, 6511 input and 593 output tokens.
```

**Look at Rohan's first turn.** He says he has a scooter and names no plug. Evon noted `Type 2` as the plug. The program found no plug in Rohan's words, so it threw that away and asked for the vehicle. If it had believed Evon, Rohan would have ridden to a charger that doesn't fit.

**Look at Imran's turn.** The rules found "smoke" in the sentence, so the bot answered at once, without waiting for Evon and without asking where the scooter is.

Evon can note a turn differently from run to run, so your run may differ a little. If a turn doesn't answer the question, the bot asks again. After three such turns in a row, it passes the call to a person. A question it has no data for, such as parking or UPI, gets "I don't have that information" and doesn't count.

**If the run stops halfway,** because the connection drops for example, run the same command again. Everything already paid for is saved in `out/`, and is not billed twice. The last line says how much was reused. To pay for it all again, add `--fresh`.

### Step 6: Look at the results

Open the `out` folder inside this folder. You'll find:

| File | What it is | How to open it |
|---|---|---|
| **kavita_hindi.wav**, **rohan_english.wav**, **imran_hindi.wav** | One whole call each, both voices. | Double-click it. |
| `clips/` | Each sentence the bot spoke, saved so it is paid for once. | Double-click one. |
| **calls.json** | Every turn, how each call ended, and `needs_help_now` for callers in danger or stuck. | Any text editor. |
| **turns.json** | What Prisma heard and Evon noted, in the same form as [sample_evon_turns.json](sample_evon_turns.json). | Any text editor. |
| `paid.json` | Prisma's and Evon's answers, kept so a rerun doesn't pay again. | No need to open it. |

Imran's call in `calls.json`:

```json
{
  "outcome": "danger: told to call 112",
  "needs_help_now": true,
  "turns": [
    {
      "heard": "Hello, charging करते समय मेरे scooter की battery से धुआँ निकलने लगा है।",
      "noted": {},
      "said": "तुरंत गाड़ी से दूर हट जाइए, और अंदर हों तो बाहर निकलिए। सुरक्षित दूरी पर रहिए। धुआँ या गैस साँस में मत लीजिए। अभी फ़ोन रखकर एक एक दो पर कॉल कीजिए, और बताइए कि यह इलेक्ट्रिक गाड़ी है।"
    }
  ]
}
```

### Step 7 (optional): Make the sample callers again

You only need this if you change [sample_callers.json](sample_callers.json). It has Timbre 3 speak the callers' lines (341 characters, about ₹0.61).

**7a. Make the recordings** in a new folder, so the ones that come with this cookbook stay as they are:

**Windows:**

```powershell
python answer_ev_calls.py make-sample --out out/sample_callers
```

**Mac:**

```bash
python3 answer_ev_calls.py make-sample --out out/sample_callers
```

**You should see** one line per caller turn, ending `Saved 10 caller turns to ... Billable characters: 341`.

**7b. Answer the new recordings:**

**Windows:**

```powershell
python answer_ev_calls.py answer --audio out/sample_callers --out out/new_calls
```

**Mac:**

```bash
python3 answer_ev_calls.py answer --audio out/sample_callers --out out/new_calls
```

## Make it your own

### Fill in your chargers

Each station in [chargers.json](chargers.json) looks like this:

```json
{"id": "N01", "lat": 15.0036, "lon": 71.00279, "open": "24 hours",
 "name": {"hi-IN": "पीपल पार्किंग", "en-IN": "Peepal Parking"},
 "address": {"hi-IN": "रेलवे स्टेशन के पश्चिम गेट के सामने", "en-IN": "opposite the west gate of the railway station"},
 "chargers": [
   {"plug": "ccs2", "kw": 50, "status": "busy", "updated_minutes_ago": 2, "price_paise_per_unit": 1900, "free_in_minutes": 20}
 ]}
```

| Field | What to put |
|---|---|
| `lat`, `lon` | The map point, copied from any map app. |
| `open` | `"24 hours"`, or hours such as `"07:00-21:00"`, on the hour or half hour. The same every day. |
| `name`, `address` | In both languages, the way a person would say them. **Write numbers as words**: "the second gate", not "Gate 2". |
| `plug` | One of the eight names in [the table](#the-facts-behind-it). |
| `kw` | The power in kilowatts. It is not spoken. At one station, the faster of two free chargers wins. |
| `status` | `free`, `busy`, `broken` or `unknown`. |
| `updated_minutes_ago` | How long ago the status was last confirmed. |
| `free_in_minutes` | Only for `busy`: an estimate of when it will be free, or `null` if nobody knows. |
| `price_paise_per_unit` | The price of one unit in paise, so 1850 is ₹18.50. Use `null` if you don't know it. |

**A file like this goes out of date in minutes.** Use it to try the bot. For real callers, [connect a real charger service](#connect-a-real-charger-service).

**What the caller hears for each status:**

| Status | Age | What the bot says |
|---|---|---|
| `free` | Up to 10 minutes | It was free that many minutes ago, so expect no wait. |
| `busy` | Up to 10 minutes | It is in use, and the estimated wait, rounded up to 5 minutes. Without an estimate, it says it can't tell. |
| `free` or `busy` | 10 to 120 minutes | This information is old, and how old. |
| `unknown`, or anything older | | There is no recent information. |
| `broken` | | Never offered. |

**How the program chooses:** it leaves out chargers that don't fit, are broken, are more than 15 km away, or close within 30 minutes. Of the rest, the nearest free one wins. The bot offers one charger, then asks if the caller wants another. A nearer one that is busy with a known wait, or has old news, comes second. The limits are at the top of [answer_ev_calls.py](answer_ev_calls.py): `MAX_KM`, `FRESH_MINUTES`, `OLD_MINUTES` and `CLOSING_MINUTES`.

### Fill in your places and vehicles

**Places.** Each one in [places.json](places.json) has a map point, a name in both languages, and `aliases`: every way people say it, in Hindi and English letters. If two places share an alias, give both some `which` words, such as "west" and `पश्चिम`. The bot then asks which one.

**Vehicles.** Each one in [vehicles.json](vehicles.json) has a `class` (`car`, `two_wheeler` or `three_wheeler`), `aliases`, and `plugs`. **Copy the plugs from the maker's manual, not from memory.** If you aren't sure, leave the model out. The bot then asks the caller to read the label near the charging socket.

Then test your files for free with [Step 4](#step-4-test-it-for-free). Some checks in Step 4c use the sample's names, such as Civil Lines and Meghdoot, so change those in [check_replies.py](check_replies.py) and [test_phrases.json](test_phrases.json) too.

### Change what the bot says

Edit the sentences in [phone_lines.json](phone_lines.json), then run [Step 4c](#step-4-test-it-for-free). Keep these rules:

- **Keep the words in `{curly brackets}`.** The program fills them in, and stops if a sentence loses an address, a wait or the emergency number.
- **Keep "I am an AI assistant" (`मैं एक एआई असिस्टेंट हूँ`) in every greeting.** If you don't record calls, take out the sentence about recording.
- **Keep answers short.** Step 4c stops if one is longer than 60 words.
- **Keep the words "estimated" (`अनुमान`) and "old" (`पुरानी`)** in the status lines. The program stops without them.
- **Don't soften the danger lines.** Have your fire service or safety team approve any change.
- **Write numbers as words**, and change both languages together.

**The voices.** Write the name exactly as shown: Avinash, Shubham, Prakash, Devansh, Yashraj and Harshad are male, and Shivani, Lakshmi, Kalpana, Vasudha, Chetana, Riyaa and Tarika are female. The Hindi sentences are written for a woman (`नहीं बता सकती`), so change those verbs if you pick a male voice.

**Audio tags.** `<pauses>` adds a short silence, and `<slow>` slows down what follows. The full list is `<giggle>` `<laugh>` `<sigh>` `<exhales>` `<sniffles>` `<yawns>` `<coughs>` `<clears throat>` `<whispers>` `<shouting>` `<excited>` `<slow>` `<pauses>`. A helpline rarely needs more than those first two. Tags count as characters you pay for.

### Use your own recordings

1. Add a call to a copy of [sample_callers.json](sample_callers.json), with an `id` and one line of text per turn.
2. Record each turn and save it as `my_callers/THE_ID/turn_1.wav`, `turn_2.wav` and so on. Each must be 0.3 to 30 seconds. Only record people who have agreed to it.
3. Convert phone recordings with [ffmpeg](https://ffmpeg.org), a free tool. The command is the same on Windows and Mac: `ffmpeg -i turn_1.m4a -ac 1 -ar 24000 turn_1.wav`
4. Run `answer` with `--calls my_callers.json --audio my_callers`.

## Connect a real charger service

The program gets its chargers from one function, `get_stations()`. **Replace that function and nothing else.** It runs again for every answer, so callers hear the newest status.

Many charging networks share their data through **OCPI**, a common language for charger data. This version reads an OCPI 2.2.1 `locations` list. You need an agreement with the network, which gives you the address and the access header.

```python
LOCATIONS_URL = "https://YOUR-PARTNER/ocpi/2.2.1/locations"
OCPI_PLUGS = {"IEC_62196_T2_COMBO": "ccs2", "IEC_62196_T2": "type2", "CHADEMO": "chademo"}
OCPI_STATUS = {"AVAILABLE": "free", "CHARGING": "busy", "RESERVED": "busy", "UNKNOWN": "unknown"}


def get_stations(now: dt.datetime, path: Path = HERE / "spoken.json") -> list[dict]:
    import requests

    reply = requests.get(LOCATIONS_URL, headers={"Authorization": os.environ["OCPI_AUTH"]}, timeout=5)
    reply.raise_for_status()
    spoken = load_json(path)  # yours: name, address, open and prices for each location id, as they should be said
    stations = []
    for place in reply.json()["data"]:
        if place["id"] not in spoken:
            continue
        chargers = [{"plug": OCPI_PLUGS[c["standard"]], "kw": c.get("max_electric_power", 0) / 1000,
                     "status": OCPI_STATUS.get(evse["status"], "broken"),
                     "price_paise_per_unit": spoken[place["id"]].get("price_paise_per_unit"),
                     "updated_at": now, "free_at": None}
                    for evse in place.get("evses", []) for c in evse["connectors"]
                    if c["standard"] in OCPI_PLUGS and c.get("max_electric_power")]
        stations.append({"id": place["id"], "lat": float(place["coordinates"]["latitude"]),
                         "lon": float(place["coordinates"]["longitude"]), "chargers": chargers,
                         **{k: spoken[place["id"]][k] for k in ("name", "address", "open")}})
    return stations
```

- **`spoken.json` is yours to write.** OCPI has no Hindi address and no price in this list (prices are in separate tariffs). For each location id, give the `name`, `address`, `open` and `price_paise_per_unit`, in the same form as [chargers.json](chargers.json). A location without an entry is skipped.
- **OCPI has no wait time.** That is why `free_at` is `None`, and the bot says it can't tell how long the wait is. Fill it in only if your network sends an estimate.
- **`updated_at` is the time you asked.** OCPI's own `last_updated` is when the status last changed, so a charger that has been free all day would look old. If you keep a copy instead of asking each time, use the time that copy was last refreshed.
- **Leave out `GBT_DC` until the network confirms what it is.** Bharat DC-001 uses a GB/T plug at low voltage, and other GB/T chargers may not suit the same vehicles.
- **Long lists come in pages.** Follow the `Link` header, or keep a copy and refresh it every minute.

If the service is down or sends bad data, the bot passes the call to a person. The names come from the [OCPI 2.2.1 specification](https://github.com/ocpi/ocpi/blob/release-2.2.1-bugfixes/mod_locations.asciidoc), read on 25 Dec 2026. This function was tested with one made-up reply, **not** with a real network.

## Put it on a phone line

- **Connect your telephony provider.** Record each caller turn until about a second of silence, then run `transcribe`, `ask_evon` and `call.reply`, and play the sentence. Keep one `Call` object for each phone call.
- **Check for danger before you ask Evon.** `understand(text, lists)` does this in a moment, with no network. The `note` function in the program shows how.
- **Make the person real.** The program says "I am passing your call to a person" and marks the call `handed to a person`. It doesn't transfer anything. Connect it to staff who answer day and night, and change the sentence for any hours when nobody is there.
- **Follow up on danger.** The bot tells the caller to hang up and call 112. It can't call 112 itself. Send every call with `needs_help_now` to a person at once.
- **Record the fixed sentences once.** Greetings and danger lines never change, so play them from a file. They then work even if a service is down.

This was tested on recorded caller turns made with Timbre 3 voices, **not** on a phone line, with real callers or with background noise. A stopped vehicle, a low battery and a request for a person were checked only with typed text ([Step 4c](#step-4-test-it-for-free)).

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
| `Error: Set LLM_API_KEY in your .env file to your key for ...` | `LLM_BASE_URL` points at another AI provider, and your Gnani key is never sent there. | Put that provider's key in `LLM_API_KEY`, or set `LLM_BASE_URL` back to `https://api.vachana.ai/v1`. |
| `Error from the LLM (Evon or the model in LLM_BASE_URL): ...` | Evon, or the AI service in `LLM_BASE_URL`, refused the request. The rest of the line says why. | Check `GNANI_API_KEY`, or `LLM_API_KEY` and `LLM_BASE_URL`, in `.env`. Or use `--no-llm` for the sample calls ([Step 4b](#step-4-test-it-for-free)). |
| `.env.txt` instead of `.env` (Windows) | Notepad added `.txt` when saving. | Run `ren .env.txt .env` in the terminal. |
| `Evon is busy (...) on all 4 tries. This turn uses the program's rules only.` | Evon didn't answer, so the call went on without it. | Nothing for a single turn. If it keeps happening, wait a minute and run it again. |
| `Error: ... greeting in phone_lines.json must tell the caller they are talking to an AI, ...` | A greeting doesn't say it is an AI, or says it isn't. | Put back "I am an AI assistant" or `मैं एक एआई असिस्टेंट हूँ`. |
| `Error: The ... line 'status busy' in phone_lines.json must say the wait is an estimate` or `... must say the information is old` | A status line sounds surer than the data. | Put back "estimated" (`अनुमान`) or "old" (`पुरानी`). |
| `Error: The ... line '...' in phone_lines.json must contain {...}, so the caller hears it.` | A sentence lost its address, wait, emergency number or another fact. | Put the word in curly brackets back. |
| `Error: The ... line '...' in phone_lines.json has {...}, which the program can't fill in there.` or `has a curly bracket without its pair` | A word in curly brackets is misspelled or in the wrong sentence. | Compare with the file that came with this cookbook. |
| `Error: ... is missing.` after the name of a line, plug, station, place or vehicle | A sentence or name is empty in one language. | Add it. Compare with the other language. |
| `Error: ... has a number in digits. ...` | A sentence, name or address has a digit in it. | Write the number as a word. |
| `Error: ta-IN in phone_lines.json is not ready to use. ...` | You added a language the program can't say numbers in. | Use Hindi and English only. |
| `Error: fallback_language in phone_lines.json must be one of: ...` | It names a language that isn't in the file. | Use `hi-IN` or `en-IN`. |
| `Error: '...' (...) is not a voice this cookbook uses. ...` | A voice name is misspelled. | Copy a name from [the list](#change-what-the-bot-says). |
| `Error: Unknown audio tag(s) [...]` | A tag is misspelled or not supported. | Use only the [13 tags](#change-what-the-bot-says). |
| `Error: Station ...: unknown plug '...'` or `unknown status '...'` | A word the program doesn't know. | Use one from [the tables](#fill-in-your-chargers). |
| `Error: Station ...: open must be "24 hours" or like "07:00-21:00", ...` | The hours are written another way. | Use a 24-hour clock, on the hour or half hour. |
| `Error: Station ...: price_paise_per_unit must be a whole number of paise ...` | The price is in rupees, or in quotes. | Write ₹18.50 as `1850`. |
| `Error: Station ...: updated_minutes_ago must be a number of minutes, ...` (or `free_in_minutes`, `kw`, `lat and lon`) | A number is missing, negative or in quotes. | Write it like `20`, without quotes. |
| `Error: Station ... is in the list twice. Keep one.` | Two stations have the same `id`. | Change or remove one. |
| `Error: places.json: '...' is a name of ... and .... Give each one words under which, ...` | Two places share a name, and nothing tells them apart. | Add `which` words to both ([how](#fill-in-your-places-and-vehicles)). |
| `Error: ... needs at least one entry, and every id only once.` or `needs at least one alias, ...` | A place or vehicle is incomplete or repeated. | Fix the entry it names. |
| `Error: Vehicle ... in vehicles.json: class must be one of ...` | The `class` or a plug name is wrong. | Use the names in [the table](#the-facts-behind-it). |
| `Error: No place on the list fits '...'.` or `More than one place fits '...'.` | `find` needs one clear place. | Use a name from the message, such as "railway station west gate". |
| `Error: '...' is not in vehicles.json. ...` | `find` doesn't know that model. | Use a model from the file, or `--plug` instead. |
| `The charger list could not be read (...)` and the call goes to a person | `get_stations()` failed during a call. | Read the reason in brackets. Usually the service is down or sent something unexpected. |
| `Error: ... needs at least one call. Each id must be different, ...` or `Every call in ... needs at least one turn.` | Something is wrong in your callers file. | Compare it with [sample_callers.json](sample_callers.json). |
| `Error: Missing field '...' in an input file. ...` | A field is missing or misspelled. | Compare your file with the one that came with this cookbook. |
| `Error: ... is not valid JSON: ...` | A comma, quote or bracket is missing or extra. | Look at the line number in the message. A comma goes between items, but not after the last one. |
| `Error: ...turn_1.wav is missing. Run make-sample first.` | A call has no recording in the `--audio` folder. | Run [Step 7](#step-7-optional-make-the-sample-callers-again), or add the recording ([how](#use-your-own-recordings)). |
| `Error: turn_1.wav must be a 16-bit mono WAV at 24000 Hz. ...` or `is not a WAV file this program can read` | The recording is in another format. | Convert it with ffmpeg ([how](#use-your-own-recordings)). |
| `Error: ... Each turn must be 0.3 to 30 seconds.` | A recording is too short or too long. | Trim it, or split it at a pause. |
| `Error: ... is not saved as UTF-8. ...` | A program saved the file in another format. | Open it in Notepad, choose **Save as**, and pick **UTF-8** under Encoding. |
| `Error: ... must start with { and end with }, ...` | The file holds a bare list or a single value. | Compare it with the file that came with this cookbook. |
| `... is not a time like 18:30 ...` | The time after `--now` is written another way. | Use a 24-hour clock, such as `18:30`. |
| `Error: a check failed: ...` | [check_replies.py](check_replies.py) found a reply that breaks a rule. | The message says what the caller said and what the bot answered. Undo your last change, or fix it. |
| `Error: sample_callers is the sample that comes with this cookbook, so it was not replaced. ...` | You ran `make-sample` without `--out`. Nothing was charged. | Add `--out out/sample_callers`. |
| `Error: sample_evon_turns.json has no saved notes for ...` | You used `--no-llm` with a call that has none. | Run without `--no-llm`. |
| `Retrying (1 of 3): ...` | A service was busy for a moment. | Nothing. The program tries again by itself. |
| `Error: Could not reach the Timbre API: ...` or `Could not reach Prisma (...) on all 4 tries.` | The connection dropped. | Run the same command again. What is already paid for is reused. |
| Hindi looks like `à¤¹` in a file made with `>` (Windows) | PowerShell reads the program's text in an old format. | Run `[Console]::OutputEncoding = [Text.Encoding]::UTF8` first, in the same window. The files in `out/` are not affected. |
| The bot keeps asking for the place | The name isn't in [places.json](places.json), or Prisma spelled it another way. | Look at the `caller` line, and add that spelling to `aliases`. |

## How it works, in one picture

```mermaid
flowchart LR
  A[caller turn<br/>WAV] --> B[Prisma:<br/>words + language]
  B --> C{clear danger or<br/>stopped vehicle?}
  C -- yes --> X[call 112, or<br/>a person takes over]
  D -- danger --> Q[ask: are you in danger?]
  Q --> I
  C -- no --> D[Evon: one tool call<br/>danger, wants, place, plug, vehicle]
  D --> E{place and plug<br/>clear?}
  E -- no --> F[ask again,<br/>then a person]
  E -- yes --> G[get_stations:<br/>newest status]
  G --> H[fits, works, open,<br/>free, nearest]
  X --> I[Timbre 3 speaks]
  F --> I
  H --> I
```

Reading it left to right:

1. **Prisma** writes down the caller's words and works out the language.
2. **Clear danger or stopped vehicle?** Word rules decide this first, without waiting for Evon.
3. **Evon** turns the words into one tool call, `find_charger`, with whether there is danger, what the caller wants, the place, the plug and the vehicle.
4. **Place and plug clear?** The program finds them in the words by itself. Anything only Evon noted becomes a question, never an answer.
5. **get_stations** fetches the newest status of every charger.
6. **Fits, works, open, free, nearest:** fixed rules pick the charger.
7. **Timbre 3** speaks the sentence.

## For developers: how the code works

One file, [answer_ev_calls.py](answer_ev_calls.py). `Call` holds the whole conversation and uses no Gnani service, so you can test it without a key.

### Force one tool call, and trust none of its values

Evon gets the question the bot just asked and the caller's words, but no charger data and no earlier turns.

```python
response = llm.chat.completions.create(
    model=os.environ["LLM_MODEL"].strip(), temperature=0, max_tokens=150, **thinking_off(),
    messages=messages, tools=[TOOL], tool_choice="required")
```

`understand(text, lists)` reads the same words with regular expressions, and its findings win. Evon's values are used in three ways:

- **`danger`**, a true or false of its own, or **`stranded`** makes the bot ask one yes-or-no question, even if the rules found nothing. A caller can name a place and still be in danger, so this is noted apart from what the caller wants.
- **`place` or `vehicle`** is compared with the lists (`difflib`, 0.75 or closer). A match becomes "Are you near Civil Lines?" and needs a clear yes.
- **`price`, `another`, `repeat` and `person`** pick the reply when the rules find nothing.

Evon's `plug` is never used. It can fill in "Type 2" for a caller who only said "scooter". It can also write "not specified", or copy a whole sentence into `place`, so only short names that are really in the caller's words count.

### Check for danger one clause at a time

"No fire, just smoke" has a "no" in it. `danger_in()` splits the sentence and looks for a "no" in the same part as the danger word:

```python
if fire and not said_not and not LIGHT.search(clause) and not rx("fire brigade|फायर ब्रिगेड").search(clause):
    return "fire"
```

A denied danger word still gets the safety question once. `safety_answer()` then reads the reply:

- **A clear "no"** goes on with the search: "There is no danger, I just need a charger".
- **A "no" with another danger sign** leads to 112: "no fire, but smoke is coming".
- **Anything unclear**, such as silence, "I think so" or `पता नहीं` ("don't know"), gets one simpler question. A second unclear answer leads to 112.

### Be careful when Evon is silent

No word list knows every way to call for help. If Evon gives no answer, `unfamiliar()` counts the words that are not everyday helpline words, names or numbers. Two or more get the danger question:

```python
not noted and len(unfamiliar(text, self.lists)) >= 2
```

This asks many ordinary callers one extra question, so it is used only when Evon is down. Every "I didn't get that" also tells the caller to call 112 in danger.

### Never use a name from a sentence with a "no"

`said_or_ruled_out()` looks at each part of the sentence. In "CCS2 doesn't fit my car", CCS2 is ruled out for the rest of the call, unless the caller asks for it later. "I need Type 2, not CCS2" still gives Type 2. A place in such a sentence, or in "I left the airport", becomes a question: "Are you near the airport?"

`pick()` settles "which gate?" from a short natural sentence, such as "I'm standing on the west side". If the caller sounds unsure or adds a lot, the bot asks "Are you near the west gate?" first. "Wait a second" and "my scooter is old" pick nothing, and the question stays open.

### Match a yes or a no in full

`yes_or_no()` accepts a sentence only if it is made of listed phrases and nothing else. So `हाँ, क्यों नहीं` ("yes, why not") is a yes, and `नहीं नहीं, रुकिए` ("no no, wait") is neither.

### Never say more than the data knows

`state_of()` turns a status and its age into one of six states, and each state has its own sentence:

```python
if charger["status"] == "unknown" or age > OLD_MINUTES or age < -2:  # a time in the future can't be trusted
    return "unknown", 0
if age > FRESH_MINUTES:
    return f"old_{charger['status']}", math.ceil(age)
```

Distances are rounded up to the next half kilometre and waits up to the next 5 minutes. `load_lines()` refuses a status sentence that lost the word "estimated" or "old".

### Pay once

`Paid` saves each Prisma answer, Evon answer and sound clip in `--out`, under a key made from everything that was sent. A changed sentence makes a new key. Files are written to a `.part` file and then renamed, so a crash can't leave half a file. A dry run neither reads nor writes this store, so a beep is never replayed as speech.

### Commands and options

`find`: show the chargers for a place, and the bot's sentence.

| Option | Default | Meaning |
|---|---|---|
| `--place` | needed | An area or landmark, in quotes |
| `--plug` or `--vehicle` | one is needed | A plug name, or a model from `vehicles.json` |
| `--language` | `en-IN` | `en-IN` or `hi-IN` |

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
| `--out` | `out` | Where to save everything. Calls with other ids from earlier runs are kept |
| `--llm` / `--no-llm` | `--llm` | `--no-llm` replays the notes in `--replay` instead of asking Evon |
| `--replay` | `sample_evon_turns.json` | The saved notes used by `--no-llm` |
| `--fresh` | off | Pay again for everything, even what is already in `--out` |

`find` and `answer` also take `--chargers`, `--places`, `--vehicles` and `--lines` for your own files, and `--now` to pretend it is another time in India.

Defaults are found next to the script, so it runs from any folder.

## Privacy

A call says where someone is, and sometimes that they are alone and in trouble. Treat every call as sensitive.

**What leaves your computer:** Prisma gets each recording. Evon gets the caller's words. Timbre 3 gets the sentences to speak, including the place. Your charger, place and vehicle files are not sent anywhere.

**Numbers are hidden.** The helpline never needs a phone, card, OTP or ID number. If a caller says one, `hide_numbers()` replaces it with `[number hidden]` before Evon sees it and before the words are saved. It knows digits and number words in Hindi and English. It can miss an unusual way of saying a number, and **the sound recordings still contain it**.

**What stays in `out/`:** the recordings and the words. Limit who can open the folder, and delete it when you no longer need it.

**Before real callers,** ask a qualified person what notice and consent your callers need under the Digital Personal Data Protection Act, and how long you may keep recordings. The greeting says the call is recorded, which may not be enough on its own.

The city, the people, the vehicles and the chargers in this cookbook are made up. The numbers 112 and 1033 are real, so don't call them to test.

## Cost

The three sample calls, from the run in [Step 5](#step-5-answer-the-sample-calls-for-real):

| Service | Used | Cost |
|---|---|---|
| **Timbre 3** | 1,882 characters. The greeting is made once and used in all three calls. | ₹3.39 |
| **Prisma** | 27.2 seconds of audio | ₹0.15 |
| **Evon** | 9 requests, 6,511 input and 593 output tokens (a token is a small piece of text an AI model is billed by) | ₹0.12 |
| **Total** | | **about ₹3.66** |

`make-sample` uses 341 more Timbre characters (₹0.61). You don't need it for the sample calls.

The rates this cookbook uses:

| Service | What it does | Price |
|---|---|---|
| **Timbre 3** (`timbre-v3.0`) | Text to speech | ₹18 per 10,000 characters (₹1.80 per 1,000). Tags count as characters, angle brackets included. |
| **Prisma REST** (`prisma-v3.0`) | Speech to text from a file | ₹20 per hour of audio (about ₹0.33 a minute) |
| **Evon** (`evon-v3.5`) | AI writing | Per 1 million tokens: ₹14 input, ₹55 output, ₹4 cached input |

Rates are from [app.gnani.ai](https://app.gnani.ai) as of 25 Nov 2026 and can change, so check there before you plan a budget. On a real line, save the greetings and other fixed sentences as sound files and pay for them once.

> **Last tested:** 25 Dec 2026 with `prisma-v3.0`, `evon-v3.5` and `timbre-v3.0`, Python 3.14. Tested on recorded caller turns made with Timbre 3 voices, not on a live phone line. The Hindi was not reviewed by a native speaker.

## Next steps

Other cookbooks that build on this one:

- **Insurance claim status line**, the same call flow with a second check before anything private is said
- **Restaurant voice ordering by phone**, where Evon uses tools to build an order during a call
- **Hotel booking agent with LiveKit**, to talk to a bot live and interrupt it

<details>
<summary><strong>Full script</strong> (the whole of answer_ev_calls.py, for reading on the web)</summary>

```python answer_ev_calls.py
"""EV charging helpline voice bot: hears where you are, finds a free charger that fits, and says the address and wait.

Try the charger search (free, no key):
    python3 answer_ev_calls.py find --place "city hospital" --plug ccs2
Make the sample callers once (Timbre 3 voices three made-up callers):
    python3 answer_ev_calls.py make-sample
Answer the calls: Prisma hears each turn, Evon asks for the search, Timbre 3 speaks the reply:
    python3 answer_ev_calls.py answer
"""

from __future__ import annotations

import argparse
import datetime as dt
import difflib
import hashlib
import json
import math
import os
import re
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

INDIA = dt.timezone(dt.timedelta(hours=5, minutes=30))
EMERGENCY = "112"  # India's single emergency number
HIGHWAY = "1033"  # free help on national highways, day and night (NHAI)
MAX_KM = 15  # chargers farther than this are never offered
FRESH_MINUTES = 10  # up to this age a status counts as "now". Older ones are spoken as old
OLD_MINUTES = 120  # after this the bot says it doesn't know
CLOSING_MINUTES = 30  # a station that closes sooner than this counts as closed
STRANDED_PERCENT = 5  # with this much battery or less, a person takes over
LOW_PERCENT = 15  # with this much or less, the bot adds a warning
MAX_LOST = 3  # turns in a row the bot didn't understand, then a person takes over
PLUGS = ("ccs2", "type2", "chademo", "bharat_ac", "bharat_dc", "lev_dc", "lev_combo", "three_pin")
STATUSES = ("free", "busy", "broken", "unknown")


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
# Numbers, times and distances in words, by fixed rules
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
# Other spellings of the same numbers, including English numbers in Hindi script.
OTHER_SPELLINGS = {"o": 0, "oh": 0, "ज़ीरो": 0, "जीरो": 0, "सिफ़र": 0, "छः": 6, "छे": 6, "छै": 6, "पन्द्रह": 15,
                   "वन": 1, "टू": 2, "थ्री": 3, "फोर": 4, "फ़ाइव": 5, "फाइव": 5, "सिक्स": 6, "सेवन": 7, "एट": 8, "ऐट": 8,
                   "नाइन": 9, "टेन": 10}
ENGLISH_TENS = {"ट्वेंटी": 20, "थर्टी": 30, "फोर्टी": 40, "फिफ्टी": 50, "सिक्सटी": 60, "सेवेंटी": 70, "एटी": 80, "एट्टी": 80,
                "नाइंटी": 90, "नाइन्टी": 90}
CODES = ("hi-IN", "en-IN")


def number_words(n: int, code: str) -> str:
    """0 to 999: 'one hundred twenty' or 'एक सौ बीस'."""
    if not 0 <= n <= 999:
        raise ValueError(f"Can't say {n} in words. Use a number from 0 to 999.")
    if n >= 100:
        rest = f" {number_words(n % 100, code)}" if n % 100 else ""
        return f"{number_words(n // 100, code)} {'सौ' if code == 'hi-IN' else 'hundred'}{rest}"
    if code == "hi-IN":
        return HINDI_0_99[n]
    return ONES[n] if n < 20 else f"{TENS[n // 10]} {ONES[n % 10]}" if n % 10 else TENS[n // 10]


def digit_words(digits: str, code: str) -> str:
    return " ".join((HINDI_0_99 if code == "hi-IN" else ONES)[int(d)] for d in digits)


def price_words(paise: int, code: str) -> str:
    """1850 -> 'eighteen rupees fifty paise'."""
    rupees, rest = divmod(paise, 100)
    if code == "hi-IN":
        return f"{number_words(rupees, code)} रुपये" + (f" {number_words(rest, code)} पैसे" if rest else "")
    return f"{number_words(rupees, code)} rupee{'s' * (rupees != 1)}" + (f" {number_words(rest, code)} paise" if rest else "")


def distance_words(km: float, code: str) -> str:
    """Rounded up to the next half kilometre, so it never sounds nearer than it is."""
    halves = max(1, math.ceil(round(km, 3) * 2))
    whole, half = divmod(halves, 2)
    if code == "hi-IN":
        if halves == 1:
            return "आधे किलोमीटर से कम"
        special = {3: "डेढ़", 5: "ढाई"}.get(halves)
        return f"करीब {special or ('साढ़े ' if half else '') + number_words(whole, code)} किलोमीटर"
    if halves == 1:
        return "less than half a kilometre"
    return f"about {number_words(whole, code)}{' and a half' if half else ''} kilometre{'s' * (halves != 2)}"


def minutes_words(minutes: int, code: str) -> str:
    if minutes < 1:
        return "एक मिनट से कम" if code == "hi-IN" else "less than a minute"
    return f"{number_words(minutes, code)} " + ("मिनट" if code == "hi-IN" else f"minute{'s' * (minutes != 1)}")


def clock_words(minute: int, code: str) -> str:
    """Minutes after midnight, on the hour or half hour: 1350 -> 'half past ten at night' or 'रात साढ़े दस बजे'."""
    hour, half = divmod(minute % 1440, 60)
    twelve = hour % 12 or 12
    part = 0 if 4 <= hour < 12 else 1 if 12 <= hour < 16 else 2 if 16 <= hour < 20 else 3
    if code == "hi-IN":
        said = number_words(twelve, code) if not half else {1: "डेढ़", 2: "ढाई"}.get(twelve, f"साढ़े {number_words(twelve, code)}")
        return f"{('सुबह', 'दोपहर', 'शाम', 'रात')[part]} {said} बजे"
    said = f"half past {number_words(twelve, code)}" if half else number_words(twelve, code)
    return f"{said} {('in the morning', 'in the afternoon', 'in the evening', 'at night')[part]}"


# ---------------------------------------------------------------------------
# What the caller said. Rules only: when they find nothing, the bot asks again.
# ---------------------------------------------------------------------------
def plain(text: str) -> str:
    """One spelling for what people and Prisma write in several ways: nukta dots, nasal marks, Hindi digits."""
    text = unicodedata.normalize("NFD", text.lower()).replace("\u093c", "").replace("\u0901", "\u0902")
    text = re.sub("[\u200b-\u200d]", "", text).replace("छ:", "छः").replace("’", "'").replace("%", " percent ")
    return text.translate(str.maketrans("०१२३४५६७८९", "0123456789"))


TOKEN = re.compile(r"\d+(?:\.\d+)?|[\u0900-\u0963]+|[a-z']+")


def norm(text: str) -> str:
    """Lower case words with one space between them and no punctuation: every rule below reads this."""
    return " ".join(w.strip("'") for w in TOKEN.findall(plain(text)))


def rx(*phrases: str) -> re.Pattern:
    """Whole words or phrases, split by '|'. '~' stands for the rest of a word."""
    return re.compile("(?<![^ ])(?:" + plain("|".join(phrases)).replace("~", "[^ ]*") + ")(?![^ ])")


def made_of(text: str, phrases: re.Pattern) -> bool:
    """True if the whole sentence is these phrases and nothing else."""
    words = norm(text)
    return bool(words) and not phrases.sub("", words).strip()


NOT = rx("no|not|never|none|without|isn't|isnt|don't|dont|didn't|didnt|doesn't|doesnt|can't|cant|cannot|won't|wont|wasn't|wasnt|"
         "aren't|haven't|hasn't|नहीं|नही|ना|मत|बिना|नो|नॉट|nahi|nahin|nhi|mat|bina")
SPLIT = re.compile(r"[.,;!?।|\n]|(?<![^ ])(?:but|and|लेकिन|मगर|और|lekin|magar|aur)(?![^ ])")
SPLIT_MORE = re.compile(SPLIT.pattern + r"|(?<![^ ])(?:just|only|बस|bas)(?![^ ])")


def clauses(text: str, split: re.Pattern = SPLIT) -> list[str]:
    """The parts of a sentence. With SPLIT_MORE, 'no fire just smoke' has one part with a no and one without."""
    text = re.sub(r"(?<=\d)\.(?=\d)", "\u00b7", plain(text))  # 2.5 is one number, not two parts
    return [c for part in split.split(text) if (c := norm(part.replace("\u00b7", ".")))]


# --- Danger. A clear sign means 112 at once. An unclear one gets one yes-or-no question.
VEHICLE = rx("car|vehicle|scooter|scooty|bike|auto|rickshaw|battery|gaadi|gadi|ev|engine|गाड़ी|कार|स्कूटर|स्कूटी|बाइक|ऑटो|रिक्शा|ई रिक्शा|"
             "बैटरी|बैट्री|इंजन|वाहन")
FIRE = rx("smok~|fire|flames?|sparks?|sparking|burning|burnt|fumes|hissing|exploded|explosion|exploding|blast|melting|melted|swollen|swelling|bulging|(?:battery|बैटरी|बैट्री) .*(?:phool|phul|sooj|suj|फूल|सूज)|"
          "aag|dhuan|dhua|dhuaan|dhuwa|chingari|jal (?:rahi|raha|gayi|gaya)|jalne (?:ki|jaisi|wali)|धुआं|धुंआ|धुआ|धुएं|धुंए|आग|लपट~|चिंगारी~|जल रही|जल रहा|जल गई|जल गया|"
          "जलने (?:की|जैसी|वाली|लगी|लगा)|स्मोक|फायर|स्पार्क~|ब्लास्ट|फट गई|फट गया|phat ga~|phat chuk~|burst|फूल गई|फूली हुई|पिघल~|pighl~|pighal~")
WATER = rx("flooded|submerged|under ?water|waterlogged|(?:got |went |gone |came |come |is )?(?:in|into|inside) (?:the )?water|"
           "water (?:has |have |had )?(?:entered|entering)|(?:paani|pani|पानी) .*(?:battery|बैटरी|motor|मोटर) .*(?:chala|gaya|ghus~|चला|गया|घुस~)|water (?:has |have |had )?(?:got |went |gone |came |come |is )?(?:in|into|inside)|full of water|"
           "डूब~|बाढ़|पानी में|पानी भर~|पानी घुस~|पानी चला~|अंदर पानी|पानी अंदर|doob~|pani (?:mein|me|bhar~|ghus~|chala)")
# These hold a "no" and are still a clear sign: "he is not breathing" denies nothing.
NOT_WELL = rx("no way out|(?:saans|sans|साँस|सांस|breath~) (?:[^ ]+ ){0,4}?(?:taklif|takleef|dikkat|problem|pareshani|तकलीफ|तकलीफ़|दिक्कत|परेशानी|मुश्किल|mushkil)|(?:trouble|difficulty|problem|hard|struggling) (?:[^ ]+ ){0,2}?breath~|(?:can't|cannot|unable to|not able to|couldn't) (?:get out|come out|get off|see|move|open the door|control|stop)|(?:bahar|बाहर) (?:nahi|नहीं) (?:nikal|aa|निकल|आ)~|(?:darwaza|door|दरवाज़ा) .*(?:nahi|नहीं|not|won't) (?:khul|open|खुल)~|(?:not|isn't|won't|can't|doesn't|stopped|cannot) (?:feeling )?(?:well|breath~|responding|talking|waking|wake|stand(?: up)?$|feel (?:my|his|her)~)|(?:saans|saas|सांस) (?:nahi|nahin|नहीं)~|"
              "(?:hosh|होश) (?:mein |में )?(?:nahi|नहीं)|(?:uth|उठ) (?:nahi|नहीं) (?:rah|रह|pa|पा)~|(?:hil|हिल|bol|बोल) (?:nahi|नहीं) (?:rahe|रहे|pa|पा)~")
ILL = ("lying on the|passed out|seizure|bitten|snake|saanp|सांप|काट लिया|kaat liya|"
       "saans (?:phool|ruk)~|सांस (?:फूल|रुक)~|(?:seene|sine|chest|सीने|छाती) .*(?:dard|दर्द|pain)|daura pad~|दौरा पड़~|"
       "madad bhej~|मदद भेज~|send (?:someone|help|somebody)|bachao|बचाओ|help help|save me|save us")
CRASH = ("hit (?:me|us|my|our|a|the|by|from)|(?:truck|bus|car|bike|lorry|van|scooter) .*(?:hit|rammed|knocked|ran over|ran into)|run over|knocked (?:me|us|down)|collision|collided|"
         "overturn~|flipped|rolled over|turned over|upside down|(?:fell|fallen|gone|slid|gir|गिर|जा गिर) .*(?:ditch|river|canal|pit|drain|nadi|nahar|gaddh~|khai|naal~|नदी|नहर|गड्ढ~|खाई|नाल~)|"
         "(?:ditch|river|canal|pit|drain|nadi|nahar|gaddh~|khai|naal~|नदी|नहर|गड्ढ~|खाई|नाल~) .*(?:fell|gir|गिर)|palat ga~|पलट ग~|takkar|टक्कर|(?:fell|fallen|falling|gir|गिर) (?:on|onto) (?:the |my |our )?(?:car|vehicle|scooter|us|me|him|her)|(?:ke upar|के ऊपर|मेरे ऊपर|mere upar) (?:gir|गिर)|thok (?:diya|di|gaya)|ठोक (?:दिया|दी|गया)|भिड़ ग~|bhid ga~|kuchal~|कुचल~")
UNSAFE = rx(ILL + "|" + CRASH + "|scared|afraid|frightened|follow(?:ing|ed) me|attack~|robbed|threaten~|harass~|"
            "accident|crash|crashed|hurt|injured|bleeding|unconscious|emergency|help me please|"
            "shock|shocked|electrocuted|electric current|trapped|locked (?:in|inside)|can't breathe|chest pain|heart attack|faint~|collapsed|"
            "(?:not |isn't )(?:feeling )?(?:well|breathing)|surrounded|weapon|knife|gun|"
            "शॉक|बिजली का झटका|झटका लग~|(?:करंट|current|शॉक|shock) (?:ल~|आ~|मार~|lag~|maar~|aa raha)|jhatka lag~|गिर पड़~|दब गय~|dab ga~|डंडा|danda|मारने|मारेगा|मारेंगे|पीट~|टकरा~|takra~|chaaku|तोड़ दू~|(?:बच्चा|बच्ची|bachcha|child|baby|kid) .*(?:बंद|band|locked|inside)|तबीयत~|तबियत~|सीने में दर्द|"
            "सांस नहीं|घेर~|gher~|गुंडे|गुंडा|gunde|चाकू|बंदूक|chaku|अंदर बंद|अंदर फंस~|andar band|andar phas~|"
            "डर|डरी|डरा|पीछा कर~|हमला|लूट~|छेड़~|धमक~|एक्सीडेंट|एक्सीडेन्ट|दुर्घटना|चोट|घायल|खून|बेहोश|इमरजेंसी|"
            "dar lag|darr|peecha kar|chot|khoon|behosh")
SAFE, NOT_SAFE = rx("safe|सुरक्षित|सेफ"), rx("unsafe|असुरक्षित|अनसेफ")
MAYBE = rx("hot|heating|overheat~|smell|water|wet|fire brigade|ambulance|police|alone|गरम|गर्म|गंध|बदबू|बू|पानी|भीग~|अकेली|अकेला|फायर ब्रिगेड|"
           "एम्बुलेंस|पुलिस|सुनसान|महक|mehak|झुनझुन~|jhunjhun~|tingl~|strange|odour|odor|chemical|अजीब|सीटी|ajeeb|(?:तार|wire|wires|cable|केबल) (?:कट~|cut|खुल~|नंग~|exposed|broken|टूट~)|exposed|copper|कॉपर|garam|badbu|akeli|sunsaan|danger~|ख़तरा|खतरे|khatra|"
           "leak~|jalan|जलन|burns?|headache|liquid|vapou?r|steam|bhaap|भाप|लीक~|रिस र~|ris rah~|gas|गैस|pop|popping|banging|crackling|buzzing|phat phat|फट फट|पट पट|pat pat|chat chat|चट चट|"
           "drunk|sharabi|शराबी|नशे|nashe|stranger~|pareshan|परेशान|badtam~|बदतमीज़~|dhamk~|(?:haath|हाथ) (?:pakad|पकड़)~|not letting|won't let|नहीं दे रहे|nahi de rahe|chasing|chase|ghus~|घुस~|snatch~|chheen~|छीन~|"
           "pain|dard|दर्द|dizzy|chakkar|चक्कर|vomit~|ulti|उल्टी|breath~|breathe|asthma|inhaler|दमा|pregnant|labour|दौरा|daura|unwell|help me|help us|"
           "brakes?|steering|accelerator|एक्सीलेटर|(?:leg|arm|foot|hand|finger|haath|pair|हाथ|पैर|उँगली) (?:is |are )?(?:stuck|jammed|caught|phans~|fas~|phas~|फंस~|अटक~)|skidded|ब्रेक|स्टीयरिंग|thermal|runaway|high voltage (?:warning|alert|error|light)|temperature|warning|flood~|वॉर्निंग|(?:lock|लॉक|locked|trap) (?:ho|हो|in|mein|में|inside|myself|me|us)|locked|phans~ hu~|फंसे हुए")
# Words that sound alarming and are not: a hot coffee, drinking water, a headache of an app. They are taken out first.
HARMLESS = rx("charging gun|(?:price|prices|rate|rates|market|app|share|shares|ऐप) .*?crash~|(?:accident|एक्सीडेंट) (?:wal[aei]|वाल[ाेी]) (?:chowk|jagah|mod|चौक|जगह|मोड़)|(?:rate|price|prices|kimat|रेट|दाम|कीमत) .*?(?:aag|आग) (?:laga|lagi|लगा|लगी)~|help (?:me|us) (?:find|get|locate|choose|with|book)|(?:charger|gate|car park|parking|चार्जर|गेट) (?:is )?(?:locked|lock|लॉक)|(?:brakes?|steering|ब्रेक) (?:theek|ठीक|fine|ok)|(?:is|was|such) a pain|steam engine|police (?:checking|patrol)|(?:app|charger|screen|machine|website|server|network|card|ऐप|चार्जर|स्क्रीन|मशीन) (?:is |are )?not (?:responding|talking)|(?:drinking|cold|mineral|water) (?:water|bottle|bottles|tank|cooler|tap|park)|(?:peene ka|पीने का|thanda|ठंडा) (?:paani|pani|पानी)|(?:paani|pani|पानी) (?:ki|की) (?:tanki|टंकी|bottle|botal|बोतल)|"
              "(?:paani|pani|पानी|water) (?:ka |का )?(?:bhi |भी )?(?:mil~|मिल~|available|there|facility|intezaam|इंतज़ाम)|(?:need|want|buy|get|have|some|drink) (?:some |a )?water|"
              "(?:hot|garam|गरम|गर्म) (?:coffee|tea|chai|food|khana|water|meal|weather|day|sun|चाय|कॉफी|खाना|मौसम|summer|afternoon)|(?:weather|mausam|मौसम|day|outside|sun|today) .*?(?:hot|garam|गरम|गर्म)|(?:hot|garam|गरम) (?:outside|today|here)|"
              "smoking|non smoking|smoke (?:a cigarette|there|here|area|zone)|cigarette~|सिगरेट|स्मोकिंग|(?:petrol|gas|cng|सीएनजी|गैस|पेट्रोल) (?:gas |गैस )?(?:pump|station|bunk|agency|पंप|स्टेशन|एजेंसी)|"
              "(?:sar|sir|सर|सिर) ?(?:dard|दर्द) (?:kar|कर|hai|है|ban)~|(?:aapki|apki|आपकी|your|meri|मेरी) (?:awaaz|awaz|आवाज़|voice)|(?:near|opposite|behind|beside) (?:the )?(?:police|fire|ambulance)~|"
              "(?:police|पुलिस) (?:station|thana|chowki|थाना|थाने|चौकी|स्टेशन)|thermal (?:mug|flask)|price crash|gas mask|bachao (?:andolan)|pop up|popping (?:up|in|by)|strange (?:app|question|request)|temperature (?:today|outside)|"
              "(?:lake|river) water|water (?:sports|view)|hit (?:the road|by traffic|a traffic|the button)|power bank .*")
SOUND = rx("awaaz|awaz|आवाज़|आवाज|noise|noises|sound|sounds")
STILL_BURNS = rx("बुझ~|bujh~|put (?:it |the fire )?out|stop~|रुक~")  # "the fire won't go out" is not "no fire"
LIGHT = rx("light|lamp|लाइट|बत्ती|लैंप|रोड|सड़क|road")  # a lamp that is on, or water on the road: ask first
STATION = rx("(?:station|स्टेशन) (?:batao|bataiye|bata|chahiye|dhundh~|dhoondh~|बताओ|बताइए|बता|चाहिए|ढूँढ~|ढूंढ~)|(?:one more|another|other|next|this|any|nearest|closest|दूसरा|दूसरे|कोई|charging|charge|fire|police|petrol|gas|metro|power|ev|चार्जिंग|चार्ज|फायर|पुलिस|पेट्रोल|गैस|मेट्रो|पावर|बिजली|ईवी) (?:station|स्टेशन)")


def danger_in(text: str) -> str:
    """'fire', 'unsafe', 'ask' or ''. Saying there is no smoke still gets the question, because a miss costs more."""
    found = ""
    whole = HARMLESS.sub("#", STATION.sub("#", norm(text)))
    for clause in clauses(text, SPLIT_MORE):
        clause = HARMLESS.sub("#", STATION.sub("#", clause))
        said_not = NOT.search(clause) and not STILL_BURNS.search(clause)
        if NOT_WELL.search(clause) or NOT_SAFE.search(clause) or (SAFE.search(clause) and NOT.search(clause)):
            return "unsafe"  # "don't feel safe" and "safe nahi lag raha" hold a no, but they are not a denial
        fire, water = FIRE.search(clause), WATER.search(clause)
        if fire and not said_not and not LIGHT.search(clause) and not rx("fire brigade|फायर ब्रिगेड").search(clause):
            return "fire"
        if water and not said_not and not LIGHT.search(clause) and VEHICLE.search(whole):
            return "fire"
        if UNSAFE.search(clause) and not said_not:
            return "unsafe"
        if fire or water or UNSAFE.search(clause) or MAYBE.search(clause) or (
                rx("not moving").search(clause) and not VEHICLE.search(whole)) or (
                SOUND.search(clause) and (VEHICLE.search(clause) or CHARGER.search(clause))):
            found = "ask"
    return found


# --- Can the vehicle still move?
EMPTY = rx("बैठ ग~|बैठ चुकी|baith ga~|dead|empty|finished|drained|died|flat|gone|zero|khatam|khatm|खत्म|ख़त्म|डेड|ज़ीरो|शून्य|खाली हो~")
ABOUT_BATTERY = rx("battery|बैटरी|बैट्री")
NO_CHARGE = re.compile(rx("zero (?:range|charge)|ज़ीरो (?:रेंज|चार्ज)").pattern + "|" + rx("charge|range|चार्ज|रेंज").pattern + ".*?" + rx("gone|over|finished|zero|ज़ीरो|khatam|khatm|खत्म").pattern)
STOPPED = re.compile(rx("car|vehicle|scooter|scooty|bike|auto|rickshaw|gaadi|gadi|गाड़ी|कार|स्कूटर|स्कूटी|बाइक|ऑटो|रिक्शा").pattern + ".*?" + rx(
    "stopped(?! charging)|died|stalled|broke down|broken down|won't (?:move|start|go|run|drive)|wont (?:move|start|go|run|drive)|"
    "come to a halt|came to a halt|conked~|(?:refuse|refuses|refusing) to (?:move|start)|जवाब दे दिया|jawab de diya|not (?:moving|starting|running)|(?:doesn't|isn't|can't) (?:move|moving|start|starting|run|running)|"
    "band ho~|band pad~|ruk ga~|nahi chal~|chal nahi~|(?:on|start|chalu|ऑन|स्टार्ट|चालू|move) (?:hi |ही )?(?:nahi~|नहीं~)|(?:nahi|नहीं) (?:hil~|हिल~)|(?:hil|हिल) (?:nahi~|नहीं~)|(?:aage|आगे) .*(?:nahi~|नहीं~)|बंद हो~|बंद पड़~|रुक ग~|नहीं चल~|चल नहीं~|ठप").pattern)
STRANDED = rx("stranded|(?:ran|run|running) out of (?:charge|battery|range|power)|out of (?:charge|battery|range)|tow|towing|टो|टोइंग")
STUCK = rx("stuck|breakdown|फंस~|अटक~|phas~|phans~|fas gay~|atak~|खराब हो~|kharab ho~|held up|धक्का~|dhakka~|ruka hua|रुका हुआ|रुकी हुई")
PHONE = rx("phone|mobile|laptop|power bank|फ़ोन|मोबाइल|लैपटॉप|पावर बैंक")  # "my phone battery is dead" is not about the vehicle
OFFER = rx("discount|cashback|off|gst|tax|offer|commission|डिस्काउंट|छूट|कैशबैक|जीएसटी|ऑफर|टैक्स|chhoot")
TRAFFIC = rx("(?:traffic|ट्रैफिक|ट्रैफ़िक|jam|जाम)(?: jam| जाम)? (?:in|mein|me|में) [^ ]+|stuck in (?:the |a |heavy )?(?:traffic|jam|meeting|work|queue)")
TROUBLE = rx("problem|trouble|issue|प्रॉब्लम|दिक्कत|परेशानी|खराबी|dikkat")
CHARGER = rx("charger|चार्जर|चार्जिंग")
PERCENT = rx("percent|per cent|परसेंट|पर्सेंट|परसेन्ट|प्रतिशत|फ़ीसदी|फीसद|parsent|persent|pratishat")
ROMAN = {w: n for n, w in enumerate("zero ek do teen char paanch chhe saat aath nau das".split())} | {"panch": 5, "che": 6, "chaar": 4}
VALUES = {plain(w): n for n, w in enumerate(HINDI_0_99)} | {w: n for n, w in enumerate(ONES)} \
    | {w: n * 10 for n, w in enumerate(TENS) if w} | {plain(w): n for w, n in (OTHER_SPELLINGS | ENGLISH_TENS).items()} | ROMAN
TENS_WORDS = {w for w in TENS if w} | {plain(w) for w in ENGLISH_TENS}


def number_before(words: list[str]) -> float | None:
    """The number these words end with: ['twenty', 'five'] is 25, never 5."""
    if not words:
        return None
    if re.fullmatch(r"\d+(?:\.\d+)?", words[-1]):
        return float(words[-1])
    value = VALUES.get(words[-1])
    if value is not None and len(words) > 1 and 0 < value < 10 and words[-2] in TENS_WORDS:
        value += VALUES[words[-2]]
    return value


def battery_percent(text: str) -> float | None:
    """The lowest battery level said as a percent. 'Charge up to 80 percent' is a wish, not a level, but 80 is harmless."""
    levels = []
    for words in clauses(text):
        if OFFER.search(words) or about_phone(words):
            continue  # "5 percent discount"
        here = []
        for match in PERCENT.finditer(words):
            before = words[:match.start()].split()
            value = number_before(before)
            if value is None:
                continue
            if len(before) > 2 and before[-2] in ("to", "or", "या", "से", "se") and (low := number_before(before[:-2])) is not None:
                here.append(low)
            here.append(value)
        if len(here) == 2 and here[1] - here[0] > 20 and rx("to|से|se|तक|tak").search(words):
            continue  # "I charge from 5 to 80 percent" is a habit, not the level now
        levels += here
    return min(levels, default=None)


def about_phone(clause: str) -> bool:
    return bool(PHONE.search(clause)) and not VEHICLE.search(ABOUT_BATTERY.sub("", clause))


def movement_in(text: str) -> str:
    """'stranded', 'ask' or ''."""
    level = battery_percent(text)
    if level is not None and level <= STRANDED_PERCENT:
        return "stranded"
    found = ""
    for clause in clauses(text):
        clause = TRAFFIC.sub("#", clause)
        if about_phone(clause):
            continue
        for pattern in PLUG_WORDS.values():  # "AC double zero one" isn't a battery at zero
            clause = pattern.sub("plug", clause)
        negated = NOT.search(clause)
        if stopped := STOPPED.search(clause):
            if not CHARGER.search(stopped[0]):
                return "stranded"
            found = "ask"  # "I plugged the car in and the charger stopped"
        if STRANDED.search(clause) or NO_CHARGE.search(clause) or (ABOUT_BATTERY.search(clause) and EMPTY.search(clause)):
            if not negated:
                return "stranded"
            found = "ask"
        if TROUBLE.search(clause) and VEHICLE.search(clause) and not CHARGER.search(clause):
            found = "ask"
        if STUCK.search(clause) and not (CHARGER.search(clause) and not rx("stuck|फंस~|phas~").search(clause)):
            found = "ask"
    return found


# --- Yes, no, goodbye: the whole sentence must be made of these phrases.
YES = rx("yes please|please do|go ahead|वही चाहिए|wahi chahiye|yes|yeah|yep|yup|ya|right|that's right|that is right|correct|that's correct|sure|exactly|of course|it is|it can|"
         "जी|हाँ|हां|हा|बिल्कुल|बिलकुल|सही|सही है|सही बात है|ठीक|ठीक है|क्यों नहीं|यस|haan|han|haa|ji|sahi|sahi hai|bilkul|चल सकती है|चल सकता है")
OKAY = rx("चलिए|चलो|भाई|भैया|bhai|bhaiya|अब|ok|okay|ओके|अच्छा|sir|madam|सर|मैडम|theek hai|thik hai")
NO = rx("no|nope|nah|not at all|जी नहीं|नहीं|नही|नहीं है|नहीं जी|बिल्कुल नहीं|बिलकुल नहीं|रहने दो|रहने दीजिए|rehne do|not required|not needed|that will not be required|ऐसा नहीं है|ऐसा कुछ नहीं|ऐसा कुछ नहीं है|कुछ नहीं|कुछ नहीं है|नो|"
        "nahi|nahin|nhi|nahi hai|bilkul nahi|ज़रूरत नहीं|ज़रूरत नहीं है|अभी ज़रूरत नहीं है|ज़रूरत नहीं पड़ेगी|उसकी ज़रूरत नहीं पड़ेगी|उसकी ज़रूरत नहीं है|zarurat nahi|it isn't|it's not|it can't|there isn't|सही नहीं है|नहीं चल सकती|नहीं चल सकता|गलत|गलत है|wrong")
ALL_FINE = rx("सब ठीक है|सब ठीक|मैं ठीक हूँ|गाड़ी ठीक है|everything is fine|everything's fine|all fine|i'm fine|i am fine|i'm safe|i am safe|all good|sab theek hai")
BYE = rx("bye|bye bye|goodbye|good bye|thank you|thanks|thank you (?:so|very) much|thanks a lot|that's all|that is all|that's it|that will be all|"
         "nothing|nothing else|have a (?:nice|good) day|धन्यवाद|शुक्रिया|थैंक यू|थैंक्यू|थैंक्स|अलविदा|बाय|बाय बाय|नमस्ते|नमस्कार|बस|बस इतना ही|इतना ही|"
         "फिर मिलते हैं|और कुछ नहीं|कुछ नहीं|कुछ नहीं चाहिए|बहुत धन्यवाद|बहुत बहुत धन्यवाद|रखता हूँ|रखती हूँ|रखता हूँ (?:अब )?फ़ोन|फ़ोन रखता हूँ|फ़ोन रखती हूँ|dhanyavad|dhanyawad|shukriya|bas")
HELLO = rx("नमस्ते|नमस्कार|hello|hi|हैलो|हेलो")


def longest(pattern: re.Pattern) -> re.Pattern:
    """Try long phrases before short ones, so 'बिल्कुल नहीं' isn't read as 'बिल्कुल' plus a rest."""
    head, body, tail = re.fullmatch(r"(\(\?<!\[\^ \]\)\(\?:)(.*)(\)\(\?!\[\^ \]\))", pattern.pattern).groups()
    return re.compile(head + "|".join(sorted(re.split(r"\|(?![^(]*\))", body), key=len, reverse=True)) + tail)


YES, NO, BYE = longest(YES), longest(NO), longest(BYE)
CLOSERS = re.compile("|".join(p.pattern for p in (BYE, NO, YES, OKAY)))
YES_OR_OKAY = re.compile(f"{YES.pattern}|{OKAY.pattern}")
NO_OR_FINE = re.compile(f"{ALL_FINE.pattern}|{NO.pattern}|{OKAY.pattern}")


def yes_or_no(text: str) -> str:
    """'yes' or 'no' only for a sentence that is nothing else. Anything longer is '', and the bot asks or plays safe."""
    if made_of(text, NO_OR_FINE) and (NO.search(norm(text)) or ALL_FINE.search(norm(text))):
        return "no"
    if made_of(text, YES_OR_OKAY) and YES.search(norm(text)):
        return "yes"
    return ""


def is_goodbye(text: str) -> bool:
    words = norm(text)
    return "?" not in text and made_of(text, CLOSERS) and bool(BYE.search(words)) and not made_of(text, HELLO)


# --- The answer to "is there smoke, fire or any danger?"
LEADING_NO = re.compile(rx("no|nope|nah|na|nahi|nahin|nhi|ji|arre|are|bhai|bhaiya|sir|madam|नहीं|नही|नो|जी|अरे|भाई|भैया|सर|मैडम").pattern + r"(?: |$)")
NONE = re.compile(NOT.pattern + "|" + rx("nothing|nobody|no one|none|nor|neither|nowhere").pattern)
FINE = rx("(?:everything|everyone|everybody|all|we|i|we're|i'm|everything's|all's|car|scooter|it|it's|that's|things|vehicle|battery|bike|auto|sab|sabhi|main|mai|hum|gaadi|gadi|kuch|"
          "सब|सभी|मैं|हम|गाड़ी|कार|स्कूटर|बैटरी|ऑटो|बाइक) (?:[^ ]+ ){0,2}?(?:fine|ok|okay|good|alright|right|safe|normal|perfect|theek|thik|sahi|badhiya|ठीक|सही|सुरक्षित|सेफ|बढ़िया|नॉर्मल|ओके)")
NOT_FINE = rx("nothing (?:is )?(?:fine|ok|okay|good|alright|right)|(?:not|isn't|aren't|don't feel|never) (?:[^ ]+ )?(?:ok|okay|fine|good|alright|right|normal)|(?:theek|thik|sahi|ठीक|सही|अच्छा|accha) (?:nahi|nahin|नहीं)")
HURT = rx("phas~|phans~|phase|फँस~|फंस~|trapped|(?:beech|बीच|middle) (?:[^ ]+ ){0,3}?(?:highway|road|sadak|हाईवे|रोड|सड़क)|(?:highway|road|sadak|हाईवे|रोड|सड़क) ke beech|(?:हाईवे|रोड|सड़क) के बीच|fell|fallen|falling|hurt|injured|collapsed|shock|help~|(?:leg|legs|foot|hand|arm|finger|pair|per|haath|hath|ungli|पैर|हाथ|उँगली|उंगली) .*(?:stuck|trapped|phas~|fas~|फँस~|फंस~)|"
          "gir (?:ga~|pad~)|गिर (?:ग~|पड़~)|jhatka|झटका|chot|चोट|madad|मदद")  # after a no, these words are asked about again
A_LITTLE = rx("exactly|completely|entirely|poori tarah|पूरी तरह|much|a lot|lot|too|anymore|any more|zyada|jyada|ज़्यादा|thoda|थोड़ा|थोड़ी|little|slight~|bit|halka|halki|हल्का|हल्की|abhi tak|yet|अब")  # "not much smoke" is still smoke
NO_NOUN = rx("is|are|was|has|it|there|there's|i|my|he|she|we|they|the|this|but|see|please|main|mera|yahan|यहाँ|मेरा|मैं")
LIST_WORD = rx("or|nor|any|anything|and|ya|kuch|koi|wagairah|etc|aisa|aisi|na|या|कुछ|कोई|वगैरह|ऐसा|ऐसी|न|ना|और")


NEITHER = re.compile(plain(r"(?<![^ ,])(?:na|न|ना) (?=(?:koi |कोई )?(?:aag|dhua|dhuan|dhuaan|paani|pani|khatra|badbu|chingari|jalne|आग|धुआँ|पानी|ख़तरा|खतरा|बदबू|चिंगारी|जलने))"), re.I)
BUT = rx("but|however|though|lekin|magar|लेकिन|मगर|बट|(?:hai|hain|hoon|nahi|theek|है|हैं|हूँ|नहीं|ठीक) (?:par|पर)")


def after_no(text: str) -> str:
    """What follows an opening no: 'no there is smoke' leaves 'there is smoke'. The 'no' of 'no smoke' stays, because it denies the smoke."""
    if len(NEITHER.findall(plain(text))) > 1:  # "na aag hai na dhuan": neither fire nor smoke
        text = NEITHER.sub("no ", plain(text))
    text = plain(text).strip()
    while True:
        words = norm(text)
        first = LEADING_NO.match(words)
        if not first or UNSURE.match(words):  # "no idea" is not a no
            return text
        rest = words[first.end():]
        sign = signs_in(rest)
        if first[0].strip() in ("no", "नो") and sign and not NO_NOUN.search(rest[:sign[0][0]]):
            return text
        text = re.sub(r"^\W*" + re.escape(first[0].strip()) + r"\W*", "", text, count=1)


def signs_in(clause: str) -> list[tuple[int, int]]:
    """Where a clause names a danger. Words that touch, such as 'burning smell', are one sign."""
    clause, spans = HARMLESS.sub(lambda m: "#" * len(m[0]), clause), []
    for start, end in sorted(m.span() for p in (FIRE, WATER, UNSAFE, MAYBE, TROUBLE) for m in p.finditer(clause)):
        if spans and start <= spans[-1][1] + 1:
            spans[-1] = (spans[-1][0], max(end, spans[-1][1]))
        else:
            spans.append((start, end))
    return spans


def no_then(clause: str) -> list[str]:
    """'paani nahi gaya par battery garam hai' in two: 'par' is 'but' after a no, and 'on' anywhere else."""
    said_no = NONE.search(clause)
    cut = said_no and re.compile(r" (?:par|पर|pe) ").search(clause, said_no.end() - 1)
    return [clause[:cut.start()], clause[cut.end():]] if cut else [clause]


def denied(part: str, signs: list[tuple[int, int]]) -> bool:
    """One no covers one sign, or a list with the no at either end: 'no smoke or fire', 'धुआँ आग कुछ नहीं'."""
    nos = [m.start() for m in NONE.finditer(part)]
    return len(signs) <= len(nos) or (bool(LIST_WORD.search(part)) and (nos[0] < signs[0][0] or nos[-1] > signs[-1][0]))


def safety_answer(text: str) -> str:
    """'no', 'danger' or 'unclear'. A no to one sign never hides another: 'no fire, but smoke is coming' is danger."""
    rest, found = after_no(text), set()
    if len(norm(rest)) < len(norm(text)):
        found.add("no")
    parts = [half for part in clauses(rest, SPLIT_MORE) for half in no_then(part)]
    for i, part in enumerate(parts):
        signs, said_no = signs_in(part), NONE.search(part)
        answer = yes_or_no(part)
        if answer:
            found.add(answer)
        elif NOT_WELL.search(part) or NOT_SAFE.search(part) or NOT_FINE.search(part) or (signs and said_no and STILL_BURNS.search(part)):
            return "danger"
        elif SAFE.search(part) and said_no:
            return "danger"  # "I'm not safe"
        elif HURT.search(part) and not said_no and danger_in(part) in ("fire", "unsafe"):
            return "danger"
        elif UNSURE.search(part) or HURT.search(part):
            found.add("unclear")
        elif said_no and signs:
            found.add("no" if denied(part, signs) and not A_LITTLE.search(part) else "unclear")
        elif said_no or FINE.search(part):
            found.add("unclear" if A_LITTLE.search(part) and len(part.split()) < 4 else "no")
        elif signs:
            bare = not re.sub("[# ]", "", LIST_WORD.sub("", "".join(c for k, c in enumerate(part) if not any(a <= k < b for a, b in signs))))
            later, earlier = " ".join(parts[i + 1:]), " ".join(parts[:i])
            if bare and (NONE.search(later) if LIST_WORD.search(later) else NONE.search(earlier) and LIST_WORD.search(part)):
                continue  # "धुआँ, आग, कुछ नहीं" and "no smoke, fire or anything"
            if not bare and danger_in(part) in ("fire", "unsafe"):
                return "danger"
            found.add("unclear")
        elif not harmless_part(part) and BUT.search(norm(rest)):
            found.add("unclear")  # "I'm fine, but ...": the bot doesn't know what followed the but
    if "unclear" in found or found == {"yes", "no"}:
        return "unclear"
    return "danger" if "yes" in found else "no" if "no" in found else "unclear"


def harmless_part(part: str) -> bool:
    """A part of the answer that is about charging, or says hardly anything."""
    return bool(CHARGER.search(part) or asks(part) or len(part.split()) < 3)


def loose_end(text: str, lists: Lists) -> bool:
    """With no note from Evon: a part that denies nothing, isn't about charging and has words the rules don't know."""
    return any(not NONE.search(p) and not FINE.search(p) and not harmless_part(p) and not any(slots(p, lists).values())
               and len(unfamiliar(p, lists)) >= 2 for p in clauses(after_no(text), SPLIT_MORE))


PERSON = rx("agent|person|human|someone|operator|representative|executive|customer care|staff|supervisor|manager|एजेंट|एजेन्ट|इंसान|इन्सान|आदमी|ऑपरेटर|अधिकारी|कस्टमर केयर|कर्मचारी|स्टाफ|सुपरवाइज़र|मैनेजर|"
            "किसी से|insaan|insan|aadmi")
TALK = rx("talk|speak|connect|transfer|give me|want|need|call|बात|कनेक्ट|ट्रांसफर|मिलाइए|मिलाओ|जोड़~|चाहिए|दीजिए|baat|chahiye")
REPEAT = rx("repeat|say (?:that|it) again|say again|once (?:more|again)|come again|pardon|didn't (?:get|hear|understand|catch)~|not clear|how long|how far|"
            "wait time|the address|what address|don't understand|dont understand|"
            "दोबारा|दुबारा|फिर से|एक बार और|रिपीट|समझ (?:में )?नहीं|सुनाई नहीं|कितनी देर|कितना टाइम|कितना समय|कितनी दूर|पता (?:बता~|क्या|फिर)|"
            "कितना दूर|कितनी दूरी|phir se|dobara|kitni der|kitn[aei] (?:door|dur)|samajh nahi")
PRICE = rx("how much|price|cost|costs|rate|rates|tariff|रेट|दाम|कीमत|कितने का|कितना पैसा|कितने पैसे|कितना रुपया|कितने रुपये|कितने रुपए|खर्च|खर्चा|प्राइस|"
           "per unit|per minute|प्रति यूनिट|प्रति unit|भाव|kitna paisa|kitne ka|kitne paise|kharcha")
ANOTHER = rx("another|any other|one more|apart from this|इसके अलावा|other (?:one|charger|option|station)|else nearby|anywhere else|somewhere else|different (?:one|charger)|next one|"
             "दूसरा|दूसरी|दूसरे|कोई और|और कोई|और कहीं|कहीं और|दूसरा वाला|dusra|doosra|aur koi|koi aur")


QUESTION = rx("is|are|does|do|can|could|which|what|where|when|how|will|would|kya|kab|kahan|kaise|kaun~|kitn~|milega|milegi|क्या|कब|कहाँ|कैसे|कौन~|कितन~|मिलेगा|मिलेगी|मिलती|मिलता")
OPENING = rx("open|opens|close|closes|closing|timing|timings|khula|khuli|khulta|khulega|kab tak|खुला|खुली|खुलता|खुलेगा|कब तक|बंद होता|बंद होगा")


def asks(text: str) -> bool:
    return "?" in text or bool(QUESTION.search(norm(text)))


def asks_person(text: str) -> bool:
    words = norm(text)
    return any(PERSON.search(c) and not NOT.search(c) for c in clauses(text)) and (bool(TALK.search(words)) or len(words.split()) <= 3)


# --- The plug.
PLUG_WORDS = {
    "ccs2": rx("ccs(?: ?(?:2|two|to|too|टू|दो))?|c c s(?: ?(?:2|two))?|combo (?:2|two)|सीसीएस(?: ?(?:2|टू|दो))?|सी सी एस(?: ?(?:2|टू|दो))?|सीसीएसटू"),
    "type2": rx("type ?(?:2|two|to|too)|टाइप ?(?:2|टू|दो|two)|टाईप ?(?:2|टू|दो)|mennekes"),
    "chademo": rx("chademo|cha de mo|shademo|chadimo|चाडेमो|शाडेमो|चाडिमो|चा डे मो|चैडेमो"),
    "bharat_ac": rx("bharat (?:ac|a c)(?: ?(?:001|0 0 1|zero zero one|double zero one))?|ac ?(?:001|0 0 1|zero zero one|double zero one)|"
                    "भारत (?:एसी|ए सी|ac)(?: ?(?:001|0 0 1|ज़ीरो ज़ीरो वन|डबल ज़ीरो वन))?"),
    "bharat_dc": rx("bharat (?:dc|d c)(?: ?(?:001|0 0 1|zero zero one|double zero one))?|dc ?(?:001|0 0 1|zero zero one|double zero one)|"
                    "भारत (?:डीसी|डी सी|dc)(?: ?(?:001|0 0 1|ज़ीरो ज़ीरो वन|डबल ज़ीरो वन))?"),
    "lev_dc": rx("(?:lev|light ev|l e v) (?:dc|d c)|(?:लाइट ईवी|एलईवी) (?:डीसी|डी सी)"),
    "lev_combo": rx("(?:lev|light ev|l e v|light electric) combo|lec ?cs|(?:लाइट ईवी|एलईवी) कॉम्बो"),
    "three_pin": rx("(?:three|3|teen) pin|(?:15|16|fifteen|sixteen) (?:amp|amps|ampere|a)|(?:तीन|थ्री|3) पिन|(?:15|16|पंद्रह|सोलह) (?:एम्प|एम्पियर|एंपियर)"),
}
HALF_PLUG = {("bharat_ac", "bharat_dc"): rx("bharat|भारत"), ("lev_dc", "lev_combo"): rx("lev|light ev|लाइट ईवी|एलईवी")}
UNSURE = rx("maybe|perhaps|probably|i think|i guess|not sure|no idea|don't know|dont know|either|शायद|पक्का नहीं|पता नहीं|नहीं पता|मालूम नहीं|"
            "नहीं मालूम|shayad|pata nahi|nahi pata|maloom nahi")
SEEMS = rx("लगता है|lagta hai")  # "लगता है टाइप टू है" is a guess, "टाइप टू लगता है" says which plug fits
BOTH = rx("both|दोनों|dono")


def left_out(words: str, start: int, end: int) -> bool:
    """'सिविल लाइन्स नहीं' and 'not the airport': the caller has just ruled this one out."""
    return bool(re.match(plain(r" (?:(?:में |के पास |ke paas |mein |वाला |वाली |wala |wali |gate |गेट |side |साइड )*(?:नहीं|नही|nahi|nahin)(?! [^ ]* ?(?:पता|मालूम)))(?![^ ])"), words[end:])
                or re.search(r"(?<![^ ])not (?:the |near |at |near the |at the |a )?$", words[:start]))


EXCEPT = rx("except|excluding|other than|apart from|besides|instead of|neither|nor|के अलावा|को छोड़कर|छोड़ के|chhod ke|chhodkar|ke alawa|unable|refuses?|fails?")
TAG = re.compile(plain(r"(?<=है|हो) ना$|(?<=hai) na$|(?<=हैं) ना$"))  # "टाइप टू है ना" means "isn't it?", not "no"
AND = re.compile(r"(?<![^ ])(?:and|और|aur|or|या|ya)(?![^ ])")
SPLIT_BUT = re.compile(r"[.,;!?।|\n]|(?<![^ ])(?:but|लेकिन|मगर|lekin|magar)(?![^ ])")


def said_or_ruled_out(text: str, patterns: dict) -> tuple[list[str], list[str]]:
    """Names the caller wants, and names in a part that holds a 'no'. 'My car does not take Type 2' never offers Type 2."""
    said, ruled, parts = [], [], []
    for part in clauses(text, SPLIT_BUT):  # "it is not Type 2 it is CCS2" is two parts, even without a comma
        cut = next((m.start() for m in re.finditer(r" (?:it is|it's|its|i have|i need|i want) ", part)
                    if NOT.search(part[:m.start()]) and any(p.search(part[:m.start()]) for p in patterns.values())), None)
        parts += [part] if cut is None else [part[:cut], part[cut + 1:]]
    for i, clause in enumerate(parts):
        clause, next_no = TAG.sub("", clause), i + 1 < len(parts) and yes_or_no(parts[i + 1]) == "no"
        if m := re.search(r"^(.*?) (?:and )?not (?:a |an |the )?(.*)$", clause):  # "Type 2, not CCS" without the comma
            if not NOT.search(m[1]) and not EXCEPT.search(m[1]):
                before, after = ([k for k, p in patterns.items() if p.search(part)] for part in m.groups())
                if before and after and any(p.match(m[2]) for p in patterns.values()):
                    said, ruled = said + before, ruled + after
                    continue
        pieces = [p.strip() for p in AND.split(clause)]
        names = [[k for k, p in patterns.items() if p.search(piece)] for piece in pieces]
        no = [bool(NOT.search(p) or EXCEPT.search(p)) for p in pieces]
        for j, here in enumerate(names):
            if next_no or no[j] or any(no[k] and names[k] for k in range(j + 1, len(pieces))) or any(
                    no[k] and names[k] and len(names[j]) == len(pieces[j].split()) for k in range(j)):
                ruled += here
            else:
                said += here
    ruled = list(dict.fromkeys(ruled))
    return [k for k in dict.fromkeys(said) if k not in ruled], ruled


def plugs_in(text: str) -> tuple[list[str], list[str]]:
    found, ruled = said_or_ruled_out(text, PLUG_WORDS)
    for pair, pattern in HALF_PLUG.items():
        if any(pattern.search(c) and not NOT.search(c) for c in clauses(text)) and not set(pair) & set(found + ruled):
            found += pair  # "भारत वाला": two plugs have that name, so the bot asks
    return found, ruled


CLASSES = {"car": rx("car|cars|कार"), "two_wheeler": rx("scooter|scooty|bike|motorcycle|स्कूटर|स्कूटी|बाइक|मोटरसाइकिल"),
           "three_wheeler": rx("auto|rickshaw|e rickshaw|ऑटो|रिक्शा|ई रिक्शा")}


LEFT = rx("left|leaving|crossed|passed|past|(?:going|heading|driving|way|drive|go) (?:to|towards)|(?:जा|ja) (?:rah|रह)~|coming from|came from|far from|निकल~|nikal~|nikl~|छोड़~|chhod~|पार कर~|paar kar~|दूर हूँ|door hoon")
AROUND = rx("standing|stand|waiting|parked|here|there|now|right|outside|front|opposite|next|beside|behind|inside|close|around|corner|entrance|exit|end|part|please|just|think|guess|probably|maybe|side's|"
            "khada|khadi|khade|bahar|andar|samne|saamne|kinare|peeche|bagal|yahan|yahin|abhi|shayad|bhai|bhaiya|jo|hum|"
            "खड़ा|खड़ी|खड़े|बाहर|अंदर|सामने|किनारे|पीछे|बगल|यहाँ|यहीं|अभी|शायद|भाई|भैया|जो|हम|मेन|main|taxi|parking|पार्किंग|आगे|नज़दीक|करीब|बिल्कुल|एकदम")
AGE = rx("old|purana|purane|purani|पुराना|पुराने|ओल्ड")  # says something about a scooter as easily as about a place
FILLER = rx("the|a|of|in|on|at|near|by|to|from|side|gate|gates|exit|one|i|am|i'm|im|it|it's|its|is|that|this|mean|actually|railway|town|city|chowk|area|wala|wali|wale|waala|waale|waali|"
            "ka|ke|ki|ko|mein|me|pe|par|se|hai|hoon|hun|main|mai|paas|taraf|ji|wo|woh|yes|haan|yeah|ok|okay|sir|"
            "वाला|वाली|वाले|का|के|की|को|में|पे|पर|से|है|हूँ|मैं|पास|तरफ|तरफ़|जी|वो|वह|हाँ|गेट|साइड|शहर|चौक|वहीं|ही|इलाका|इलाके|#+")


class Lists:
    """The places and vehicles the bot knows."""

    def __init__(self, places: list[dict], vehicles: list[dict]):
        self.places = {p["id"]: p for p in places}
        self.vehicles = {v["id"]: v for v in vehicles}
        self.aliases: dict[str, list[str]] = {}
        for place in places:
            for alias in dict.fromkeys(map(norm, place["aliases"])):  # two spellings can become the same word
                self.aliases.setdefault(alias, []).append(place["id"])
        self.place_rx = {a: rx(re.escape(a).replace("\\ ", " ")) for a in sorted(self.aliases, key=len, reverse=True)}
        self.which_rx = {p["id"]: rx("|".join(map(norm, p["which"]))) for p in places if p["which"]}
        self.vehicle_rx = {v["id"]: rx("|".join(map(norm, v["aliases"]))) for v in vehicles}
        self.thing_rx = re.compile("|".join(p.pattern for p in (VEHICLE, CHARGER, PHONE, *CLASSES.values(), *self.vehicle_rx.values())))

    def without_alias(self, clause: str, ids: list[str]) -> str:
        for alias in sorted({a for i in ids for a in map(norm, self.places[i]["aliases"])}, key=len, reverse=True):
            clause = self.place_rx[alias].sub("", clause)
        return clause

    def chosen(self, clause: str, ids: list[str]) -> list[str]:
        """The place picked by an answer that is hardly more than the choice: 'west gate', 'पुराने शहर वाला'."""
        rest = self.without_alias(clause, ids)
        said = [i for i in ids if i in self.which_rx and self.which_rx[i].search(rest)]
        for i in said:
            rest = self.which_rx[i].sub("", rest)
        return said if len(said) == 1 and not FILLER.sub("", rest).strip() else []

    def narrow(self, text: str, ids: list[str]) -> list[str]:
        """Of several places with one name, those whose own word is part of the name: 'old town Gandhi Chowk', never 'my old scooter'."""
        words, said = norm(text), []
        for i in ids:
            for m in self.which_rx[i].finditer(words) if i in self.which_rx else ():
                follows = re.match(" [^ ]+", words[m.end():])
                if left_out(words, *m.span()) or (follows and self.thing_rx.search(follows[0].strip())):
                    continue
                for alias in map(norm, self.places[i]["aliases"]):
                    for a in self.place_rx[alias].finditer(words):
                        between = words[a.end():m.start()] if a.end() <= m.start() else words[m.end():a.start()]
                        if i not in said and not FILLER.sub("", between).strip():
                            said.append(i)
        if not said:
            said = [i for c in clauses(text) if not NOT.search(c) for i in self.chosen(c, ids)]
        return list(dict.fromkeys(said)) or ids

    def places_in(self, text: str) -> list[str]:
        words, found = STATION.sub(lambda m: "#" * len(m[0]), norm(text)), []
        for alias, pattern in self.place_rx.items():
            for match in list(pattern.finditer(words)):
                if not left_out(words, *match.span()):
                    found += [i for i in self.narrow(text, self.aliases[alias]) if i not in found]
                words = words[:match.start()] + "#" * len(match[0]) + words[match.end():]
        return found

    def perhaps_not_there(self, text: str, place: str) -> bool:
        """'I left the airport', 'not at the airport yet': the caller names a place and may not be near it. The bot asks."""
        names = [self.place_rx[norm(a)] for a in self.places[place]["aliases"]]
        if any(self.chosen(c, [place]) for c in clauses(text, SPLIT_BUT) if not NOT.search(c)):
            return False
        return all(NOT.search(c) or LEFT.search(c) for c in clauses(text, SPLIT_BUT) if any(p.search(c) for p in names))

    def places_like(self, name: str) -> list[str]:
        """Known places that look like a name Evon noted. Only ever used to ask 'are you near ...?'."""
        name = norm(name)
        near = difflib.get_close_matches(name, self.aliases, n=3, cutoff=0.75) if len(name) > 3 else []
        return list(dict.fromkeys(i for alias in near for i in self.aliases[alias]))

    def vehicles_in(self, text: str) -> list[str]:
        return said_or_ruled_out(text, self.vehicle_rx)[0]

    def vehicle_like(self, name: str) -> str:
        names = {norm(a): v["id"] for v in self.vehicles.values() for a in v["aliases"]}
        near = difflib.get_close_matches(norm(name), names, n=1, cutoff=0.75)
        return names[near[0]] if near else ""


def understand(text: str, lists: Lists) -> dict:
    """Everything the rules find in one sentence. No AI model and no memory of the call."""
    if danger := danger_in(text):
        return {"act": "ask_danger" if danger == "ask" else "danger", "danger": danger, **slots(text, lists)}
    if moving := movement_in(text):
        return {"act": "ask_move" if moving == "ask" else "stranded", **slots(text, lists)}
    if asks_person(text):
        return {"act": "person"}
    if is_goodbye(text):
        return {"act": "bye"}
    if answer := yes_or_no(text):
        return {"act": answer}
    found, words = slots(text, lists), norm(text)
    if not any(found.get(k) for k in ("place", "maybe_place", "plug", "no_plug", "no_vehicle")):
        for act, pattern in (("price", PRICE), ("another", ANOTHER), ("repeat", REPEAT)):
            if pattern.search(words):
                return {"act": act, **found}
    return found


# Everyday words on this helpline. When Evon is not there to give a second look, a sentence with two or more words
# from outside this list gets the danger question, because the word lists above can't know every way to call for help.
EVERYDAY = set(norm("""a able about after again all also am an and another any anything are area around as ask at available away back be because been before best
better between big book booking but by call called calling can car card cars cash charge charged charger chargers charges charging check city clean close closed closes
closest come coming connector correct cost could country day days did do does doing done drive driving each early electric else ev evening every fast feet few find fine
first fit for free friend from full get getting give go going good got had has have he hello help helpline here hey hi his home hour hours house how i if in inside is it its
just keep kilometre kilometres km know last late later like listed little local long look looking lot make many market may me mean meet minute minutes model more morning
most much must my name near nearby nearest need needs new next nice night no normal not now number of off office ok okay old on one only open opens or other our out over
park parked parking pay payment people per person place please plug plugs point points price quick quickly rate reach reached ready really receipt refund remember
ride right road room said same say scooter second see service shop should show side sir slot slow slowly so socket some someone soon sorry speak speed standing start
station stations stay still stop street such sunday take talk tell than thank thanks that the their them then there these they thing think this those time timing to today told
tomorrow too town two type under until up upi us use uses using vehicle very visit wait waiting want was way we week well went were what when where which while who why will
with without work working works would writing wrong year yes yet you your yours app bike auto battery percent unit units location address helpful till midnight
aap aapka aapki aapko aage aaj aana aata aaya ab abhi accha achha aur baad baat baje bahut band bas batao bataiye bataye bata bhai bhaiya bhi bolo bol chahiye chal chala chalta chalao
charge dekh dekho der dijiye din dono door dusra ek gaadi gadi gaya ghar ghante haan hai hain ho hoga hoon hota hoti hu hum is iska isme isse itna ja jaana jaldi jana jata ji jo ka kab kahan kaise kal
kar karna karne karo karta ke khali khula khulta ki kidhar kis kisi kitna kitne kitni ko koi kuch kya kyun lag lagega lagta le lekin lena liye log madam main mera mere meri milega mil milta mein mujhe na naam
nahi nazdeek paas pahunch paisa pe pehle phir phone plug pooch raat raha rahe rahi rate rukna sa sab saamne sahi sakta sakte sakti sath se shaam sir subah tak theek thik thoda tha thi to toh wahan wahi wala wale wali wo woh ya yaha yahan yahi ye yeh
आज आप आपका आपकी आपके आपको आगे आना आया अब अभी अच्छा और इस इसका इसमें इतना एक एड्रेस ऐप ओपन कब कम कर करना करने करता करूँ करें का कार किस किसी कितना कितने कितनी की के को कोई कौन कौनसा क्या क्यों कल कहाँ कैसे कुछ खाली खुला
गया गाड़ी घर घंटे चल चलता चार्ज चार्जर चार्जिंग चाहिए चाहता चाहती जगह जल्दी जा जाना जाऊँगा जी जो ज़्यादा टाइम ठीक तक तो था थी थोड़ा दिन दीजिए दूर दूसरा दे देर दो नंबर नज़दीक नमस्ते नया नहीं नाम ने पर पहले पहुँच पता पास पार्किंग पॉइंट पूछना पैसे पेमेंट प्लग
फिर फ़ोन बंद बजे बड़ा बताइए बताओ बता बाद बात बाहर बैटरी बोल बहुत भी भाई मिल मिलता मिलती मिलेगा मिलेगी मुझे मेरा मेरी मेरे मैं में मॉडल यह यहाँ या ये रहा रही रहे रहता रात रास्ता रोड लगता लगती लगेगा लिए लेकिन ले वहाँ वाला वाली वाले वो सकता सकती सकते सही सर साथ सामने सुबह
acha aadha aaram aasaan aasan arre app baarish barish bada bagal bahar bheed bill booking bridge cafe canteen cheap cheaper chota church coffee college colony compatible complaint corner crowded customer dhanyavaad dhanyavad dhanyawad dhoop discount
double down drop enough expensive facility family food footpath ghanta going gst highway holiday hotel instead jaata jaati kaunsa kaun kilometer korte landmark lane late left lift line lunch machine main mall mandir market masjid maximum mehnga membership metro
midnight minimum monday month nikal nikalna number offer office online opposite option others parson payments petrol plan pump rain rahega restaurant roadside rukega saaman sasta saturday school separately session shade shopping signal simple slot speed sunday
sundays taxi ticket toilet total towards traffic trip tuesday turn upar upi uska uske usko waqt washroom weather weekend whatsapp wifi
अरे अलग अस्पताल आराम आसपास आसान ऑफर ऑफिस ऑटो आपने उनका उस उसका उसके उसमें ऊपर एसी ऐसा कार्ड कैश क्यू खाना गर्मी घंटा चला चाय चालू छाया छूट छोटा जाता जाती जाते जाएगा जाएगी डबल तरफ दुकान देखा धन्यवाद धूप नीचे पंप पीछे पानी पैसा प्राइस फुल फास्ट बगल बारिश बिल बिजली बुक बुकिंग बोलिए
मंदिर महँगा महीना मुड़ना मेट्रो यार यूपीआई रविवार रसीद राइट रुकना लंबी लाइन लगाना लेफ्ट वापस वॉशरूम शनिवार शुक्रिया समय सरकारी सस्ता सीधा सुना सुविधा सोमवार स्कूल स्लॉट हफ्ते हमारा हमारी हमें होटल से स्कूटर स्टेशन हाँ हम ही हूँ है हैं हो होगा होता होती शाम रेट रुपये यूनिट सॉकेट""").split())


def unfamiliar(text: str, lists: Lists) -> list[str]:
    """Words the helpline doesn't expect. Names after 'near' or 'के पास' are only names."""
    words = HARMLESS.sub("", STATION.sub("", norm(text)))
    for pattern in (*lists.place_rx.values(), *lists.which_rx.values(), *lists.vehicle_rx.values(), *PLUG_WORDS.values(), *HALF_PLUG.values(),
                    PERCENT, YES, NO, BYE, OKAY, PERSON, TALK, REPEAT, PRICE, ANOTHER, UNSURE, FILLER, QUESTION, OPENING):
        words = pattern.sub("", words)
    return [w for w in words.split() if len(w) > 2 and w not in EVERYDAY and w not in VALUES and not w[0].isdigit()]


def slots(text: str, lists: Lists) -> dict:
    """Place, plug, vehicle and battery level."""
    words = norm(text)
    places, (plugs, no_plugs) = lists.places_in(text), plugs_in(text)
    vehicles, no_vehicles = said_or_ruled_out(text, lists.vehicle_rx)
    maybe = places if len(places) == 1 and lists.perhaps_not_there(text, places[0]) else []
    kind = "" if vehicles else next((k for k, pattern in CLASSES.items() if pattern.search(words)), "")
    unsure = bool(UNSURE.search(words))
    if seems := SEEMS.search(words):
        unsure |= not plugs_in(words[:seems.start()])[0]
    found = {"place": [] if maybe else places, "maybe_place": maybe, "plug": [] if unsure else plugs, "vehicle": vehicles, "class": kind,
             "no_plug": [] if unsure else no_plugs, "no_vehicle": no_vehicles, "dont_know": unsure,
             "both": bool(BOTH.search(words)), "battery": battery_percent(text)}
    return {k: v for k, v in found.items() if v or v == 0.0 and k == "battery"}


# ---------------------------------------------------------------------------
# Hide phone, card, OTP and ID numbers. The helpline never needs one.
# ---------------------------------------------------------------------------
NUMBER_WORDS = set(VALUES) | {plain(w) for w in (
    "double triple डबल ट्रिपल इलेवन ट्वेल्व थर्टीन फोर्टीन फिफ्टीन "
    "सिक्सटीन सेवेंटीन एटीन नाइनटीन ओह").split()}
LETTER = re.compile("[a-z]|" + "|".join(map(plain, "ए बी सी डी ई एफ जी एच आई जे के एल एम एन ओ पी क्यू आर एस टी यू वी डब्ल्यू एक्स वाई ज़ेड".split())))


def hide_numbers(text: str) -> str:
    """Take out any run of four or more digits, however it was said. Plug names and battery percents stay."""
    tokens = [(m.start(), m.end(), plain(m[0]).strip("'")) for m in re.finditer(r"[A-Za-z0-9०-९']+|[\u0900-\u097f]+", text)]
    joined, starts = "", []
    for _, _, word in tokens:
        starts.append(len(joined))
        joined += word + " "
    keep = set()
    for pattern in (*PLUG_WORDS.values(), PERCENT):
        for match in pattern.finditer(joined.rstrip()):
            keep |= {i for i, at in enumerate(starts) if match.start() <= at < match.end()}
            if pattern is PERCENT:
                at = starts.index(match.start())
                keep |= {at - 1, at - 2} if at > 1 and tokens[at - 2][2] in TENS_WORDS else {at - 1}
    size, runs, run = {}, [], []
    for i, (_, _, word) in enumerate(tokens):
        digits = sum(c.isdigit() for c in word)
        size[i] = 0 if i in keep else digits or (word in NUMBER_WORDS and (2 if VALUES.get(word, 0) > 9 else 1)) or 0
        if size[i] or (i not in keep and LETTER.fullmatch(word)):
            run.append(i)
        else:
            runs, run = runs + [run], []
    runs.append(run)
    counts = [sum(size[i] for i in r) for r in runs]
    # A number split by other words ("98450, then 19206") is caught by the total of its parts.
    hidden = [r for r, n in zip(runs, counts) if n >= 4 or (n >= 2 and sum(counts) >= 6)]
    if not hidden and tokens and len([r for r in runs if r]) == 1 and len(runs[-1]) == len(tokens) and sum(counts) >= 2:
        hidden = [runs[-1]]  # a turn that is only digits, such as the rest of a number after a pause
    for r in reversed(hidden):
        text = text[:tokens[r[0]][0]] + "[number hidden]" + text[tokens[r[-1]][1]:]
    return text


# ---------------------------------------------------------------------------
# The chargers. get_stations() is the ONE function to replace with a real availability service.
# ---------------------------------------------------------------------------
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


def get_stations(now: dt.datetime, path: Path = HERE / "chargers.json") -> list[dict]:
    """The chargers as they stand now. Replace the body with a call to your own service and return the same fields.

    Each station: id, lat, lon, name and address in every language, open ("24 hours" or "07:00-21:00"), chargers.
    Each charger: plug, kw, status, price_paise_per_unit or None,
    updated_at (when the status was last confirmed) and free_at (when a busy one should be free, or None).
    """
    stations = load_json(path)["stations"]
    for station in stations:
        for c in station["chargers"]:
            for field in ("updated_minutes_ago", "free_in_minutes"):
                value = c.get(field)
                if not (value is None and field == "free_in_minutes") and (type(value) not in (int, float) or value < 0):
                    raise ValueError(f"Station {station['id']}: {field} must be a number of minutes, 0 or more, without quotes.")
            free_in = c.get("free_in_minutes")
            c["updated_at"] = now - dt.timedelta(minutes=c["updated_minutes_ago"])
            c["free_at"] = None if free_in is None else now + dt.timedelta(minutes=free_in)
    return stations


def opening(value: str) -> tuple[int, int] | None:
    """'07:00-21:00' in minutes after midnight, or None for '24 hours'."""
    if value == "24 hours":
        return None
    match = re.fullmatch(r"([01]\d|2[0-3]):([03]0)-([01]\d|2[0-3]):([03]0)", str(value))
    if not match or match[0][:5] == match[0][6:]:
        raise ValueError(f"open must be \"24 hours\" or like \"07:00-21:00\", on the hour or half hour, not {value!r}.")
    a, b, c, d = map(int, match.groups())
    return a * 60 + b, c * 60 + d


def minutes_left(value: str, now: dt.datetime) -> float:
    """Minutes until it closes: 0 when closed, endless when open all day. '18:00-02:00' runs past midnight."""
    hours = opening(value)
    if hours is None:
        return math.inf
    start, end = hours
    local = now.astimezone(INDIA)
    minute, length = local.hour * 60 + local.minute, (end - start) % 1440
    since = (minute - start) % 1440
    return max(0, length - since)


def check_stations(stations: list[dict]) -> list[dict]:
    """Refuse data the bot could say wrongly: an unknown plug, a missing address, a price written as rupees."""
    seen = set()
    for s in stations:
        where = f"Station {s['id']}"
        if s["id"] in seen:
            raise ValueError(f"{where} is in the list twice. Keep one.")
        seen.add(s["id"])
        if not (type(s["lat"]) in (int, float) and type(s["lon"]) in (int, float) and abs(s["lat"]) <= 90 and abs(s["lon"]) <= 180):
            raise ValueError(f"{where}: lat and lon must be map coordinates, without quotes.")
        try:
            opening(s["open"])
        except ValueError as err:
            raise ValueError(f"{where}: {err}") from None
        for field in ("name", "address"):
            for code in CODES:
                check_spoken(s[field].get(code), f"{where}: {field} in {code}")
        for c in s["chargers"]:
            if c["plug"] not in PLUGS:
                raise ValueError(f"{where}: unknown plug {c['plug']!r}. Use one of: {', '.join(PLUGS)}.")
            if c["status"] not in STATUSES:
                raise ValueError(f"{where}: unknown status {c['status']!r}. Use one of: {', '.join(STATUSES)}.")
            if type(c["kw"]) not in (int, float) or not 0 < c["kw"] < 1000:
                raise ValueError(f"{where}: kw must be a number above 0 and below 1000, without quotes.")
            price = c.get("price_paise_per_unit")
            if price is not None and (type(price) is not int or not 100 <= price <= 99999):
                raise ValueError(f"{where}: price_paise_per_unit must be a whole number of paise from 100 to 99999 "
                                 "(1850 is 18.50 rupees), or null.")
    return stations


def check_spoken(text, where: str) -> None:
    if not isinstance(text, str) or not text.strip():
        raise ValueError(f"{where} is missing.")
    if re.search(r"[0-9०-९]", text):
        raise ValueError(f"{where} has a number in digits. Write it in words, so it is spoken the way you want.")
    check_tags(text)


def km_between(a: dict, b: dict) -> float:
    """Straight-line distance (haversine)."""
    lat1, lon1, lat2, lon2 = (math.radians(v) for v in (a["lat"], a["lon"], b["lat"], b["lon"]))
    h = math.sin((lat2 - lat1) / 2) ** 2 + math.cos(lat1) * math.cos(lat2) * math.sin((lon2 - lon1) / 2) ** 2
    return 2 * 6371 * math.asin(math.sqrt(h))


def state_of(charger: dict, now: dt.datetime) -> tuple[str, int]:
    """What may honestly be said about a charger, and its number of minutes (age, or estimated wait)."""
    age = (now - charger["updated_at"]).total_seconds() / 60
    if charger["status"] == "broken":
        return "broken", 0
    if charger["status"] == "unknown" or age > OLD_MINUTES or age < -2:  # a time in the future can't be trusted
        return "unknown", 0
    if age > FRESH_MINUTES:
        return f"old_{charger['status']}", math.ceil(age)
    if charger["status"] == "free":
        return "free", max(0, math.ceil(age))
    wait = (charger["free_at"] - now).total_seconds() / 60 if charger["free_at"] else 0
    if not 0 < wait <= 600:
        return "busy_no_estimate", 0
    return "busy", math.ceil(wait / 5) * 5  # rounded up to 5 minutes: it is only an estimate


ORDER = {"free": 0, "busy": 1, "old_free": 1, "busy_no_estimate": 2, "old_busy": 2, "unknown": 2}


def find_chargers(stations: list[dict], place: dict, plugs: list[str], now: dt.datetime) -> list[dict]:
    """Every station that fits, best first: nearest free one, then short of that a known wait or old news, then the rest."""
    options = []
    for station in stations:
        km, left = km_between(place, station), minutes_left(station["open"], now)
        if km > MAX_KM:
            continue
        here = []
        for charger in station["chargers"]:
            state, minutes = state_of(charger, now)
            wait = minutes if state == "busy" else 0
            if charger["plug"] in plugs and state != "broken" and left > CLOSING_MINUTES + wait:
                here.append({"station": station, "charger": charger, "km": km, "state": state, "minutes": minutes})
        if here:  # one answer per station: its freest charger, then its fastest
            options.append(min(here, key=lambda o: (ORDER[o["state"]], -o["charger"]["kw"])))
    return sorted(options, key=lambda o: (ORDER[o["state"]], o["km"]))


# ---------------------------------------------------------------------------
# The sentences and lists: read and checked before anything is paid for
# ---------------------------------------------------------------------------
FILL_IN = {  # sentence: the words in brackets it must have
    "greeting": ["emergency"], "ask_place": [], "which_place": ["options"], "confirm_place": ["place"], "unknown_place": [],
    "ask_plug": [], "which_plug": ["options"], "ask_vehicle": [], "confirm_vehicle": ["vehicle"], "unknown_vehicle": [], "mismatch": [],
    "not_known": [], "ask_danger": [], "ask_danger_again": [], "ask_move": [], "danger_fire": ["emergency"], "danger_unsafe": ["emergency"],
    "stranded": ["highway", "emergency"], "low_battery": [], "not_heard": ["emergency"],
    "answer": ["place", "station", "address", "distance", "plug", "status"],
    "next_answer": ["station", "address", "distance", "plug", "status"],
    "open_until": ["time"], "open_always": [], "none": ["place", "plug"], "no_more": [], "price": ["station", "plug", "price"],
    "price_note": [], "price_unknown": ["station"], "anything_else": [], "offer": [], "person": [], "goodbye": [], "or": [],
    "status free": ["minutes"], "status busy": ["wait"], "status busy_no_estimate": [], "status old_free": ["minutes"],
    "status old_busy": ["minutes"], "status unknown": []}
SAYS_AI = re.compile(r"\bAI\b|एआई|ए आई")
DENIES_AI = re.compile(r"\bnot (?:\w+ ){0,3}AI\b|(?:एआई|ए आई|\bAI)(?: असिस्टेंट)?(?: से)? नहीं", re.I)
ESTIMATE = re.compile(r"estimate|अनुमान", re.I)
OLD = re.compile(r"\bold\b|पुरानी", re.I)


def check_line(name: str, text, where: str) -> None:
    check_spoken(text, where)
    try:
        found = [f + (f":{spec}" if spec else "") + (f"!{conv}" if conv else "")
                 for _, f, spec, conv in string.Formatter().parse(text) if f is not None]
    except ValueError:
        raise ValueError(f"{where} has a curly bracket without its pair.") from None
    for field in FILL_IN[name]:
        if field not in found:
            raise ValueError(f"{where} must contain {{{field}}}, so the caller hears it.")
    for field in found:
        if field not in FILL_IN[name]:
            raise ValueError(f"{where} has {{{field}}}, which the program can't fill in there.")


def load_lines(path: Path) -> dict:
    lines = load_json(path)
    for code, lang in lines["languages"].items():
        if code not in CODES:
            raise ValueError(f"{code} in {path.name} is not ready to use. This program can say numbers in "
                             f"{' and '.join(CODES)} only.")
        check_voice(lang["voice"], f"{path.name}, {code}")
        for name in FILL_IN:
            group, _, key = name.rpartition(" ")
            check_line(name, (lang["status"] if group else lang).get(key), f"The {code} line '{name}' in {path.name}")
        for plug in PLUGS:
            check_spoken(lang["plugs"].get(plug), f"The {code} name of the plug '{plug}' in {path.name}")
        if not SAYS_AI.search(lang["greeting"]) or DENIES_AI.search(lang["greeting"]):
            raise ValueError(f"The {code} greeting in {path.name} must tell the caller they are talking to an AI, "
                             "for example \"I am an AI assistant\" or \"मैं एक एआई असिस्टेंट हूँ\".")
        if not ESTIMATE.search(lang["status"]["busy"]):
            raise ValueError(f"The {code} line 'status busy' in {path.name} must say the wait is an estimate (अनुमान).")
        if not all(OLD.search(lang["status"][k]) for k in ("old_free", "old_busy")):
            raise ValueError(f"The {code} lines 'status old_free' and 'status old_busy' in {path.name} must say "
                             "the information is old (पुरानी).")
    if lines["fallback_language"] not in lines["languages"]:
        raise ValueError(f"fallback_language in {path.name} must be one of: {', '.join(lines['languages'])}.")
    return lines


def load_lists(places: Path, vehicles: Path) -> Lists:
    known, cars = load_json(places)["places"], load_json(vehicles)["vehicles"]
    for what, path, rows in (("Place", places, known), ("Vehicle", vehicles, cars)):
        ids = [r["id"] for r in rows]
        if not rows or len(set(ids)) < len(ids):
            raise ValueError(f"{path.name} needs at least one entry, and every id only once.")
        for r in rows:
            for code in CODES:
                check_spoken(r["name"].get(code), f"{what} {r['id']} in {path.name}: name in {code}")
            if not r["aliases"] or not all(norm(a) for a in r["aliases"]):
                raise ValueError(f"{what} {r['id']} in {path.name} needs at least one alias, and none may be empty.")
    shared: dict[str, list[dict]] = {}
    for p in known:
        for alias in {norm(a) for a in p["aliases"]}:
            shared.setdefault(alias, []).append(p)
    for alias, rows in shared.items():
        if len(rows) > 1 and not all(r["which"] for r in rows):
            raise ValueError(f"{places.name}: '{alias}' is a name of {' and '.join(r['id'] for r in rows)}. "
                             "Give each one words under which, so a caller can choose.")
    for v in cars:
        if v["class"] not in CLASSES or not v["plugs"] or set(v["plugs"]) - set(PLUGS):
            raise ValueError(f"Vehicle {v['id']} in {vehicles.name}: class must be one of {', '.join(CLASSES)}, "
                             f"and plugs must list one or more of: {', '.join(PLUGS)}.")
    return Lists(known, cars)


# ---------------------------------------------------------------------------
# One call: what to say next. No AI model and no network in here.
# ---------------------------------------------------------------------------
CLEAR = ("yes", "no", "bye")  # after one of these, a warning from Evon alone is not acted on
FIRST = rx("(?:the )?first(?: one)?|(?:पहला|पहली|पहले|pehla|pehli|pehle) (?:वाला|वाली|वाले|wala|wali|wale)|पहला|पहली|pehla")
SECOND = rx("(?:the )?second(?: one)?|(?:दूसरा|दूसरी|दूसरे|dusra|doosra) (?:वाला|वाली|वाले|wala|wali|wale)|दूसरा|दूसरी|dusra|doosra")


class Call:
    """One caller. `stations` is a function, so every answer uses the newest charger data."""

    def __init__(self, stations, lists: Lists, lang: dict, code: str, clock):
        self.stations, self.lists, self.lang, self.code, self.clock = stations, lists, lang, code, clock
        self.place = self.vehicle = ""
        self.plugs: list[str] = []
        self.choices: list[str] = []  # places that fit what was said; the caller must pick
        self.waiting_for = "place"  # place, which_place, confirm_place, plug, vehicle, confirm_vehicle, danger, move, more
        self.guess = ""  # a place or vehicle waiting for a clear yes
        self.battery: float | None = None
        self.ruled_out: set[str] = set()  # plugs the caller said don't fit
        self.can_move = self.offered = self.asked_twice = False
        self.back_to = "place"  # the question to return to after the danger question
        self.told: list[dict] = []  # chargers already offered
        self.answer = self.last = ""
        self.lost = 0
        self.outcome = ""

    # --- sentences
    def name(self, place: str) -> str:
        return self.lists.places[place]["name"][self.code]

    def options(self, names: list[str]) -> str:
        return f"{', '.join(names[:-1])} {self.lang['or']} {names[-1]}" if len(names) > 1 else names[0]

    def emergency(self, line: str, outcome: str) -> str:
        self.outcome = outcome
        return self.lang[line].format(emergency=digit_words(EMERGENCY, self.code), highway=digit_words(HIGHWAY, self.code)) \
            if line == "stranded" else self.lang[line].format(emergency=digit_words(EMERGENCY, self.code))

    def person(self, reason: str) -> str:
        self.outcome = f"handed to a person ({reason})"
        return self.lang["person"]

    def ask(self) -> str:
        """The question the call is waiting on."""
        lang = self.lang
        if self.waiting_for == "which_place":
            return lang["which_place"].format(options=self.options([self.name(p) for p in self.choices]))
        if self.waiting_for == "which_plug":
            return lang["which_plug"].format(options=self.options([lang["plugs"][p] for p in self.choices]))
        if self.waiting_for == "confirm_place":
            return lang["confirm_place"].format(place=self.name(self.guess))
        if self.waiting_for == "confirm_vehicle":
            return lang["confirm_vehicle"].format(vehicle=self.lists.vehicles[self.guess]["name"][self.code])
        return lang[{"place": "ask_place", "plug": "ask_plug", "vehicle": "ask_vehicle", "danger": "ask_danger",
                     "move": "ask_move"}.get(self.waiting_for, "offer" if self.offered else "anything_else")]

    def again(self) -> str:
        self.lost += 1
        if self.lost >= MAX_LOST:
            return self.person("not understood")
        return f"{self.lang['not_heard'].format(emergency=digit_words(EMERGENCY, self.code))} {self.ask()}"

    def describe(self, option: dict, line: str) -> str:
        station, charger, lang, code = option["station"], option["charger"], self.lang, self.code
        said, distance = minutes_words(option["minutes"], code), distance_words(option["km"], code)
        text = lang[line].format(**{k: v for k, v in {
            "place": self.name(self.place), "station": station["name"][code], "address": station["address"][code],
            "distance": distance[0].upper() + distance[1:], "plug": lang["plugs"][charger["plug"]],
            "status": lang["status"][option["state"]].format(minutes=said, wait=said)}.items() if k in FILL_IN[line]})
        return text + (" " + self.hours(option) if opening(station["open"]) else "")

    def hours(self, option: dict) -> str:
        hours = opening(option["station"]["open"])
        return self.lang["open_until"].format(time=clock_words(hours[1], self.code)) if hours else self.lang["open_always"]

    # --- the search
    def search(self, line: str = "answer") -> str:
        """One charger: the nearest free one that fits. The next answer is a nearer one with a wait, if there is one."""
        now = self.clock()
        try:
            found = find_chargers(check_stations(self.stations(now)), self.lists.places[self.place], self.plugs, now)
        except (OSError, ValueError, KeyError, TypeError, AttributeError) as err:
            print(f"  The charger list could not be read ({err.__class__.__name__}: {err}).", file=sys.stderr)
            return self.person("no charger data")
        self.waiting_for, seen = "more", {o["station"]["id"] for o in self.told} if line == "next_answer" else set()
        left = [o for o in found if o["station"]["id"] not in seen]
        if not left:
            plugs = self.options([self.lang["plugs"][p] for p in self.plugs])
            text = self.lang["no_more"] if seen else self.lang["none"].format(place=self.name(self.place), plug=plugs)
            return self.tell(text)
        best = left[0]
        nearer = [o for o in left if o["km"] < self.told[0]["km"] - 0.5 and o["state"] in ("busy", "old_free")] if seen else []
        if nearer:
            best = min(nearer, key=lambda o: o["km"])
        self.told = (self.told if seen else []) + [best]
        text = self.describe(best, line)
        if self.battery is not None and self.battery <= LOW_PERCENT:
            text += " " + self.lang["low_battery"]
        return self.tell(text, offer=len(left) > 1)

    def tell(self, answer: str, offer: bool = False) -> str:
        self.offered = offer
        self.answer = f"{answer} {self.lang['offer' if offer else 'anything_else']}"
        return self.answer

    def price(self) -> str:
        """The price at the charger offered last. Nothing is worked out: it is read from the data."""
        if not self.told:
            return self.ask()
        option = self.told[-1]
        station, paise = option["station"]["name"][self.code], option["charger"].get("price_paise_per_unit")
        if paise is None:
            return self.tell(self.lang["price_unknown"].format(station=station), self.offered)
        said = self.lang["price"].format(station=station, plug=self.lang["plugs"][option["charger"]["plug"]], price=price_words(paise, self.code))
        return self.tell(f"{said} {self.lang['price_note']}", self.offered)

    def next(self) -> str:
        """Ask for whatever is still missing, or search."""
        if not self.place:
            if self.waiting_for not in ("which_place", "confirm_place"):
                self.waiting_for = "place"
            return self.ask()
        if not self.plugs:
            if self.waiting_for not in ("which_plug", "vehicle", "confirm_vehicle"):
                self.waiting_for = "plug"
            return self.ask()
        return self.search()

    # --- one turn
    def reply(self, text: str, noted: dict) -> str:
        """Take the caller's words and what Evon noted. Returns the sentence to say."""
        found = understand(text, self.lists)
        before = self.lost
        line = self.step(text, found, noted if isinstance(noted, dict) else {})
        if line is None:
            line = self.again()
        elif self.lost == before:
            self.lost = 0
        self.last = line
        return line

    def step(self, text: str, found: dict, noted: dict) -> str | None:
        act, wants = found.get("act", ""), str(noted.get("caller_wants") or "other")
        alarm = (str(noted.get("danger")).lower() in ("true", "yes") or wants == "danger" or (
            not noted and len(unfamiliar(text, self.lists)) >= 2)) and act not in CLEAR  # no second look from Evon: be careful
        # 1. Safety comes before everything else.
        if self.waiting_for == "danger":
            answer = safety_answer(text)
            if answer == "no" and (alarm if noted else loose_end(text, self.lists)) and yes_or_no(text) != "no":
                answer = "unclear"
            if answer == "danger" or (answer == "unclear" and self.asked_twice):
                return self.emergency("danger_unsafe" if danger_in(after_no(text)) == "unsafe" else "danger_fire", "danger: told to call 112")
            if answer == "unclear":
                self.asked_twice = True
                return self.lang["ask_danger_again"]
            self.asked_twice, self.waiting_for = False, self.back_to
            rest = after_no(text)
            found, act = slots(rest, self.lists), movement_in(rest) and ("ask_move" if movement_in(rest) == "ask" else "stranded")
            if asks_person(rest):
                return self.person("asked for one")
            if not act:
                known = self.take(found)
                return known if isinstance(known, str) else self.ask() if not known and self.told else self.next()
            alarm, wants = False, "other"
        if act == "danger":
            return self.emergency("danger_fire" if found["danger"] == "fire" else "danger_unsafe", "danger: told to call 112")
        if act == "stranded":
            return self.emergency("stranded", "handed to a person (stranded)")
        if act == "person" or (wants == "person" and not found and not alarm):
            return self.person("asked for one")
        if self.waiting_for == "move":
            if yes_or_no(text) != "yes":
                return self.emergency("stranded", "handed to a person (stranded)")
            self.can_move, self.waiting_for = True, "more" if self.told else "place"
            return self.next()
        known = self.take(found)  # keep what was said, even if a safety question comes first
        if act == "ask_danger" or alarm:  # every new sign asks again, also after an earlier "no"
            self.back_to, self.waiting_for = self.waiting_for, "danger"
            return self.ask()
        if (act == "ask_move" or (wants == "stranded" and act not in CLEAR)) and not self.can_move:
            self.waiting_for = "move"
            return self.ask()
        # 2. The end of the call.
        if act == "no" and self.waiting_for == "more" and self.offered:  # no to "another option?", not yet to the call
            self.offered = False
            return self.ask()
        if act == "bye" or (act == "no" and self.waiting_for == "more"):
            self.outcome = "answered" if self.told else "ended by the caller"
            return self.lang["goodbye"]
        # 3. Answers to the question the bot asked.
        if self.waiting_for in ("confirm_place", "confirm_vehicle") and act in ("yes", "no"):
            return self.confirm(act)
        if self.waiting_for == "which_place" and len(found.get("place", [])) != 1:  # none, or the same name again
            picked, sure = self.pick(text)
            if picked and sure:
                self.set_place([picked])
                return self.next()
            if picked:
                self.guess, self.waiting_for = picked, "confirm_place"
                return self.ask()
        if known:
            return self.next() if known is True else known
        if self.waiting_for == "more":
            if act == "yes" and self.offered:
                return self.search("next_answer")
            if self.told and asks(text) and OPENING.search(norm(text)):
                return self.tell(self.hours(self.told[-1]), self.offered)
            if act == "price" or (wants == "price" and not act):
                return self.price()
            if act == "another" or (wants == "another" and not act):
                return self.search("next_answer")
            if act == "repeat" or (wants == "repeat" and not act):
                return self.answer
            if wants == "goodbye" and not act and "?" not in text and not made_of(text, HELLO) and BYE.search(" ".join(norm(text).split()[-3:])):
                self.outcome = "answered"
                return self.lang["goodbye"]
            return self.not_known(text)
        if act == "repeat":
            self.lost += 1  # counted, so a caller who stays lost gets a person
            return self.person("not understood") if self.lost >= MAX_LOST else self.ask()
        # 4. What Evon noted is only ever a question back to the caller.
        return self.hint(text, noted) or self.not_known(text)

    def not_known(self, text: str) -> str | None:
        """An ordinary question the data can't answer, such as parking or UPI. It doesn't count as a turn not understood."""
        if not asks(text):
            return None
        if self.waiting_for != "more" and CHARGER.search(norm(text)):
            self.lost += 1  # "is there a charger?": ask the open question again
            return self.person("not understood") if self.lost >= MAX_LOST else self.ask()
        return f"{self.lang['not_known']} {self.ask()}"

    def pick(self, text: str) -> tuple[str, bool]:
        """The choice in an answer to 'which one?', and whether it is sure. A choice that isn't sure is asked back."""
        if len(self.choices) < 2:
            return "", False
        lists, picked, sure = self.lists, {}, True
        for clause in clauses(text, SPLIT_BUT):
            here = {i: m for i in self.choices if i in lists.which_rx and (m := lists.which_rx[i].search(clause))
                    and not (AGE.fullmatch(m[0]) and lists.thing_rx.search(clause))}
            if NOT.search(clause) and here and not UNSURE.search(clause):  # "not the west one", "east nahi west"
                kept = [i for i in here if not left_out(clause, *here[i].span())]
                other = [i for i in self.choices if i not in here]
                if len(here) == 1 and not kept and len(self.choices) == 2:
                    picked.setdefault(other[0], "other")
                elif len(kept) == 1:
                    picked[kept[0]] = "asked"
                continue
            if len(here) > 1:
                return "", False
            for i in here:
                extra = FILLER.sub("", AROUND.sub("", lists.which_rx[i].sub("", lists.without_alias(clause, self.choices)))).split()
                picked[i] = "asked" if len([w for w in extra if w != "#"]) > 1 or UNSURE.search(clause) else "sure"
        if "sure" in picked.values():
            picked = {i: how for i, how in picked.items() if how == "sure"}
        if not picked and len(self.choices) == 2:
            for clause in (c for c in clauses(text) if not NOT.search(c)):
                for n, p in enumerate((FIRST, SECOND)):
                    if p.search(clause) and not FILLER.sub("", p.sub("", clause, count=1)).strip() and not rx("one|एक|ek").match(clause):
                        picked[self.choices[n]] = "sure"
        if len(picked) != 1:
            return "", False
        place, how = picked.popitem()
        return place, how == "sure"

    def set_place(self, places: list[str]) -> None:
        if len(places) == 1:
            self.place, self.choices, self.guess = places[0], [], ""
            self.waiting_for, self.told = "plug", []
        else:
            self.place, self.choices, self.waiting_for = "", places, "which_place"

    def take(self, found: dict) -> bool | str:
        """Keep the place, plug, vehicle and battery level. True if something new was said, or a sentence to say back."""
        self.battery = found.get("battery", self.battery)
        places, plugs, vehicles, new = found.get("place"), found.get("plug", []), found.get("vehicle", []), False
        self.ruled_out = (self.ruled_out | set(found.get("no_plug", []))) - set(plugs)
        if self.ruled_out & set(self.plugs) or self.vehicle in found.get("no_vehicle", []):
            self.plugs, new = [p for p in self.plugs if p not in self.ruled_out and self.vehicle not in found.get("no_vehicle", [])], True
            self.vehicle = "" if not self.plugs else self.vehicle
        if found.get("no_plug") or found.get("no_vehicle"):
            new = True  # never use it: go on with what is left, or ask
        if (maybe := found.get("maybe_place")) and maybe != [self.place]:
            self.place, self.choices, self.told, self.guess, self.waiting_for = "", [], [], maybe[0], "confirm_place"
            new = True
        if places:
            if self.waiting_for == "which_place" and len(both := [p for p in places if p in self.choices]) == 1:
                places = both
            self.set_place(places)
            new = True
        if len(vehicles) == 1:
            self.vehicle, new = vehicles[0], True
            self.plugs = [p for p in self.lists.vehicles[vehicles[0]]["plugs"] if p not in self.ruled_out]
            if not self.plugs:
                return self.wrong("mismatch")
            if plugs:
                fits = [p for p in plugs if p in self.plugs]
                if not fits:
                    return self.wrong("mismatch")
                self.plugs = fits
        elif plugs:
            if self.vehicle and set(plugs) - set(self.lists.vehicles[self.vehicle]["plugs"]):
                return self.wrong("mismatch")
            if len(plugs) == 1 or found.get("both"):
                self.plugs, new = plugs, True
                if self.waiting_for in ("which_plug", "vehicle", "confirm_vehicle"):
                    self.waiting_for = "plug"
            elif not places or len(places) == 1:
                self.plugs, self.choices, self.waiting_for = [], plugs, "which_plug"
                return self.ask() if self.place else self.lang["ask_place"]
        elif not self.plugs and (found.get("class") or (found.get("dont_know") and self.waiting_for in ("plug", "which_plug"))):
            if self.place and self.waiting_for != "vehicle":  # "it's a scooter" doesn't say which plug it has
                self.waiting_for, new = "vehicle", True
        return new

    def wrong(self, line: str) -> str:
        """The plug can't be settled: forget the vehicle, and ask for the label."""
        self.plugs, self.vehicle, self.waiting_for = [], "", "plug"
        self.lost += 1
        return self.person("plug not known") if self.lost >= MAX_LOST else self.lang[line]

    def confirm(self, answer: str) -> str:
        what, guess = self.waiting_for, self.guess
        self.guess = ""
        if what == "confirm_place":
            if answer == "yes":
                self.set_place([guess])
            else:
                self.waiting_for = "which_place" if len(self.choices) > 1 else "place"
        elif answer == "yes":
            self.vehicle, self.plugs = guess, [p for p in self.lists.vehicles[guess]["plugs"] if p not in self.ruled_out]
            if not self.plugs:
                return self.wrong("mismatch")
        else:
            return self.wrong("unknown_vehicle")
        return self.next()

    def hint(self, text: str, noted: dict) -> str | None:
        """Evon's place or vehicle, for a spelling the rules don't know: 'Are you near ...?', or 'not on my list'."""
        place, vehicle, words = str(noted.get("place") or ""), str(noted.get("vehicle") or ""), norm(text)
        # Evon can put a whole sentence, "scooter" or a place nobody named in these fields, so only a short name counts.
        place_said = place and norm(place) in words and len(norm(place).split()) <= 4 and not VEHICLE.search(norm(place))
        vehicle_said = vehicle and norm(vehicle) in words and VEHICLE.sub("", norm(vehicle)).strip() and len(norm(vehicle).split()) <= 4
        if not self.place and place:
            near = self.lists.places_like(place)
            if len(near) == 1:
                self.guess, self.waiting_for = near[0], "confirm_place"
                return self.ask()
            if near:
                self.set_place(near)
                return self.ask()
            if not place_said or self.waiting_for == "which_place":
                return None  # the choice stays open: the bot repeats it
            self.lost += 1
            self.waiting_for = "place"
            return self.person("place not known") if self.lost >= MAX_LOST else self.lang["unknown_place"]
        if self.place and not self.plugs and vehicle:
            if near := self.lists.vehicle_like(vehicle):
                self.guess, self.waiting_for = near, "confirm_vehicle"
                return self.ask()
            if vehicle_said:
                return self.wrong("unknown_vehicle")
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
# Evon: turns one caller sentence into one call of the tool find_charger. It never writes a word the caller hears.
# ---------------------------------------------------------------------------
SYSTEM = (
    "You note what a caller says on an EV charging helpline, in Hindi or English. "
    "Call find_charger once for the caller's latest words. Copy names as the caller said them. "
    "Leave a field empty if the caller did not say it. Never guess a plug from a vehicle. "
    "Set danger first: a caller who also names a place can still be in danger."
)
TOOL = {"type": "function", "function": {
    "name": "find_charger",
    "description": "Note the caller's latest words. The program checks them, searches the charger list and answers.",
    "parameters": {"type": "object", "required": ["danger", "caller_wants", "place", "plug", "vehicle"], "properties": {
        "danger": {"type": "boolean", "description": "true if anyone may be hurt, ill, trapped, threatened or calling for help, or after a crash "
                                                     "or fall, or if a vehicle, battery, cable or charger smokes, smells, leaks, sparks, swells, "
                                                     "makes odd sounds, gives shocks or is wet inside. false for ordinary questions"},
        "caller_wants": {"type": "string", "enum": ["charger", "price", "another", "repeat", "yes", "no", "danger", "stranded",
                                                    "person", "goodbye", "other"],
                         "description": "charger = looks for one, or answers with a place, plug or vehicle; another = a different "
                                        "charger; repeat = didn't follow, or asks again for the address, distance or wait; "
                                        "danger = any danger; stranded = vehicle can't move or "
                                        "battery almost empty; person = wants a human; goodbye = ends the call"},
        "place": {"type": "string", "description": "the area or landmark the caller is near now"},
        "plug": {"type": "string", "description": "the plug or connector name"},
        "vehicle": {"type": "string", "description": "the vehicle's model name, not just car or scooter"}}}}}
EVON_TRIES = 4
LAST_EVON = [0.0]  # when the last Evon call went out
QUESTIONS = {"place": "which area or landmark they are near", "which_place": "which of two places they mean",
             "confirm_place": "yes or no: are they near a place", "plug": "which plug they need, or their vehicle's model",
             "which_plug": "which of two plugs they need", "vehicle": "their vehicle's name and model",
             "confirm_vehicle": "yes or no: is that their vehicle", "danger": "yes or no: is there smoke, fire or danger",
             "move": "yes or no: can the vehicle still drive", "more": "if there is anything else, after telling them about a charger"}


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


def ask_evon(llm, usage: dict, call: Call, text: str) -> dict | None:
    """One request: the question the bot asked and the caller's words. No charger data and no earlier turns."""
    import openai

    messages = [{"role": "system", "content": SYSTEM},
                {"role": "user", "content": f"The bot asked {QUESTIONS[call.waiting_for]}.\nCaller: {text}"}]
    for attempt in range(1, EVON_TRIES + 1):
        wait = LAST_EVON[0] + 1.1 - time.monotonic()  # Evon allows about 1 request per second per key
        if wait > 0:
            time.sleep(wait)
        LAST_EVON[0] = time.monotonic()
        try:
            response = llm.chat.completions.create(
                model=os.environ["LLM_MODEL"].strip(), temperature=0, max_tokens=150, **thinking_off(),
                messages=messages, tools=[TOOL], tool_choice="required")
            break
        except (openai.RateLimitError, openai.InternalServerError, openai.APIConnectionError) as err:
            if attempt == EVON_TRIES:
                print(f"  Evon is busy ({err.__class__.__name__}) on all {EVON_TRIES} tries. This turn uses the program's rules only.")
                return None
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
class Paid:
    """Everything already paid for in this --out folder, so a rerun or a dropped connection never bills it twice."""

    def __init__(self, out: Path, fresh: bool):
        self.on = not os.getenv("TIMBRE_DRY_RUN")  # a test's beeps must never be replayed as real sound
        self.path, self.clips = out / "paid.json", out / ("clips" if self.on else "test_clips")
        self.saved = load_json(self.path) if self.on and not fresh and self.path.exists() else {}
        self.fresh, self.made = fresh, set()

    @staticmethod
    def key(*parts) -> str:
        return hashlib.sha256("\n".join(map(str, parts)).encode("utf-8")).hexdigest()[:24]

    def get(self, key: str):
        return self.saved.get(key) if self.on else None

    def put(self, key: str, value) -> None:
        self.saved[key] = value
        if self.on:
            save_json(self.path, self.saved)

    def clip(self, key: str) -> Path | None:
        """A finished clip from an earlier run, or None. One that was cut off while saving is made again."""
        path = self.clips / f"{key}.wav"
        if key not in self.made and (self.fresh or not self.on):
            return None
        try:
            return path if seconds(read_wav(path)) > 0 else None
        except (OSError, ValueError):
            return None


def save_json(path: Path, value) -> None:
    """Written next to the old file first, so a crash can't leave half a file."""
    path.parent.mkdir(parents=True, exist_ok=True)
    half = path.with_suffix(".part")
    half.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    half.replace(path)


def shown_path(path: Path) -> str:
    """A path as seen from the folder you are in, which is shorter and hides the rest of your computer's folders."""
    try:
        return os.path.relpath(path)
    except ValueError:  # another drive on Windows
        return str(path)


def turn_file(audio: Path, call: dict, n: int) -> Path:
    return audio / call["id"] / f"turn_{n}.wav"


def load_calls(path: Path) -> list[dict]:
    calls = load_json(path)["calls"]
    ids = [c["id"] for c in calls]
    if not calls or len(set(ids)) < len(ids) or not all(re.fullmatch(r"[A-Za-z0-9_-]+", str(i)) for i in ids):
        raise ValueError(f"{path.name} needs at least one call. Each id must be different, with letters, digits, - and _ only.")
    if not all(c["turns"] for c in calls):
        raise ValueError(f"Every call in {path.name} needs at least one turn.")
    return calls


def cmd_find(args) -> None:
    lines, lists = load_lines(args.lines), load_lists(args.places, args.vehicles)
    lang, now = lines["languages"][args.language], args.now or dt.datetime.now(INDIA)
    call = Call(lambda at: get_stations(at, args.chargers), lists, lang, args.language, lambda: now)
    places = lists.places_in(args.place)
    if len(places) != 1:
        names = ", ".join(p["name"]["en-IN"] for p in lists.places.values())
        raise ValueError(f"{'More than one place fits' if places else 'No place on the list fits'} '{args.place}'. Try one of: {names}.")
    if args.vehicle and not (vehicles := lists.vehicles_in(args.vehicle)):
        raise ValueError(f"'{args.vehicle}' is not in {args.vehicles.name}. The bot would ask for the label near the charging socket.")
    call.set_place(places)
    call.plugs = [args.plug] if args.plug else lists.vehicles[vehicles[0]]["plugs"]
    stations = check_stations(get_stations(now, args.chargers))
    print(f"  Near {lists.places[places[0]]['name']['en-IN']}, plug {' or '.join(call.plugs)}, at {now.astimezone(INDIA):%H:%M} India time:")
    options = find_chargers(stations, lists.places[places[0]], call.plugs, now)
    for o in options:
        c = o["charger"]
        print(f"  {o['station']['id']}  {o['km']:4.1f} km  {c['plug']:<10} {c['kw']:>5} kW  {o['state']:<17}"
              + (f"{o['minutes']} min" if o["minutes"] else ""))
    if not options:
        print("  (none)")
    print(f"  The bot would say: {shown(call.search())}")


def cmd_make_sample(args) -> None:
    keep_sample(args.out, HERE / "sample_callers", args.force)
    calls = load_calls(args.calls)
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
    print(f"Saved {sum(len(c['turns']) for c in calls)} caller turns to {shown_path(args.out)}. Billable characters: {billable}")


def cmd_answer(args) -> None:
    lines, lists = load_lines(args.lines), load_lists(args.places, args.vehicles)
    started, clock_at = time.monotonic(), args.now or dt.datetime.now(INDIA)

    def clock() -> dt.datetime:
        return clock_at + dt.timedelta(seconds=time.monotonic() - started)

    def stations(now: dt.datetime) -> list[dict]:
        return get_stations(now, args.chargers)

    check_stations(stations(clock()))
    calls = load_calls(args.calls)
    audio: dict[tuple, bytes] = {}
    for call in calls:
        for n in range(1, len(call["turns"]) + 1):
            path = turn_file(args.audio, call, n)
            if not path.exists():
                raise ValueError(f"{shown_path(path)} is missing. Run make-sample first.")
            audio[call["id"], n] = read_wav(path)  # every file is opened before the first paid request
            if not 0.3 <= seconds(audio[call["id"], n]) <= 30:
                raise ValueError(f"{shown_path(path)} is {seconds(audio[call['id'], n]):.1f} s. Each turn must be 0.3 to 30 seconds.")
    replay = {} if args.llm else load_json(args.replay)
    if missing := [] if args.llm else [c["id"] for c in calls if len(replay.get(c["id"], [])) < len(c["turns"])]:
        raise ValueError(f"{args.replay.name} has no saved notes for {', '.join(missing)}.")
    paid = Paid(args.out, args.fresh)
    # Calls from earlier runs stay in the file. Only the ones answered again are replaced.
    log = {k: load_json(p) if (p := args.out / f"{k}.json").exists() else {} for k in ("calls", "turns")}
    client = TimbreClient()
    llm = make_llm() if args.llm else None

    args.out.mkdir(parents=True, exist_ok=True)
    usage, heard_seconds, billable, reused = {"calls": 0, "input": 0, "output": 0}, 0.0, 0, 0
    gap = bytes(int(0.5 * RATE) * 2)

    def say(text: str, code: str) -> bytes:
        nonlocal billable, reused
        check_tags(text)
        voice = lines["languages"][code]["voice"]
        key = paid.key(MODEL, voice, code, text)
        if path := paid.clip(key):
            reused += key not in paid.made
            return read_wav(path)
        path = paid.clips / f"{key}.wav"
        client.synthesize(text, voice=voice, language=code, audio_config=AUDIO, output_file=path)
        paid.made.add(key)
        billable += len(text)
        return read_wav(path)

    def hear(sample: dict, n: int) -> tuple[str, str]:
        nonlocal heard_seconds, reused
        if not args.llm and os.getenv("TIMBRE_DRY_RUN"):  # the pretend Prisma always hears the same sentence
            transcribe(turn_file(args.audio, sample, n), client.api_key)
            heard_seconds += seconds(audio[sample["id"], n])
            return replay[sample["id"]][n - 1]["heard"], replay[sample["id"]][n - 1]["detected"]
        key = paid.key(STT_MODEL, hashlib.sha256(audio[sample["id"], n]).hexdigest())
        if saved := paid.get(key):
            reused += 1
            return saved["heard"], saved["detected"]
        text, detected = transcribe(turn_file(args.audio, sample, n), client.api_key)
        heard_seconds += seconds(audio[sample["id"], n])
        paid.put(key, {"heard": hide_numbers(text), "detected": detected})
        return text, detected

    def note(call: Call, sample: dict, n: int, text: str) -> dict:
        nonlocal reused
        if not text or understand(text, lists).get("act") in ("danger", "stranded"):
            return {}  # an emergency doesn't wait for an AI model
        if not llm:
            return replay[sample["id"]][n - 1]["noted"]
        hidden = hide_numbers(text)
        key = paid.key(os.environ["LLM_MODEL"], SYSTEM, TOOL, call.waiting_for, hidden)
        if (saved := paid.get(key)) is not None:
            reused += 1
            return saved
        noted = ask_evon(llm, usage, call, hidden)
        if noted:
            paid.put(key, noted)
        return noted or {}

    for sample in calls:
        print(f"Call {sample['id']}:")
        sound, call, entry = b"", None, {"outcome": "not finished", "needs_help_now": False, "turns": []}
        log["calls"][sample["id"]], log["turns"][sample["id"]] = entry, []
        for code, lang in lines["languages"].items():  # nobody knows the caller's language yet
            greeting = lang["greeting"].format(emergency=digit_words(EMERGENCY, code))
            sound += say(greeting, code) + gap
            print(f"  bot     {shown(greeting)}")
        for n in range(1, len(sample["turns"]) + 1):
            text, detected = hear(sample, n)
            if call is None:  # the language of the first turn is the language of the call
                code = pick_language(detected, text, lines)
                call = Call(stations, lists, lines["languages"][code], code, clock)
            noted = note(call, sample, n, text)
            line, hidden = call.reply(text, noted), hide_numbers(text)
            print(f"  caller  {hidden or '(nothing heard)'}\n    evon  {json.dumps(noted, ensure_ascii=False)}\n"
                  f"  bot     {shown(line)}", flush=True)
            log["turns"][sample["id"]].append({"heard": hidden, "detected": detected, "noted": noted})
            entry["turns"].append({"heard": hidden, "noted": noted, "said": shown(line)})
            entry["outcome"] = call.outcome or "not finished"
            entry["needs_help_now"] = "danger" in call.outcome or "stranded" in call.outcome
            save_json(args.out / "calls.json", log["calls"])  # after every turn, so a stopped run keeps what happened
            save_json(args.out / "turns.json", log["turns"])
            sound += audio[sample["id"], n] + gap + say(line, call.code) + gap
            write_wav(args.out / f"{sample['id']}.wav", sound)
            if call.outcome:
                break
        print(f"  -> {entry['outcome']}, {seconds(sound):.0f} s")
    print(f"Saved {len(calls)} calls to {shown_path(args.out)}. Billable characters: {billable}. "
          f"Prisma audio: {heard_seconds:.1f} s. "
          f"Evon: {usage['calls']} calls, {usage['input']} input and {usage['output']} output tokens."
          + (f" Reused from an earlier run, not billed again: {reused} results." if reused else ""))


def a_time(value: str) -> dt.datetime:
    """'18:30' today, or '2026-12-25 18:30', in India's time."""
    for form in ("%H:%M", "%Y-%m-%d %H:%M"):
        try:
            when = dt.datetime.strptime(value, form)
        except ValueError:
            continue
        day = dt.datetime.now(INDIA) if form == "%H:%M" else when
        return when.replace(year=day.year, month=day.month, day=day.day, tzinfo=INDIA)
    raise argparse.ArgumentTypeError(f"{value} is not a time like 18:30 or \"2026-12-25 18:30\"")


def main() -> None:
    for stream in (sys.stdout, sys.stderr):  # Windows can't print Hindi to a file or a pipe without this
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = parser.add_subparsers(dest="command", required=True)
    f = sub.add_parser("find", help="show the chargers the program picks for a place (free)")
    f.add_argument("--place", required=True, help="an area or landmark, such as \"city hospital\"")
    one = f.add_mutually_exclusive_group(required=True)
    one.add_argument("--plug", choices=PLUGS)
    one.add_argument("--vehicle", help="a model name from vehicles.json")
    f.add_argument("--language", choices=CODES, default="en-IN")
    m = sub.add_parser("make-sample", help="voice the sample callers with Timbre 3")
    m.add_argument("--calls", type=Path, default=HERE / "sample_callers.json")
    m.add_argument("--out", type=Path, default=HERE / "sample_callers")
    m.add_argument("--force", action="store_true", help="replace the sample that comes with this cookbook")
    a = sub.add_parser("answer", help="answer every sample call")
    a.add_argument("--calls", type=Path, default=HERE / "sample_callers.json", help="who calls, and how many turns")
    a.add_argument("--audio", type=Path, default=HERE / "sample_callers",
                   help="folder with CALL_ID/turn_N.wav for every turn")
    a.add_argument("--out", type=Path, default=HERE / "out")
    a.add_argument("--llm", action=argparse.BooleanOptionalAction, default=True,
                   help="--no-llm replays the notes saved in --replay instead of asking Evon (free)")
    a.add_argument("--replay", type=Path, default=HERE / "sample_evon_turns.json")
    a.add_argument("--fresh", action="store_true", help="pay again for everything, even what is already in --out")
    for p in (f, a):
        p.add_argument("--chargers", type=Path, default=HERE / "chargers.json")
        p.add_argument("--places", type=Path, default=HERE / "places.json")
        p.add_argument("--vehicles", type=Path, default=HERE / "vehicles.json")
        p.add_argument("--lines", type=Path, default=HERE / "phone_lines.json")
        p.add_argument("--now", type=a_time, help="pretend it is another time in India, such as 23:30")
    args = parser.parse_args()
    {"find": cmd_find, "make-sample": cmd_make_sample, "answer": cmd_answer}[args.command](args)


if __name__ == "__main__":
    run(main)
```

</details>
