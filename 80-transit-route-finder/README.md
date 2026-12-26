# Bus and metro route finder by voice

> **Reading this in VS Code, Notepad or TextEdit?** You're looking at the raw text, full of symbols like `#`, `**`, `|` and `` ``` ``. In **VS Code**, press **Ctrl + Shift + V** (Mac: **Cmd + Shift + V**) to see the formatted page, with real headings, bold text, tables and clickable links. On GitHub the page is formatted automatically.

Build a metro route finder that works by voice: a rider asks in Hindi, Kannada, Tamil or English how to get from one station to another, and hears the line, the change and when to go. The sample uses two lines of the Delhi Metro.

> **Hear the result first:** open [sample.mp3](sample.mp3). It is 53 seconds, in Hindi. The voice says it is an AI and which two lines it knows. A rider asks for the last metro from "Badli". The voice asks which of two Badli stations they mean. The rider says "the first one", and the voice says when to be there for the last metro.

> **The Delhi timetable here is unofficial.** An open data project made it, not Delhi Metro. It covers only the **Yellow Line** and the **Airport Express**, and it differs from Delhi Metro's own times by some minutes ([what was compared](#what-it-can-get-wrong)). **Always check with [Delhi Metro](https://www.delhimetrorail.com/) before you travel.**

> Contains information from the India Metro (reclaim.city) Delhi timetable, unofficial, made available under the [Open Database License](https://opendatacommons.org/licenses/odbl/1-0/) (ODbL). Stations: © [OpenStreetMap](https://www.openstreetmap.org/copyright) contributors. [More about this data](delhi_metro/ABOUT_THIS_DATA.md).

| | |
|---|---|
| **Time needed** | About 20 minutes the first time |
| **Cost** | About ₹3.50 to answer the four sample riders. The tests in [Step 4](#step-4-test-it-for-free) are free. |
| **Difficulty** | Intermediate. No coding, but three Gnani services work together. |
| **Languages of the sample** | Hindi, Kannada and Tamil. English works too. See [Which languages does this work with?](#which-languages-does-this-work-with) |
| **What else you need** | A Gnani key with **LLM access** ([why](#2-a-gnani-api-key)). No microphone or other account. |

## Contents

1. [What this does, in plain words](#what-this-does-in-plain-words)
2. [Which languages does this work with?](#which-languages-does-this-work-with)
3. [What it can get wrong](#what-it-can-get-wrong)
4. [What's in this folder](#whats-in-this-folder)
5. [Before you start (one time only)](#before-you-start-one-time-only)
6. [How to copy the commands in this guide](#how-to-copy-the-commands-in-this-guide)
7. [Run it, step by step](#run-it-step-by-step)
8. [Use another city's timetable](#use-another-citys-timetable)
9. [Make it your own](#make-it-your-own)
10. [If something goes wrong](#if-something-goes-wrong)
11. [How it works, in one picture](#how-it-works-in-one-picture)
12. [For developers: how the code works](#for-developers-how-the-code-works)
13. [Privacy](#privacy)
14. [Cost](#cost)
15. [Licence of the data](#licence-of-the-data)
16. [Next steps](#next-steps)

## What this does, in plain words

Imagine a help desk at a Delhi Metro station. It hears the same question all day: "how do I get there?" This voice answers it.

Four made-up riders ask in the sample. Asha asks in Hindi how to reach "the airport", and the voice checks that they mean Terminal 3. John asks in Hindi for the last metro from "Badli", which fits two stations. Ravi asks in Kannada at 00:50, when no metro is running. Mala asks in Tamil from "Udyog Bhawan", the old name of a station.

**You give it:**

| What | What's in it | Example |
|---|---|---|
| `delhi_metro/` | A timetable in **GTFS**, a common format for transit timetables. It is a set of text files with stops, lines, days and times. | `06:39:00,rajiv_chowk:yellow` |
| [city_names.json](delhi_metro/city_names.json) in that folder | How to say each station and line in each language, and the other names people use | "Udyog Bhawan" is Seva Teerth |
| [spoken_lines.json](spoken_lines.json) | Every sentence the voice can say | `"Get off at {stop}."` |
| Rider recordings | One sound file for each thing a rider says | "How do I get from Hauz Khas to the airport?" |

**What happens for each rider:**

| Step | What happens | Which part does it |
|---|---|---|
| Hear | The rider's speech becomes text. | **Prisma**, Gnani's speech-to-text service |
| Hide | A long number, such as a phone number, is replaced by `[number]`. | Fixed rules in the program |
| Note | The start and the end are copied out of the text, and a lookup is asked for. | **Evon**, Gnani's AI writing model |
| Check | Both names and the time are also read by fixed rules. If the two don't agree, the voice asks. | Fixed rules in the program |
| Search | The route, the change and the next departure are found. | Fixed rules, from the timetable |
| Speak | The answer is said out loud. | **Timbre 3**, Gnani's text-to-speech service |

**Evon never chooses a route and never writes a word the rider hears.** It only copies the two stop names. Every stop, line and time in the answer comes from the timetable.

**What the program is built to do:**

- **It says it is an AI.** The program stops if a greeting doesn't say so.
- **It doesn't pick between two stops.** "Badli" fits Samaypur Badli and Haiderpur Badli Mor, so it asks.
- **It doesn't make a rough time sound exact.** This timetable says how often Delhi's trains come, not when each one leaves. So the voice says "about every four minutes" and "by about nine fifteen".
- **It leaves room before the last train.** Riders are told to be there about ten minutes early. If it is too close, the voice says so and gives no promise.
- **It never says when the first train leaves.** This timetable's first trains can be wrong by almost an hour. If the rider asks for one, or no train is running, the voice sends them to Delhi Metro.
- **It says the day.** If the trip isn't today, the answer names the day, such as "Leaving tomorrow".
- **It doesn't make up a trip.** No route, no service today, or a timetable that has ended: it says so, and sends the rider to Delhi Metro.
- **It says where its times come from.** An answer with a route in it calls the timetable unofficial, gives its date, and asks the rider to check with Delhi Metro.
- **It remembers.** When it asks which station or what time, it keeps the rest of the question. "No, to AIIMS" changes only that part.
- **It gives up politely.** After three answers in a row that it can't use, it sends the rider to the counter.

## Which languages does this work with?

| Language | What to expect |
|---|---|
| Hindi (`hi-IN`), Kannada (`kn-IN`), Tamil (`ta-IN`), Indian English (`en-IN`) | Tested with recordings made by Timbre 3 voices. English was tested only by typing with the Delhi timetable. |
| English words inside another language | Common ones work, such as "airport" in a Hindi sentence. |
| Other languages | **Not ready.** The program can say times and dates only in these four. A rider who speaks another one is answered in Hindi. |

The language of the rider's first sentence is used until the end.

**No native speaker has reviewed the Hindi, Kannada and Tamil.** Ask one for each language to read [spoken_lines.json](spoken_lines.json) and [city_names.json](delhi_metro/city_names.json), and to listen to `out/`, before riders use this.

## What it can get wrong

**The timetable itself.** On 25 Dec 2026, some of its times were compared with the journey planner on [Delhi Metro's website](https://www.delhimetrorail.com/), for Monday 28 December:

| What | This timetable | Delhi Metro |
|---|---|---|
| Stations and their order | 37 and 7 | The same |
| Last train, Rajiv Chowk to Millennium City Centre | 23:39 | **23:33** |
| Last train, New Delhi to Airport Terminal 3 | 23:40 | The same |
| First train, New Delhi to Airport Terminal 3 | 4:45 | **5:00** |
| First train, Rajiv Chowk to Millennium City Centre | 6:39 | **5:48** |

- **Last trains** are up to 6 minutes late in this timetable. That is why the voice sends riders 10 minutes early. In all 8 last trains that were compared, that is before the real one.
- **First trains can be wrong in both directions.** So the voice doesn't give a first-train time, and gives no route until 30 minutes after the first train in this timetable. That also means it can say "my timetable shows no train at that time" when Delhi Metro already has one.
- **Trips look longer than they are.** The voice counts a full wait for each train. One trip to the airport came out about 25 minutes longer than on Delhi Metro's planner.
- **It has no holiday timetable.** On a public holiday it answers as on any other day of that week.
- **Only two lines are inside.** Another line can be faster, and most Delhi stations are missing. Terminal 1 of the airport is one of them, and the voice says so.

[The full comparison](delhi_metro/ABOUT_THIS_DATA.md#how-it-compares-with-dmrc) is in the data folder.

**The conversation:**

- **It doesn't understand everyone the first time.** An AI helper that had not seen the word lists wrote 60 sentences for Delhi. On the first try, the fixed rules alone understood 39, asked a question for 21 and got none wrong. In an earlier test with 130 sentences for the made-up city, 92 were understood, 34 led to a question and **4 were wrong**. Those four kinds of mistake were fixed. Another kind can still turn up.
- **Days and times were tested apart.** The AI helper also wrote 60 conversations with days and times, in four languages. 30 of them were kept aside until the end. On the first try, 28 of those 30 ended with the right trip, 2 didn't get to an answer and none got a wrong trip. In the 30 used for fixing, 21 were right on the first try, 9 got no answer and none were wrong.
- **It doesn't know dates.** For "on the 31st" it asks which day. Say "today", "tomorrow" or a weekday.
- **In these tests the rules worked alone.** In a real run Evon reads the sentence too. When the two don't agree, the voice reads the trip back and waits for a "yes".
- **The real run was small, and one rider got no answer.** In the last real run, Asha, John and Ravi were answered. A Tamil rider asked to go to Saket "by nine tomorrow night". Prisma heard "சாகியத்துக்கு" and Evon copied "சாகியம்", so the voice didn't know the stop. It asked again and gave no wrong route. That rider isn't in the sample. Mala's conversation is from an earlier real run, and today's program gives the same answers to it.
- **Some spoken words were unclear to Prisma.** When the answers were played back to it, it missed the arrival time in the Kannada answer and wrote "Seva Teerth" wrongly in the Tamil one. The Hindi answers came back right. Listen to your own answers before riders do.
- **A timetable is a plan.** This doesn't know about delays, strikes, closed stations or crowds.
- **The shortest trip is judged only by when you arrive.** It doesn't look at fares, stairs, lifts or how safe a walk is.
- **It can't go "via" a stop.** If a rider asks for a trip through a certain station, it doesn't follow that.
- **It can't work back from an arrival time.** Asked "reach by nine", it asks when the rider will leave.
- **"The last metro" can be a bus** if your timetable has buses. It finds the last trip on any line.
- **It was not tested** in a noisy station, on a phone line, or with real riders.

**A person must check:** the stop names in each language, the date and credit of the timetable, and first trains, last trains and a few routes on the operator's own site.

## What's in this folder

| File | What it is | Do you need to change it? |
|---|---|---|
| [find_route.py](find_route.py) | **The program itself.** You run this. | No |
| `delhi_metro/` | **The timetable:** two lines of the Delhi Metro, unofficial, with the names in four languages. | **Yes**, to use another city ([how](#use-another-citys-timetable)) |
| [ABOUT_THIS_DATA.md](delhi_metro/ABOUT_THIS_DATA.md) | Where the Delhi timetable comes from, its **own licence** (ODbL), what was changed, and how it compares with Delhi Metro. | Keep it with the data |
| `sample_city/` | **A made-up city** with buses, a night bus and holidays. Its stops and times are not real. The free checks use it. | No |
| [spoken_lines.json](spoken_lines.json) | **Every sentence the voice says**, and its voices. | Only to change the wording ([how](#change-what-the-voice-says)) |
| [dry_run.py](dry_run.py) | **The free tester.** Runs everything against a pretend Gnani service on your computer, so nothing is charged ([Step 4](#step-4-test-it-for-free)). | No |
| [check_routes.py](check_routes.py) | **Free checks** of the routes and of what riders say ([Step 4c](#step-4-test-it-for-free)). Only for the two timetables in this folder. | No |
| [rider_phrases.txt](rider_phrases.txt), [delhi_phrases.txt](delhi_phrases.txt) | 289 things riders say, each with the right answer. Used by the free checks. | Only to add your own |
| [delhi_talks.json](delhi_talks.json) | 60 conversations about days and times, each with the right trip. Used by the free checks. | No |
| [sample_riders.json](sample_riders.json) | What the four riders say, and when they ask. | Only to change the riders |
| `sample_riders/` | **The riders' 7 recordings.** They are Timbre 3 voices, not real people. | No. Use your own instead ([how](#use-your-own-recordings)) |
| [sample_evon_turns.json](sample_evon_turns.json) | What Prisma heard and Evon noted on real runs, saved so the free test can replay it. | No |
| [.env.example](.env.example) | **A template for your private API key** and the Evon settings. You copy it to a file called `.env`. | **Yes, once** ([Step 3](#step-3-add-your-api-key)) |
| [requirements.txt](requirements.txt) | The list of Python add-ons this program needs. | No |
| [sample.mp3](sample.mp3) | What the result sounds like, so you know what to expect. | No |
| `out/` | Appears after your first run. The conversations are saved here. | No |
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

- **Windows:** open this folder (`80-transit-route-finder`) in File Explorer. Click the address bar at the top, type `powershell` and press **Enter**. A blue or black window opens, already inside this folder.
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

**4a. Find a route by typing.** This uses no internet and no key.

**Windows:**

```powershell
python find_route.py route "Hauz Khas" "Terminal 3" --at "2026-12-28 08:02" --language en-IN
```

**Mac:**

```bash
python3 find_route.py route "Hauz Khas" "Terminal 3" --at "2026-12-28 08:02" --language en-IN
```

**You should see:**

```text
trip  2026-12-28
  every  4 min   by 08:30  Hauz Khas -> New Delhi  (yellow)
  change         10 min  at New Delhi
  every 10 min   by 09:13  New Delhi -> Airport Terminal three  (airport)
  en-IN  At Hauz Khas, take the Yellow Line metro towards Samaypur Badli. It comes about every four minutes. Get off at New Delhi. At New Delhi, take the Airport Express metro towards Yashobhoomi Dwarka Sector twenty five. It comes about every ten minutes. By the timetable, you reach Airport Terminal three by about nine fifteen in the morning. This comes from an unofficial timetable dated seven December twenty twenty six. Please check with Delhi Metro before you leave.
```

Leave out `--at` to ask for right now. Leave out `--language` to see the answer in all four languages. For the made-up city with buses, add `--timetable sample_city` and use its stops, such as `"Hill Gate" "Tech Park"`.

**4b. Test the four riders.** This runs the program against a pretend version of Gnani's services. **Nothing is sent and nothing is charged.** The `--no-llm` option means Evon isn't asked: the program replays what Evon noted on real runs, saved in [sample_evon_turns.json](sample_evon_turns.json). The checks and the route search run for real.

**Windows:**

```powershell
python dry_run.py find_route.py ask --no-llm --out out/test
```

**Mac:**

```bash
python3 dry_run.py find_route.py ask --no-llm --out out/test
```

**You should see** all four riders, ending like this:

```text
...
  rider  ஆமாம்
  bot    சேவா தீர்த் நிறுத்தத்தில் யெல்லோ லைன் மெட்ரோ ஏறுங்கள். அது சமய்பூர் பாத்லி நோக்கிப் போகும். சுமார் நான்கு நிமிடத்துக்கு ஒரு முறை வரும். கால அட்டவணைப்படி நீங்கள் சுமார் மாலை ஐந்து மணி நாற்பது நிமிடத்துக்குள் சாந்தினி சௌக் சேருவீர்கள். இந்தத் தகவல் அதிகாரப்பூர்வமற்ற கால அட்டவணையிலிருந்து வந்தது. அதன் தேதி டிசம்பர் ஏழு, இரண்டாயிரத்து இருபத்தி ஆறு. கிளம்பும் முன் டெல்லி மெட்ரோவிடம் கேளுங்கள்.
  -> trip, 51 s
Saved 4 conversations to out\test. Billable characters: 1876. Prisma audio: 16.3 s. Evon: 0 calls, 0 input and 0 output tokens.
Timetable: Contains information from the India Metro (reclaim.city) Delhi timetable, unofficial, made available under the Open Database License (ODbL). Stations: OpenStreetMap contributors.
[dry run] 17 request(s), 1876 billable characters
```

The sound files in `out/test` are only beeps. On a Mac, the folder name shows `/` instead of `\`.

**4c. Check the routes and the phrases.** In the made-up city, a second route finder, written in another way, answers the same 400 questions, and both must arrive at the same minute. For Delhi, 60 trips are compared with trains that come every few minutes, and the last trains with Delhi Metro's own times. Then come 289 rider sentences. Then come 2,238 pretend conversations in four languages, where the voice asks something back or the rider changes one part. Nothing they said may be lost. Last come the 60 conversations about days and times, and the hours of the night when no train can be promised.

**Windows:**

```powershell
python dry_run.py check_routes.py
```

**Mac:**

```bash
python3 dry_run.py check_routes.py
```

**You should see:**

```text
All 10870 checks passed. Two route finders agree on 400 questions. The fixed rules alone understood 245 of 289 rider phrases and guessed none. In 2238 conversations with questions, nothing the rider said was forgotten.
```

"Guessed none" means that for the other 44 sentences the program asks a question. That number includes sentences the word lists were corrected with. The first-try numbers are in [What it can get wrong](#what-it-can-get-wrong).

### Step 5: Answer the sample riders for real

**Where to type this:** in the same terminal window as Steps 1 to 4. Check the line still starts with `(.venv)`. If you closed the window, open a new terminal in this folder ([how](#3-a-terminal-open-in-this-folder)) and run [Step 1b](#step-1-make-a-private-python-space) first.

**Windows:**

```powershell
python find_route.py ask
```

**Mac:**

```bash
python3 find_route.py ask
```

This takes about half a minute when the service isn't busy, and costs about ₹3.50. The sample riders ask at fixed times on 28 and 29 December 2026, so the answers are the same on any day.

**You should see**, for each rider:

| Line starts with | What it shows |
|---|---|
| `bot` | What the rider hears. |
| `rider` | What Prisma heard. |
| `evon` | The two names Evon copied. It isn't asked when the rider answers the voice's own question. |
| `->` | How it ended: `trip`, `first`, `last`, `last_gone`, `too_close`, `no_more`, `no_more_at_all`, `not_that_day`, `no_route`, `not_running` (no train at that time), `first_unsure` (no reliable first-train time), `not_here` (a place that isn't in the timetable), `expired`, `not_started`, `sent to staff` or `not finished`. |

From real runs (`...` marks lines left out here). The first three riders are from the last run, and Mala is from the one before it:

```text
Rider asha_hindi, Mon 28 Dec 2026 08:02:
  bot    नमस्ते! मैं एक एआई असिस्टेंट हूँ। मुझे सिर्फ़ येलो लाइन और एयरपोर्ट एक्सप्रेस का पता है। आप कहाँ से कहाँ जाना चाहते हैं?
  rider  हौस खास से airport कैसे जाऊँ?
    evon   from: हौस खास   to: airport
  bot    क्या आपका मतलब एयरपोर्ट टर्मिनल तीन है?
  rider  हाँ जी
  bot    हौज़ ख़ास से येलो लाइन मेट्रो लीजिए, जो समयपुर बादली की ओर जाती है। यह करीब हर चार मिनट में आती है। नई दिल्ली पर उतरिए। नई दिल्ली से एयरपोर्ट एक्सप्रेस मेट्रो लीजिए, जो यशोभूमि द्वारका सेक्टर पच्चीस की ओर जाती है। यह करीब हर दस मिनट में आती है। टाइमटेबल के हिसाब से आप करीब सुबह सवा नौ बजे तक एयरपोर्ट टर्मिनल तीन पहुँचेंगे। यह जानकारी गैर-आधिकारिक टाइमटेबल से है। उसकी तारीख है, सात दिसंबर दो हज़ार छब्बीस। निकलने से पहले दिल्ली मेट्रो से पूछ लीजिए।
  -> trip, 52 s
Rider john_hindi, Mon 28 Dec 2026 21:40:
  bot    नमस्ते! मैं एक एआई असिस्टेंट हूँ। मुझे सिर्फ़ येलो लाइन और एयरपोर्ट एक्सप्रेस का पता है। आप कहाँ से कहाँ जाना चाहते हैं?
  rider  बादली से HUDA City Centre की आखिरी मेट्रो कितने बजे है?
    evon   from: बादली   to: HUDA City Centre
  bot    मुझे एक से ज़्यादा स्टॉप मिले: समयपुर बादली या हैदरपुर बादली मोड़। आपका कौन सा है?
  rider  पहला वाला
  bot    आज की आखिरी यात्रा यह है। समयपुर बादली पर रात दस बजकर पचास मिनट तक पहुँच जाइए। समयपुर बादली से येलो लाइन मेट्रो लीजिए, जो मिलेनियम सिटी सेंटर की ओर जाती है। यह करीब रात ग्यारह बजे आती है। टाइमटेबल के हिसाब से आप करीब रात बारह बजकर पैंतीस मिनट तक मिलेनियम सिटी सेंटर पहुँचेंगे। यह जानकारी गैर-आधिकारिक टाइमटेबल से है। उसकी तारीख है, सात दिसंबर दो हज़ार छब्बीस। निकलने से पहले दिल्ली मेट्रो से पूछ लीजिए।
  -> last, 53 s
Rider ravi_kannada, Tue 29 Dec 2026 00:50:
  bot    ನಮಸ್ಕಾರ! ನಾನು ಎಐ ಸಹಾಯಕಿ. ನನಗೆ ಯೆಲ್ಲೋ ಲೈನ್ ಮತ್ತು ಏರ್‌ಪೋರ್ಟ್ ಎಕ್ಸ್‌ಪ್ರೆಸ್ ಮಾತ್ರ ಗೊತ್ತು. ನೀವು ಎಲ್ಲಿಂದ ಎಲ್ಲಿಗೆ ಹೋಗಬೇಕು?
  rider  ರಾಜೀವ್ ಚೌಕ್ನಿಂದ ಕುತುಬ್ ಮಿನಾರ್ ಗೆ ಮೆಟ್ರೋ ಇದೆಯಾ?
    evon   from: ರಾಜೀವ್ ಚೌಕ್   to: ಕುತುಬ್ ಮಿನಾರ್
  bot    ವೇಳಾಪಟ್ಟಿಯಲ್ಲಿ ಆ ಸಮಯಕ್ಕೆ ಯಾವುದೇ ಗಾಡಿ ಇಲ್ಲ. ಮೊದಲ ಗಾಡಿಯ ಖಚಿತ ಸಮಯ ನನ್ನ ಬಳಿ ಇಲ್ಲ. ದಯವಿಟ್ಟು ದೆಹಲಿ ಮೆಟ್ರೋವನ್ನು ಕೇಳಿ.
  -> not_running, 24 s
Rider mala_tamil, Mon 28 Dec 2026 17:20:
  bot    வணக்கம்! நான் ஒரு ஏஐ உதவியாளர். எனக்கு யெல்லோ லைன், ஏர்போர்ட் எக்ஸ்பிரஸ் மட்டும் தெரியும். நீங்கள் எங்கிருந்து எங்கே போக வேண்டும்?
  rider  உத்யோக் பவனிலிருந்து சாந்தினி சவுக்ககுக்கு எப்படி போகணும்.
    evon   from: உத்யோக் பவன்   to: சாந்தினி சவுக்ககு
  bot    நீங்கள் சொன்னது சாந்தினி சௌக், சரியா?
  rider  ஆமாம்
  bot    சேவா தீர்த் நிறுத்தத்தில் யெல்லோ லைன் மெட்ரோ ஏறுங்கள். அது சமய்பூர் பாத்லி நோக்கிப் போகும். சுமார் நான்கு நிமிடத்துக்கு ஒரு முறை வரும். கால அட்டவணைப்படி நீங்கள் சுமார் மாலை ஐந்து மணி நாற்பது நிமிடத்துக்குள் சாந்தினி சௌக் சேருவீர்கள். இந்தத் தகவல் அதிகாரப்பூர்வமற்ற கால அட்டவணையிலிருந்து வந்தது. அதன் தேதி டிசம்பர் ஏழு, இரண்டாயிரத்து இருபத்தி ஆறு. கிளம்பும் முன் டெல்லி மெட்ரோவிடம் கேளுங்கள்.
  -> trip, 44 s
...
```

The last lines show what was used, as in [Step 4b](#step-4-test-it-for-free). If the program stops half way, run the same command again: it doesn't pay again for sentences already saved in `out/clips`.

**Look at John's answer.** He picks "the first one" of two stations and still gets the **last** metro. It leaves at 23:00, and the voice says "be there by 22:50".

**Look at Ravi's answer.** He asks at 00:50 at night. The voice says that its timetable shows no train at that time, that it has no reliable first-train time, and to ask Delhi Metro.

**Look at Mala's question.** `உத்யோக் பவன்` ("Udyog Bhawan") is the old name. [city_names.json](delhi_metro/city_names.json) links it to Seva Teerth, and the answer uses the new name.

Prisma and Evon can write a turn differently from run to run, so your run may differ a little.

### Step 6: Look at the results

Open the `out` folder inside this folder. You'll find:

| File | What it is | How to open it |
|---|---|---|
| **asha_hindi.wav** and three more | One whole conversation each, both voices. | Double-click it. |
| **clips/001.wav** and so on | Each sentence the voice spoke. `clips.json` in the same folder says which is which. | Double-click it. |
| **conversations.json** | Every turn: what was heard, what Evon noted, what was said, how it ended, and the route. | Any text editor. |
| **turns.json** | What Prisma heard and Evon noted, in the same form as [sample_evon_turns.json](sample_evon_turns.json). | Any text editor. |

One turn in `conversations.json`:

```json
{
  "heard": "बादली से HUDA City Centre की आखिरी मेट्रो कितने बजे है?",
  "noted": {
    "from": "बादली",
    "to": "HUDA City Centre"
  },
  "said": "मुझे एक से ज़्यादा स्टॉप मिले: समयपुर बादली या हैदरपुर बादली मोड़। आपका कौन सा है?"
}
```

### Step 7 (optional): Make the sample riders again

You only need this if you change [sample_riders.json](sample_riders.json). It has Timbre 3 speak the riders' lines (212 characters, about ₹0.38).

**7a. Make the recordings** in a new folder, so the ones that come with this cookbook stay as they are:

**Windows:**

```powershell
python find_route.py make-sample --out out/sample_riders
```

**Mac:**

```bash
python3 find_route.py make-sample --out out/sample_riders
```

**You should see** one line for each turn, ending `Saved 7 rider turns to ... Billable characters: 212`.

**7b. Answer the new recordings:**

**Windows:**

```powershell
python find_route.py ask --audio out/sample_riders
```

**Mac:**

```bash
python3 find_route.py ask --audio out/sample_riders
```

## Use another city's timetable

A timetable has an owner. **Read its licence on the owner's own page first**, and show the credit it asks for.

These pages were read on 25 Dec 2026. They change, so **check the latest version on the owner's page** before you use a timetable. This is not legal advice.

| Timetable | What its page says | What to know |
|---|---|---|
| **Delhi, unofficial** ([India_GTFS](https://github.com/reclaimchennai/India_GTFS/tree/main/delhi)) | ODbL: credit it, and share a changed version under the same licence. | This is the one in `delhi_metro/`. The zip has 17 lines, so you can take more. Download it from that page. |
| **Delhi, official** | Its open data site, [delhi.transportstack.in](https://delhi.transportstack.in/), listed no data. The last official file had ended on 31 Dec 2025. | Look again: an official file is better than this one. |
| **Hyderabad Metro, official** ([open data page](https://hmrl.co.in/open-data/)) | You may use, change and share the data, also for business. You must write "Contains data provided by Hyderabad Metro Rail Ltd." You must not suggest that they approve your app, or change the data to mislead. | **You must fill in a form with your name and email**, and the link comes by email. [Telangana's portal](https://data.telangana.gov.in/dataset/gtfs-hmrl-hyderabad) lists it as updated on 1 Dec 2026. This program doesn't speak Telugu. |
| **TGSRTC buses, Telangana, official** ([listing](https://data.telangana.gov.in/dataset/telangana-state-road-transport-corporation-tgsrtc-general-transit-feed-specification-gtfs)) | Listed under "Government Open Data License - India". | A form again. Listed as updated on 25 Sep 2026. |
| **Kochi Metro, official** | Its open data terms ask for "Contains data provided by Kochi Metro Rail Limited". | Two public lists of timetables showed that its service dates **ended on 31 Dec 2025**. The program would say "my timetable ended". |

Only the first one was tested with this cookbook.

**1. Copy the lines you want.** This makes a small folder, `my_city`, from the zip you downloaded. Try it now with the made-up city:

**Windows:**

```powershell
python find_route.py extract sample_city --routes BLUE,GREEN
```

**Mac:**

```bash
python3 find_route.py extract sample_city --routes BLUE,GREEN
```

**You should see:**

```text
  agency.txt                1 rows
  stops.txt                12 rows
  routes.txt                2 rows
  trips.txt                72 rows
  stop_times.txt          430 rows
  calendar.txt              1 rows
  feed_info.txt             1 rows
  frequencies.txt           8 rows
  transfers.txt             2 rows
Saved 2 line(s) to my_city. Now fill in my_city\city_names.json: the timetable's date, the credit its licence asks for, and every name in each language.
```

For your own download, write its name in place of `sample_city`. A zip and an unpacked folder both work. If you leave out `--routes`, the program lists the lines it found.

**2. Fill in `my_city/city_names.json`.** The program made it with the English names from the timetable. Add:

| Field | What to put |
|---|---|
| `timetable_date` | The date the operator published it, like `2026-12-01`. Riders hear this date. |
| `credit` | The exact words the licence asks for. It is printed at the end of each run and saved in `conversations.json`. Show it in your own app too. |
| `unofficial` | `true`, unless the operator made the timetable. Then the voice says "unofficial". |
| `operator` | Who riders should ask, in each language, as it fits in "Please ask ...". |
| `covers` | One sentence for the greeting about what is inside, such as "I only know the Yellow Line." It can stay empty. |
| `change_minutes` | The least time to count for a change between platforms. |
| `safety_minutes` | How early to be there for a last train when its time is rough. |
| `opening_minutes` | How long after the first train the voice starts to give routes, when the times are rough. Until then it says to ask the operator. |
| `files` | The files this timetable can't do without. `extract` fills it in. The program stops if one is missing. |
| `not_here` | Places riders ask for that aren't in the timetable, with `say` and `also`. The voice says so. It can stay empty. |
| `say` | The name in each of the four languages. Ask a native speaker. |
| `also` | Other names people use: the old name, the popular name, another spelling. |
| `stops` | The stop ids that are one place for a rider. Put a metro station and its bus stop together here. |

**3. Check it, then ask.** Use `--timetable my_city` with any command:

**Windows:**

```powershell
python find_route.py check --timetable my_city
```

**Mac:**

```bash
python3 find_route.py check --timetable my_city
```

It stops at the first thing that is missing. When it is happy, it lists which service days run today, tomorrow and the day after.

**4. Compare ten trips with the operator's own site** before anyone uses it: a holiday, a Sunday, the last train and a trip with a change among them.

**Get the new timetable when the old one ends.** `check` prints the last day it covers.

## Make it your own

### Change what the voice says

Edit [spoken_lines.json](spoken_lines.json), then run [Step 4c](#step-4-test-it-for-free). Keep these rules:

- **Keep the words in `{curly brackets}`.** The program fills them in, and stops if one is lost.
- **Keep "I am an AI assistant" in every greeting.** The program stops without it.
- **Keep "check with {operator}" in `source` and `source_unofficial`.** A timetable can be out of date.
- **Change all four languages together.**

**The voices.** Write the name exactly as shown: Avinash, Shubham, Prakash, Devansh, Yashraj and Harshad are male, and Shivani, Lakshmi, Kalpana, Vasudha, Chetana, Riyaa and Tarika are female. The Hindi sentences are written for a woman (`नहीं बता सकती`), so change those verbs if you pick a male voice.

**Audio tags.** `<pauses>` adds a short silence, and `<slow>` slows down what follows. The full list is `<giggle>` `<laugh>` `<sigh>` `<exhales>` `<sniffles>` `<yawns>` `<coughs>` `<clears throat>` `<whispers>` `<shouting>` `<excited>` `<slow>` `<pauses>`. Tags count as characters you pay for.

### Use your own recordings

1. Add a rider to a copy of [sample_riders.json](sample_riders.json), with an `id` and one line of text for each turn. Leave out `asked_at` to use the time now.
2. Record each turn and save it as `my_riders/THE_ID/turn_1.wav`, `turn_2.wav` and so on. Each must be 0.3 to 30 seconds. Only record people who have agreed to it.
3. Convert phone recordings with [ffmpeg](https://ffmpeg.org), a free tool. The command is the same on Windows and Mac: `ffmpeg -i turn_1.m4a -ac 1 -ar 24000 turn_1.wav`
4. Run `ask` with `--riders my_riders.json --audio my_riders`.

### Put it in a station or on a phone line

- **Connect a microphone or your phone provider.** Record each turn until about a second of silence, run `transcribe`, then `Talk.reply`, and play the sentence. Keep one `Talk` object for each rider.
- **Tell people they are recorded** if you keep the sound.
- **Add your live alerts.** If a line is closed today, say so before the route. This program can't know it.
- **Make "ask at the counter" true.** Change the `staff` sentence if there is no counter.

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
| `Error from the LLM (Evon or the model in LLM_BASE_URL): ...` | Evon, or the AI service in `LLM_BASE_URL`, refused the request. The rest of the line says why. | Check `GNANI_API_KEY`, or `LLM_API_KEY` and `LLM_BASE_URL`, in `.env`. Or use `--no-llm` for the sample riders ([Step 4b](#step-4-test-it-for-free)). |
| `.env.txt` instead of `.env` (Windows) | Notepad added `.txt` when saving. | Run `ren .env.txt .env` in the terminal. |
| `Error: Could not reach the Timbre API: ...` | The internet connection dropped. | Run the same command again. Sentences already saved are not paid for again. |
| `Error: Could not reach Prisma ... on all 4 tries.` or `Prisma returned 429 on all 4 tries. ...` | The connection dropped, or Prisma was busy. | Wait a minute and run it again. |
| `Error: No stop called '...'. The stops are: ...` | The typed name isn't in the timetable. | Copy a name from the list in the message. |
| `Error: '...' could be: ... Type the full name.` | Two stops fit what you typed. | Type one of the names shown. |
| `Error: The two stops are the same.` | The start and the end are one place. | Change one of them. |
| `Error: '...' is not a time like "2026-12-28 08:02".` | The time after `--at`, or `asked_at`, is written another way. | Write it like the example, in quotes. It is India time. |
| `Error: Give route ids from routes.txt with --routes. This timetable has: ...` | `extract` needs to know which lines to copy. | Copy ids from the list, with commas and no spaces. |
| `Error: ... already has files in it. Give a new folder name with --out.` | `extract` doesn't write over your work. | Add `--out` and a new folder name. |
| `Error: No timetable at ...` or `... is not a zip file. ...` | The path is wrong, or the download is broken. | Check the name, or download it again. |
| `Error: ... has no ... .txt, so it is not a complete GTFS timetable.` or `has no column called ...` | A file or a column is missing. | Download it again, or ask the operator. |
| `Error: ....txt is missing or empty, but city_names.json says this timetable needs it. ...` | A file was lost when the folder was copied. | Copy the timetable folder again. |
| `Error: Can't open .... It is probably open in another program. ...` | Another program, such as a sound player or Excel, has that file open. | Close it there and run the command again. |
| `Error: ... has no calendar.txt or calendar_dates.txt, ...` or `The timetable has no day on which anything runs.` | Nobody can tell which days it runs. | Use another version of the timetable. |
| `Error: The timetable's time zone is ...` | It isn't in India time. | This program only works with Indian timetables. |
| `Error: ... has the date ...` or `... has the time ...` | A date or time in the timetable is written wrongly. | Tell the operator. The message names the file or the trip. |
| `Error: Trip ... goes back in time.`, `Trip ... uses route ...`, `Trip ... has stop_sequence ...`, `stop_times.txt uses stop ...`, `calendar_dates.txt has exception_type ...`, `... needs a start_time, ...` or `The timetable has no trips with times.` | The timetable's files don't fit together. | Use another version, or tell the operator. The program doesn't guess. |
| `Error: Can't say the year ...` | A date is far in the past or future. | Correct the date. |
| `Error: timetable_date in ... must be a date like 2026-12-01.` or `credit in ... is empty. ...` | You haven't filled them in. | See [the fields](#use-another-citys-timetable). |
| `Error: change_minutes in ... must be a whole number from 1 to 30.` or `safety_minutes in ... from 0 to 60.` or `opening_minutes in ... from 0 to 120.` | It is text, or too large. | Write it like `3`. |
| `Error: Give the names file for ... with --names.` | A zip has no names inside. | Add `--names` and your `city_names.json`. |
| `Error: ... has no name for ...`, `Stop ... has trips but no name in ...` or `Route ... has no name in the lines part of ...` | A name is missing in a language. | Add it to `city_names.json`. |
| `Error: The place ... is in ... twice. ...`, `Stop ... is in two places in ...`, `... has no stops.` or `... uses stop ..., which is not in stops.txt.` | `city_names.json` doesn't fit the timetable. | Correct the entry named in the message. |
| `Error: The ... greeting in ... must tell the rider they are talking to an AI.` | A greeting doesn't say it is an AI. | Put back "I am an AI assistant" in that language. |
| `Error: The ... line '...' in ... must contain {...}.`, `has {...}, which the program can't fill in there.` or `has a curly bracket without its pair.` | A word in curly brackets was lost or misspelled. | Compare with the file that came with this cookbook. |
| `Error: ... has no text for: ...` or `has no sentences for ...` | A sentence or a language is missing. | Add it. Compare with the other languages. |
| `Error: fallback_language in ... must be one of: ...` | It names another language. | Use one from the message. |
| `Error: '...' (...) is not a voice this cookbook uses. ...` | A voice name is misspelled. | Copy a name from [the list](#change-what-the-voice-says). |
| `Error: Unknown audio tag(s) [...]` | A tag is misspelled or not supported. | Use only the [13 tags](#change-what-the-voice-says). |
| `Error: Two riders in ... have the same id.`, `The id ... may only have ...` or `... has no turns.` | A rider entry is wrong. | Correct it in the riders file. |
| `Error: Missing field '...' in an input file. ...` | A field is missing or misspelled. | Compare your file with the one that came with this cookbook. |
| `Error: ... is not valid JSON: ...` | A comma, quote or bracket is missing or extra. | Look at the line number in the message. A comma goes between items, but not after the last one. |
| `Error: ... must start with { and end with }, ...` | The file holds a bare list or a single value. | Compare it with the file that came with this cookbook. |
| `Error: ... is not saved as UTF-8. ...` | A program saved the file in another format. | Open it in Notepad, choose **Save as**, and pick **UTF-8** under Encoding. |
| `Error: ...turn_1.wav is missing. Run make-sample first.` | A rider has no recording in the `--audio` folder. | Run [Step 7](#step-7-optional-make-the-sample-riders-again), or add the recording ([how](#use-your-own-recordings)). |
| `Error: ... must be a 16-bit mono WAV at 24000 Hz. ...` or `is not a WAV file this program can read. ...` | The recording is in another format. | Convert it with ffmpeg ([how](#use-your-own-recordings)). |
| `Error: ... Each turn must be 0.3 to 30 seconds.` | A recording is too short or too long. | Trim it, or split it at a pause. |
| `Error: sample_riders is the sample that comes with this cookbook, so it was not replaced. ...` | You ran `make-sample` without `--out`. Nothing was charged. | Add `--out out/sample_riders`. |
| `Error: ... has no saved notes for ...` | You used `--no-llm` with a rider that has none. | Run without `--no-llm`. |
| `Retrying (1 of 3): ...` | A service was busy for a moment. | Nothing. The program tries again by itself. |
| `Error: a check failed: ...` | [check_routes.py](check_routes.py) found a wrong answer. | Undo your last change, or fix what the message names. It only fits the two timetables in this folder. |
| The voice asks "which stop?" for a name everybody knows | That name isn't in `also`. | Add it to [city_names.json](delhi_metro/city_names.json). |
| Hindi looks like `à¤¹` in a file made with `>` (Windows) | PowerShell reads the program's text in an old format. | Run `[Console]::OutputEncoding = [Text.Encoding]::UTF8` first, in the same window. The files in `out/` are not affected. |

## How it works, in one picture

```mermaid
flowchart LR
  A[rider's turn<br/>WAV] --> B[Prisma:<br/>words + language]
  B --> C[Evon: find_route<br/>from + to]
  B --> D[fixed rules:<br/>from + to + when]
  C --> E{same two stops,<br/>one meaning?}
  D --> E
  E -- no --> F[ask the rider]
  E -- yes --> G[search the<br/>timetable]
  G --> H{a trip?}
  H -- yes --> I[line, change, times]
  H -- no --> J[say why not,<br/>ask Delhi Metro]
  F --> K[Timbre 3 speaks]
  I --> K
  J --> K
```

Reading it left to right:

1. **Prisma** writes down the rider's words and works out the language.
2. **Evon** copies the two stop names into one tool call, `find_route`.
3. **Fixed rules** read the same words: the names, "from" and "to", and the time.
4. **Same two stops, one meaning?** If not, the voice asks. It never settles it alone.
5. **The search** uses the timetable of that day, with holidays, night buses and walks.
6. **A trip?** If there is none, it says why: no service today, no train at that hour, too late, no route, or a timetable that has ended.
7. **Timbre 3** speaks the sentence.

## For developers: how the code works

One file, [find_route.py](find_route.py). `Feed` reads the timetable, `find_trip` searches it and `Talk` holds one conversation. None of them uses the network, so you can test them without a key.

### Let the model copy, not decide

Evon gets the rider's words and nothing else: no stop list, no timetable. Whatever it returns must be a piece of the rider's own sentence, or it is ignored.

```python
if f" {span}" not in f" {heard}":  # it may leave out a Kannada or Tamil ending
    span = ""  # Evon may only copy the rider's own words
```

`Talk.understand()` then compares that with what the rules found. If they agree, the search runs. If not, or if Evon gave no usable tool call, the trip is read back for a "yes".

### Match names across four scripts

`place_names()` builds every way to say each stop: the official name, the names in `also`, joined spellings, and each part that is enough to tell stops apart. `endings()` takes off Kannada and Tamil case endings, so `ಸಾಕೇತ್‌ಗೆ` and `சாகேத்துக்கு` both mean "to Saket". A name that only sounds close is offered as a question.

### Search a day, not a table

| GTFS trap | What the code does |
|---|---|
| Holidays | `calendar_dates.txt` adds and removes services on top of `calendar.txt`. |
| `25:10:00` | It is 1:10 at night, and belongs to the day before. At 00:10 last night's trips are still searched. |
| `frequencies.txt` | "Every 10 minutes" is spoken like that. The full gap is counted as waiting, and the arrival is "about", rounded up to five minutes. |
| `timepoint` 0 | The time is rough. The voice says "about", and counts `safety_minutes`. |
| The last train of the day | On a line with rough times, no trip is offered in the last `safety_minutes`. The answer is then `too_close`. |
| The first train of the day | On a line with rough times, no trip is offered before a train of that hour runs, nor in the first `opening_minutes`. The answer is then `not_running` or `first_unsure`. |
| Direction | A trip only runs forward through its own stops. |
| Changes | `transfers.txt` gives the walking time. It is never less than `change_minutes`. |
| Blank times | That stop is never given a time, and `check` tells you how many there are. |
| An ended timetable | The answer is "my timetable ended", not an old time. |
| The computer's own clock | "Now" is always India time. |

`find_trip()` goes in rounds: every stop you can reach with one ride, then two, up to four. It returns the trip that arrives first. `last_trip()` finds the latest start that still gets there.

### Say times without a model

`time_words()` turns seconds into words in each language. The free check says each of the 1,440 minutes of the day in all four languages, reads it back with `read_time()`, and must get the same minute.

### Test against a second route finder

[check_routes.py](check_routes.py) has its own reader and its own search, which plays the day minute by minute and shares no code with `find_route.py`. The arrival times must match, and each fixed departure must be a real row in `stop_times.txt`. For Delhi it lists every train that a "comes every few minutes" line would run, and checks that the rider is never promised an earlier arrival than those trains give. It also holds eight last trains from Delhi Metro's planner: the voice must send riders before each one. For five trips it asks every seven minutes from 22:00 to 7:00, and no rider may be told to wait hours for a morning train.

### Commands and options

`route "FROM" "TO"`: find a route with typed names. `check`: check the files. Both are free.

| Option | Default | Meaning |
|---|---|---|
| `--at` | now | India time, such as `"2026-12-28 08:02"`. Only for `route` |
| `--trip` | `next` | `next`, `first` or `last`. Only for `route` |
| `--language` | all four | Show one language. Only for `route` |
| `--timetable` | `delhi_metro` | A folder of GTFS files, or a GTFS zip. Also for `ask` |
| `--names` | `city_names.json` in the timetable's folder | The names. Needed for a zip. Also for `ask` |
| `--lines` | `spoken_lines.json` | The sentences. Also for `ask` |

`extract FEED`: copy some lines into a small folder, with `--routes` (ids with commas) and `--out` (default `my_city`).

`make-sample`: voice the sample riders, with `--riders`, `--out` and `--force` (replace the sample that comes with this cookbook).

`ask`: answer every rider.

| Option | Default | Meaning |
|---|---|---|
| `--riders` | `sample_riders.json` | Who asks, when, and how many turns |
| `--audio` | `sample_riders` | Folder with `RIDER_ID/turn_N.wav` |
| `--out` | `out` | Where to save everything |
| `--llm` / `--no-llm` | `--llm` | `--no-llm` replays the notes in `--replay` instead of asking Evon |
| `--replay` | `sample_evon_turns.json` | The saved notes used by `--no-llm` |

Defaults are found next to the script, so it runs from any folder. `extract` is different: it saves in the folder you are in.

## Privacy

Where someone goes, and when, is personal.

**What leaves your computer:** Prisma gets each recording. Evon gets the rider's words. Timbre 3 gets the sentences to speak, with the stops and times. The timetable is not sent anywhere.

**Long numbers are hidden** before the words go to Evon or are saved: a phone number, a card number or a four digit PIN becomes `[number]`. It can miss one that is said in an unusual way. **The recording itself is not changed**, so Prisma still gets it, and `out/` still has the sound.

**What stays in `out/`:** the sound and the words. Limit who can open the folder, and delete it when you no longer need it.

The riders in this cookbook and the city in `sample_city/` are made up.

## Cost

The four sample riders in [Step 5](#step-5-answer-the-sample-riders-for-real):

| Service | Used | Cost |
|---|---|---|
| **Timbre 3** | 1,876 characters | ₹3.38 |
| **Prisma** | 16.3 seconds of audio | ₹0.09 |
| **Evon** | 4 requests, about 1,790 input and 160 output tokens (a token is a small piece of text an AI model is billed by) | ₹0.03 |
| **Total** | | **about ₹3.50** |

The characters and seconds are for the four riders in the sample, counted as in a first run. On the day of the test, some sentences were already saved in `out/clips` and weren't paid for again.

`make-sample` uses 212 more Timbre characters (₹0.38). You don't need it for the sample riders.

The rates this cookbook uses:

| Service | What it does | Price |
|---|---|---|
| **Timbre 3** (`timbre-v3.0`) | Text to speech | ₹18 per 10,000 characters (₹1.80 per 1,000). Tags count as characters, angle brackets included. |
| **Prisma REST** (`prisma-v3.0`) | Speech to text from a file | ₹20 per hour of audio (about ₹0.33 a minute) |
| **Evon** (`evon-v3.5`) | AI writing | Per 1 million tokens: ₹14 input, ₹55 output, ₹4 cached input |

Rates are from [app.gnani.ai](https://app.gnani.ai) as of 25 Nov 2026 and can change, so check there before you plan a budget. Most of the cost is the long spoken answer, so shorter sentences in [spoken_lines.json](spoken_lines.json) cost less.

> **Last tested:** 25 Dec 2026 with `prisma-v3.0`, `evon-v3.5` and `timbre-v3.0`, Python 3.14. Tested on recordings made with Timbre 3 voices and an unofficial timetable, not with real riders. The Hindi, Kannada and Tamil were not reviewed by native speakers.

## Licence of the data

The timetable in `delhi_metro/` has **its own licence, the ODbL**, with credit to India Metro (reclaim.city) and © OpenStreetMap contributors ([details](delhi_metro/ABOUT_THIS_DATA.md)). The program and everything else here keep the Apache License 2.0 of the cookbooks.

## Next steps

Other cookbooks that build on this one:

- **Railway station announcements**, to say delays and platform changes in several languages
- **Clinic appointment booking by phone**, where Evon uses tools to change a calendar during a call
- **Insurance claim status line**, the same "the model never says a number" idea on a phone line

<details>
<summary><strong>Full script</strong> (the whole of find_route.py, for reading on the web)</summary>

```python find_route.py
"""Bus and metro route finder by voice: a rider asks in Hindi, Kannada, Tamil or English, the timetable answers.

Find a route with typed stop names (free, no key):
    python3 find_route.py route "Hauz Khas" "Terminal 3" --at "2026-12-28 08:02"
Check your timetable files (free, no key):
    python3 find_route.py check
Make the sample riders once (Timbre 3 voices made-up riders):
    python3 find_route.py make-sample
Answer the riders: Prisma hears, Evon notes the stops, fixed code finds the route, Timbre 3 speaks:
    python3 find_route.py ask
Make a small city folder from a GTFS zip you downloaded (free, no key):
    python3 find_route.py extract my_feed.zip --routes RED,BLUE --out my_city
"""

from __future__ import annotations

import argparse
import csv
import datetime as dt
import difflib
import functools
import io
import json
import os
import re
import string
import sys
import time
import unicodedata
import wave
import zipfile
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

RATE = 24000  # riders and replies share it, so a whole conversation joins into one file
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

LANGUAGES = ("hi-IN", "kn-IN", "ta-IN", "en-IN")
INDIA = dt.timezone(dt.timedelta(hours=5, minutes=30))  # India has one time zone and no summer time
DAY = 86400
MAX_RIDES = 4  # up to three changes
LOOK_AHEAD = 7  # days to look ahead for the next service
MAX_LOST = 3  # questions in a row the rider's answer didn't settle, then staff take over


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


def plain(text: str) -> str:
    """One spelling for what people and Prisma write in several ways: capitals, nukta dots, nasal marks, digits."""
    text = unicodedata.normalize("NFKD", text.lower())
    text = unicodedata.normalize("NFC", text.replace("\u093c", "").replace("\u0901", "\u0902"))
    text = re.sub("[\u200b-\u200d]", "", text).replace("’", "'")
    text = "".join(str(unicodedata.digit(c)) if c.isdigit() else c for c in text)
    text = re.sub(r"\b([ap])\.\s?m\b\.?", r"\1m", text)
    text = re.sub(r"(\d)[.:](?=\d\d(?!\d))", r"\1:", text)  # 7.45 and 7:45 are the same clock time
    text = re.sub(r"(\d)(?=[^\W\d_])", r"\1 ", text)  # 6pm, 8बजे
    return " ".join(re.sub(r"[^\w\s:\u0900-\u0dff]|[।॥]|(?<!\d):|:(?!\d)", " ", text).split())


# ---------------------------------------------------------------------------
# Numbers, times and dates in four languages, by fixed rules. No AI model writes a time.
# ---------------------------------------------------------------------------
HINDI = ("शून्य एक दो तीन चार पाँच छह सात आठ नौ दस ग्यारह बारह तेरह चौदह पंद्रह सोलह सत्रह अठारह उन्नीस बीस इक्कीस बाईस तेईस "
         "चौबीस पच्चीस छब्बीस सत्ताईस अट्ठाईस उनतीस तीस इकतीस बत्तीस तैंतीस चौंतीस पैंतीस छत्तीस सैंतीस अड़तीस उनतालीस चालीस "
         "इकतालीस बयालीस तैंतालीस चवालीस पैंतालीस छियालीस सैंतालीस अड़तालीस उनचास पचास इक्यावन बावन तिरपन चौवन पचपन छप्पन "
         "सत्तावन अट्ठावन उनसठ").split()
KANNADA = ("ಸೊನ್ನೆ ಒಂದು ಎರಡು ಮೂರು ನಾಲ್ಕು ಐದು ಆರು ಏಳು ಎಂಟು ಒಂಬತ್ತು ಹತ್ತು ಹನ್ನೊಂದು ಹನ್ನೆರಡು ಹದಿಮೂರು ಹದಿನಾಲ್ಕು ಹದಿನೈದು ಹದಿನಾರು "
           "ಹದಿನೇಳು ಹದಿನೆಂಟು ಹತ್ತೊಂಬತ್ತು").split()
for ten in "ಇಪ್ಪತ್ತ ಮೂವತ್ತ ನಲವತ್ತ ಐವತ್ತ".split():
    KANNADA += [ten + end for end in "ು ೊಂದು ೆರಡು ಮೂರು ನಾಲ್ಕು ೈದು ಾರು ೇಳು ೆಂಟು ೊಂಬತ್ತು".split()]
TAMIL = ("பூஜ்ஜியம் ஒன்று இரண்டு மூன்று நான்கு ஐந்து ஆறு ஏழு எட்டு ஒன்பது பத்து பதினொன்று பன்னிரண்டு பதிமூன்று பதினான்கு பதினைந்து "
         "பதினாறு பதினேழு பதினெட்டு பத்தொன்பது").split()
for ten, joined in (("இருபது", "இருபத்தி"), ("முப்பது", "முப்பத்தி"), ("நாற்பது", "நாற்பத்தி"), ("ஐம்பது", "ஐம்பத்தி")):
    TAMIL += [ten] + [f"{joined} {unit}" for unit in TAMIL[1:10]]
ENGLISH = ("zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen "
           "seventeen eighteen nineteen").split()
for ten in "twenty thirty forty fifty".split():
    ENGLISH += [ten] + [f"{ten} {unit}" for unit in ENGLISH[1:10]]
NUMBERS = {"hi-IN": HINDI, "kn-IN": KANNADA, "ta-IN": TAMIL, "en-IN": ENGLISH}
# Four parts of the day: from 4, 12, 16 and 20 o'clock (Tamil says night from 19).
PERIODS = {"hi-IN": ("सुबह", "दोपहर", "शाम", "रात"), "kn-IN": ("ಬೆಳಿಗ್ಗೆ", "ಮಧ್ಯಾಹ್ನ", "ಸಂಜೆ", "ರಾತ್ರಿ"),
           "ta-IN": ("காலை", "மதியம்", "மாலை", "இரவு"),
           "en-IN": ("in the morning", "in the afternoon", "in the evening", "at night")}
MONTHS = {
    "hi-IN": "जनवरी फ़रवरी मार्च अप्रैल मई जून जुलाई अगस्त सितंबर अक्टूबर नवंबर दिसंबर".split(),
    "kn-IN": "ಜನವರಿ ಫೆಬ್ರವರಿ ಮಾರ್ಚ್ ಏಪ್ರಿಲ್ ಮೇ ಜೂನ್ ಜುಲೈ ಆಗಸ್ಟ್ ಸೆಪ್ಟೆಂಬರ್ ಅಕ್ಟೋಬರ್ ನವೆಂಬರ್ ಡಿಸೆಂಬರ್".split(),
    "ta-IN": "ஜனவரி பிப்ரவரி மார்ச் ஏப்ரல் மே ஜூன் ஜூலை ஆகஸ்ட் செப்டம்பர் அக்டோபர் நவம்பர் டிசம்பர்".split(),
    "en-IN": "January February March April May June July August September October November December".split(),
}
WEEKDAYS = {
    "hi-IN": "सोमवार मंगलवार बुधवार गुरुवार शुक्रवार शनिवार रविवार".split(),
    "kn-IN": "ಸೋಮವಾರ ಮಂಗಳವಾರ ಬುಧವಾರ ಗುರುವಾರ ಶುಕ್ರವಾರ ಶನಿವಾರ ಭಾನುವಾರ".split(),
    "ta-IN": "திங்கட்கிழமை செவ்வாய்க்கிழமை புதன்கிழமை வியாழக்கிழமை வெள்ளிக்கிழமை சனிக்கிழமை ஞாயிற்றுக்கிழமை".split(),
    "en-IN": "Monday Tuesday Wednesday Thursday Friday Saturday Sunday".split(),
}
NEAR_DAYS = {"hi-IN": ("आज", "कल"), "kn-IN": ("ಇವತ್ತು", "ನಾಳೆ"), "ta-IN": ("இன்று", "நாளை"), "en-IN": ("today", "tomorrow")}


def day_words(day: dt.date, today: dt.date, code: str) -> dict:
    """{day} goes with a noun ("Sunday's last trip"), {on} stands alone ("on Sunday")."""
    gap = (day - today).days
    if gap in (0, 1):
        on = NEAR_DAYS[code][gap]
        return {"on": on, "day": {"ಇವತ್ತು": "ಇವತ್ತಿನ", "ನಾಳೆ": "ನಾಳೆಯ", "இன்று": "இன்றைய", "நாளை": "நாளைய"}.get(on, on)}
    name = WEEKDAYS[code][day.weekday()]
    return {"hi-IN": {"on": f"{name} को", "day": name}, "kn-IN": {"on": name, "day": f"{name}ದ"},
            "ta-IN": {"on": name, "day": name}, "en-IN": {"on": f"on {name}", "day": f"on {name}"}}[code]


def period_word(hour: int, code: str) -> str:
    hour %= 24
    part = 3 if hour < 4 or hour >= (19 if code == "ta-IN" else 20) else 0 if hour < 12 else 1 if hour < 16 else 2
    return PERIODS[code][part]


def hour_words(hour: int, code: str) -> str:
    """The hour as it is said before "o'clock": Tamil shortens one and eleven."""
    hour = hour % 12 or 12
    return {("ta-IN", 1): "ஒரு", ("ta-IN", 11): "பதினொரு"}.get((code, hour), NUMBERS[code][hour])


def minute_count(n: int, code: str) -> str:
    """A number that stands before the word "minutes"."""
    words = NUMBERS[code][n] if n < 60 else str(n)
    return re.sub("ஒன்று$", "ஒரு", words)


def time_words(seconds: int, code: str, form: str = "at") -> str:
    """36300 -> 'सुबह दस बजकर पाँच मिनट पर'. form: at (at ten), by (by ten), plain (ten o'clock)."""
    minutes = seconds // 60
    hour, minute = minutes // 60 % 24, minutes % 60
    part, h = period_word(hour, code), hour_words(hour, code)
    if code == "en-IN":
        tail = "" if not minute else f" oh {ENGLISH[minute]}" if minute < 10 else f" {ENGLISH[minute]}"
        return f"{h}{tail} {part}"
    if code == "hi-IN":
        if minute == 30:
            return f"{part} " + {1: "डेढ़ बजे", 2: "ढाई बजे"}.get(hour % 12, f"साढ़े {h} बजे")
        if minute == 15:
            return f"{part} सवा {h} बजे"
        if minute == 45:
            return f"{part} पौने {hour_words(hour + 1, code)} बजे"
        return f"{part} {h} बजे" if not minute else f"{part} {h} बजकर {HINDI[minute]} मिनट" + (" पर" if form == "at" else "")
    if code == "kn-IN":
        ends = {"at": ("ಗಂಟೆಗೆ", "ನಿಮಿಷಕ್ಕೆ"), "by": ("ಗಂಟೆಯ", "ನಿಮಿಷದ"), "plain": ("ಗಂಟೆಯ", "ನಿಮಿಷದ")}[form]
        return f"{part} {h} {ends[0]}" if not minute else f"{part} {h} ಗಂಟೆ {minute_count(minute, code)} {ends[1]}"
    ends = {"at": ("மணிக்கு", "நிமிடத்துக்கு"), "by": ("மணிக்குள்", "நிமிடத்துக்குள்"), "plain": ("மணி", "நிமிடம்")}[form]
    return f"{part} {h} {ends[0]}" if not minute else f"{part} {h} மணி {minute_count(minute, code)} {ends[1]}"


def date_words(day: dt.date, code: str) -> str:
    """2026-12-01 -> 'one December twenty twenty six'. Years 2020 to 2059."""
    names, year = NUMBERS[code], day.year - 2000
    if not 20 <= year < 60:
        raise ValueError(f"Can't say the year {day.year}. Dates in the timetable must be from 2020 to 2059.")
    month = MONTHS[code][day.month - 1]
    if code == "hi-IN":
        return f"{names[day.day]} {month} दो हज़ार {names[year]}"
    if code == "kn-IN":
        return f"{month} {names[day.day]}, ಎರಡು ಸಾವಿರದ {names[year]}"
    if code == "ta-IN":
        return f"{month} {names[day.day]}, இரண்டாயிரத்து {names[year]}"
    return f"{names[day.day]} {month} twenty {names[year]}"


# ---------------------------------------------------------------------------
# The timetable: GTFS files from a folder or a zip
# ---------------------------------------------------------------------------
NEEDED = {"agency": ("agency_timezone",), "stops": ("stop_id", "stop_name"), "routes": ("route_id",),
          "trips": ("route_id", "service_id", "trip_id"),
          "stop_times": ("trip_id", "arrival_time", "departure_time", "stop_id", "stop_sequence")}
OPTIONAL = {"calendar": ("service_id", "start_date", "end_date"), "calendar_dates": ("service_id", "date", "exception_type"),
            "feed_info": (), "frequencies": ("trip_id", "start_time", "end_time", "headway_secs"),
            "transfers": ("from_stop_id", "to_stop_id")}
WEEK = ("monday", "tuesday", "wednesday", "thursday", "friday", "saturday", "sunday")


def read_tables(source: Path) -> dict[str, list[dict]]:
    """Every GTFS table the program uses, as rows of text. Takes a folder of .txt files or the publisher's zip."""
    wanted = {f"{name}.txt": name for name in (*NEEDED, *OPTIONAL)}
    raw: dict[str, bytes] = {}
    if source.is_dir():
        raw = {name: (source / file).read_bytes() for file, name in wanted.items() if (source / file).is_file()}
    elif source.is_file():
        try:
            with zipfile.ZipFile(source) as z:
                for info in z.infolist():
                    name = wanted.get(info.filename.rsplit("/", 1)[-1])
                    if name and not info.filename.startswith("__MACOSX"):
                        raw[name] = z.read(info)
        except zipfile.BadZipFile:
            raise ValueError(f"{source.name} is not a zip file. Download the timetable again.") from None
    else:
        raise ValueError(f"No timetable at {source}. Give a folder of GTFS .txt files, or a GTFS zip.")
    tables = {}
    for name, fields in (NEEDED | OPTIONAL).items():
        if name not in raw:
            if name in NEEDED:
                raise ValueError(f"{source.name} has no {name}.txt, so it is not a complete GTFS timetable.")
            tables[name] = []
            continue
        try:
            text = raw[name].decode("utf-8-sig")
        except UnicodeDecodeError:
            raise ValueError(f"{name}.txt in {source.name} is not saved as UTF-8.") from None
        rows = csv.DictReader(io.StringIO(text, newline=""), skipinitialspace=True)
        columns = [(c or "").strip() for c in rows.fieldnames or []]
        if missing := [f for f in fields if f not in columns]:
            raise ValueError(f"{name}.txt in {source.name} has no column called {', '.join(missing)}.")
        rows.fieldnames = columns
        tables[name] = [{k: (v or "").strip() for k, v in row.items() if k and isinstance(v, (str, type(None)))}
                        for row in rows]
    if not tables["calendar"] and not tables["calendar_dates"]:
        raise ValueError(f"{source.name} has no calendar.txt or calendar_dates.txt, so nobody can tell which days it runs.")
    return tables


def gtfs_date(value: str, where: str) -> dt.date:
    if not re.fullmatch(r"\d{8}", value):
        raise ValueError(f"{where} has the date {value!r}. GTFS dates look like 20261201.")
    try:
        return dt.date(int(value[:4]), int(value[4:6]), int(value[6:]))
    except ValueError:
        raise ValueError(f"{where} has the date {value!r}, which is not a real day.") from None


def gtfs_time(value: str, where: str) -> int | None:
    """'25:10:00' -> 90600 seconds after midnight of the service day. Trips after midnight count past 24:00."""
    if not value:
        return None
    match = re.fullmatch(r"(\d{1,2}):([0-5]\d):([0-5]\d)", value)
    if not match:
        raise ValueError(f"{where} has the time {value!r}. GTFS times look like 08:05:00.")
    h, m, s = map(int, match.groups())
    return h * 3600 + m * 60 + s


class Feed:
    """A timetable that has been read and checked."""

    def __init__(self, source: Path):
        t = read_tables(source)
        self.filled = {name for name, rows in t.items() if rows}
        self.warnings: list[str] = []
        zones = {a["agency_timezone"] for a in t["agency"]}
        if not zones or not zones <= {"Asia/Kolkata", "Asia/Calcutta"}:
            raise ValueError(f"The timetable's time zone is {', '.join(sorted(zones)) or 'missing'}. "
                             "This program only works with India time (Asia/Kolkata).")
        self.stops = {s["stop_id"]: s for s in t["stops"]}
        self.routes = {r["route_id"]: r for r in t["routes"]}
        self.parent = {i: s.get("parent_station") or i for i, s in self.stops.items()}

        self.weekly = [(c["service_id"], [c.get(d) == "1" for d in WEEK], gtfs_date(c["start_date"], "calendar.txt"),
                        gtfs_date(c["end_date"], "calendar.txt")) for c in t["calendar"]]
        self.exceptions: dict[dt.date, dict[str, bool]] = {}
        for c in t["calendar_dates"]:
            if c["exception_type"] not in ("1", "2"):
                raise ValueError(f"calendar_dates.txt has exception_type {c['exception_type']!r}. It must be 1 or 2.")
            day = gtfs_date(c["date"], "calendar_dates.txt")
            self.exceptions.setdefault(day, {})[c["service_id"]] = c["exception_type"] == "1"
        starts = [w[2] for w in self.weekly] + [d for d, e in self.exceptions.items() if True in e.values()]
        ends = [w[3] for w in self.weekly] + [d for d, e in self.exceptions.items() if True in e.values()]
        if not starts:
            raise ValueError("The timetable has no day on which anything runs.")
        self.first_day, self.last_day = min(starts), max(ends)
        for info in t["feed_info"][:1]:  # the publisher's own dates win when they are shorter
            if info.get("feed_start_date"):
                self.first_day = max(self.first_day, gtfs_date(info["feed_start_date"], "feed_info.txt"))
            if info.get("feed_end_date"):
                self.last_day = min(self.last_day, gtfs_date(info["feed_end_date"], "feed_info.txt"))

        calls: dict[str, list] = {}
        for row in t["stop_times"]:
            if row["stop_id"] not in self.stops:
                raise ValueError(f"stop_times.txt uses stop {row['stop_id']!r}, which is not in stops.txt.")
            if not row["stop_sequence"].isdigit():
                raise ValueError(f"Trip {row['trip_id']} in stop_times.txt has stop_sequence {row['stop_sequence']!r}, not a number.")
            where = f"Trip {row['trip_id']} in stop_times.txt"
            arrive, leave = gtfs_time(row["arrival_time"], where), gtfs_time(row["departure_time"], where)
            arrive, leave = leave if arrive is None else arrive, arrive if leave is None else leave
            calls.setdefault(row["trip_id"], []).append((
                int(row["stop_sequence"]), row["stop_id"], arrive, leave,
                row.get("pickup_type", "") in ("", "0"), row.get("drop_off_type", "") in ("", "0")))
        windows: dict[str, list] = {}
        for f in t["frequencies"]:
            where = f"Trip {f['trip_id']} in frequencies.txt"
            start, end = gtfs_time(f["start_time"], where), gtfs_time(f["end_time"], where)
            if start is None or end is None or not f["headway_secs"].isdigit() or int(f["headway_secs"]) < 1:
                raise ValueError(f"{where} needs a start_time, an end_time and a headway_secs above 0.")
            windows.setdefault(f["trip_id"], []).append((start, end, int(f["headway_secs"]), f.get("exact_times") == "1"))

        # A run is one vehicle: (route, trip, calls, None, rough), or a "comes every N minutes" window: (..., (start, end, every), True).
        # rough: the timetable gives no exact time (a window, or timepoint 0 in stop_times.txt). The bot then says "about".
        guessed = {row["trip_id"] for row in t["stop_times"] if row.get("timepoint") == "0"}
        self.runs: dict[str, list] = {}
        blank = 0
        for trip in t["trips"]:
            if trip["route_id"] not in self.routes:
                raise ValueError(f"Trip {trip['trip_id']} uses route {trip['route_id']!r}, which is not in routes.txt.")
            stops = sorted(calls.get(trip["trip_id"], []), key=lambda c: c[0])
            blank += sum(c[2] is None for c in stops)
            stops = [c[1:] for c in stops if c[2] is not None]  # a stop with no time can't be promised to anyone
            if len(stops) < 2:
                continue
            if any(b[1] < a[2] for a, b in zip(stops, stops[1:])) or any(c[2] < c[1] for c in stops):
                raise ValueError(f"Trip {trip['trip_id']} in stop_times.txt goes back in time.")
            runs = self.runs.setdefault(trip["service_id"], [])
            if trip["trip_id"] not in windows:
                runs.append((trip["route_id"], trip["trip_id"], stops, None, trip["trip_id"] in guessed))
                continue
            zero = stops[0][2]
            moved = [(s, a - zero, d - zero, up, off) for s, a, d, up, off in stops]
            for start, end, every, exact in windows[trip["trip_id"]]:
                if exact:  # the vehicles leave at exact times, so each one is an ordinary trip
                    runs += [(trip["route_id"], trip["trip_id"], [(s, a + at, d + at, up, off) for s, a, d, up, off in moved],
                              None, trip["trip_id"] in guessed) for at in range(start, end, every)]
                else:
                    runs.append((trip["route_id"], trip["trip_id"], moved, (start, end, every), True))
        if not self.runs:
            raise ValueError("The timetable has no trips with times.")
        self.last_of_day: dict[tuple, int] = {}  # (service, route, first stop) -> the last rough departure from there
        for service, runs in self.runs.items():
            for route, _, stops, window, rough in runs:
                if rough:
                    key = (service, route, stops[0][0])
                    self.last_of_day[key] = max(self.last_of_day.get(key, 0), window[1] if window else stops[0][2])
        if blank:
            self.warnings.append(f"{blank} stop times are blank. The program never gives a time for those stops.")

        self.transfer_rows, skipped = {}, 0
        for row in t["transfers"]:
            if row.get("from_route_id") or row.get("to_route_id") or row.get("from_trip_id") or row.get("to_trip_id") \
                    or row.get("transfer_type", "") not in ("", "0", "1", "2", "3"):
                skipped += 1  # rules for one route or trip only
                continue
            self.transfer_rows[row["from_stop_id"], row["to_stop_id"]] = (row.get("transfer_type") or "0",
                                                                         row.get("min_transfer_time", ""))
        if skipped:
            self.warnings.append(f"{skipped} rows in transfers.txt are for one route or trip only. The program ignores them.")

    def services(self, day: dt.date) -> set[str]:
        """The services that run on this day: the weekly pattern, then the exceptions (holidays)."""
        running = {s for s, week, start, end in self.weekly if week[day.weekday()] and start <= day <= end}
        for service, added in self.exceptions.get(day, {}).items():
            (running.add if added else running.discard)(service)
        return running


class City:
    """A timetable, plus the names people use for its stops and lines."""

    def __init__(self, feed: Feed, path: Path):
        data = load_json(path)
        self.feed, self.path = feed, path
        try:
            self.dated = dt.date.fromisoformat(data["timetable_date"])
        except (TypeError, ValueError):
            raise ValueError(f"timetable_date in {path.name} must be a date like 2026-12-01.") from None
        self.credit = str(data["credit"]).strip()
        if not self.credit:
            raise ValueError(f"credit in {path.name} is empty. Write who published the timetable.")
        self.change = data.get("change_minutes", 3)
        if type(self.change) is not int or not 1 <= self.change <= 30:
            raise ValueError(f"change_minutes in {path.name} must be a whole number from 1 to 30.")
        self.safety = data.get("safety_minutes", 0) * 60 if type(data.get("safety_minutes", 0)) is int else -1
        if not 0 <= self.safety <= 3600:
            raise ValueError(f"safety_minutes in {path.name} must be a whole number from 0 to 60.")
        self.opening = data.get("opening_minutes", 0) * 60 if type(data.get("opening_minutes", 0)) is int else -1
        if not 0 <= self.opening <= 7200:
            raise ValueError(f"opening_minutes in {path.name} must be a whole number from 0 to 120.")
        for name in data.get("files", []):  # without frequencies.txt, "every four minutes" would turn into one train a day
            if name not in feed.filled:
                raise ValueError(f"{name}.txt is missing or empty, but {path.name} says this timetable needs it. "
                                 "Copy the timetable folder again.")
        self.elsewhere = {i: e for i, e in enumerate(data.get("not_here", []))}  # known places this timetable doesn't have
        for e in self.elsewhere.values():
            self.need_names(e["say"], "a place in not_here")
        self.unofficial = data.get("unofficial", False)
        self.operator, self.covers = data["operator"], data.get("covers", {})
        self.need_names(self.operator, "operator")
        self.places, self.place_of = {}, {}
        for place in data["places"]:
            pid = place["id"]
            if pid in self.places:
                raise ValueError(f"The place {pid} is in {path.name} twice. Keep one.")
            if not place["stops"]:
                raise ValueError(f"{pid} in {path.name} has no stops.")
            for stop in place["stops"]:
                if stop not in feed.stops:
                    raise ValueError(f"{pid} in {path.name} uses stop {stop!r}, which is not in stops.txt.")
                if stop in self.place_of:
                    raise ValueError(f"Stop {stop} is in two places in {path.name}: {self.place_of[stop]} and {pid}.")
                self.place_of[stop] = pid
            self.need_names(place["say"], pid)
            self.places[pid] = place
        used = {c[0] for runs in feed.runs.values() for run in runs for c in run[2]}
        for stop in sorted(used - set(self.place_of)):
            parent = feed.parent[stop]
            if parent not in self.place_of:
                raise ValueError(f"Stop {stop} ({feed.stops[stop]['stop_name']}) has trips but no name in {path.name}. Add it to places.")
            self.place_of[stop] = self.place_of[parent]
        self.lines = data["lines"]
        for route in sorted({run[0] for runs in feed.runs.values() for run in runs}):
            if route not in self.lines:
                raise ValueError(f"Route {route} has no name in the lines part of {path.name}.")
            self.need_names(self.lines[route], f"route {route}")
        self.stops_at: dict[str, list[str]] = {}
        for stop in sorted(used):
            self.stops_at.setdefault(self.place_of[stop], []).append(stop)
        self.walks = self.find_walks(used)
        self.names = place_names(self.places)

    def need_names(self, names: dict, what: str) -> None:
        if missing := [code for code in LANGUAGES if not str(names.get(code, "")).strip()]:
            raise ValueError(f"{what} in {self.path.name} has no name for {', '.join(missing)}.")
        for name in names.values():
            check_tags(name)

    def find_walks(self, used: set[str]) -> dict[str, dict[str, int]]:
        """Seconds to change from one stop to another: transfers.txt, but inside one place never less than change_minutes."""
        feed, usual = self.feed, self.change * 60
        family: dict[str, set[str]] = {}
        for stop in used:
            family.setdefault(stop, {stop}).add(stop)
            family.setdefault(feed.parent[stop], set()).add(stop)
        walks = {a: {b: usual for b in self.stops_at[self.place_of[a]]} for a in used}
        # Rows for a whole station first, so a row for one platform wins.
        rows = sorted(feed.transfer_rows.items(), key=lambda row: (row[0][0] in used) + (row[0][1] in used))
        for (a, b), (kind, least) in rows:
            for x in family.get(a, ()):
                for y in family.get(b, ()):
                    if kind == "3":
                        walks[x].pop(y, None)
                    else:
                        walks[x][y] = int(least) if least.isdigit() else 0 if kind == "1" else usual
                        if kind != "1" and self.place_of[x] == self.place_of[y]:
                            walks[x][y] = max(walks[x][y], usual)
        return walks


# ---------------------------------------------------------------------------
# The route finder: rounds of "ride, then change", earliest arrival first. No AI model in here.
# ---------------------------------------------------------------------------
def find_trip(city: City, origin: str, goal: str, day: dt.date, start: int, nights: tuple = (-1, 0),
              safety: int | None = None) -> list[dict] | None:
    """The earliest arrival when leaving after `start` seconds past midnight of `day`. On a tie, fewer rides, then
    the later start. nights: -1 also looks at yesterday's trips that run past midnight. safety: how many seconds early to be for the last train when
    its time is rough (default: the city's own). Returns a list of legs."""
    safety = city.safety if safety is None else safety
    best = _search(city, origin, goal, day, start, nights, safety)
    while best:  # the same arrival with a later start means less waiting on the way
        first = next((leg for leg in best if leg["kind"] == "ride"), None)
        if not first or first["every"] or first["about"]:
            break
        walk = best[0]["seconds"] if best[0]["kind"] == "walk" else 0
        later = _search(city, origin, goal, day, first["leave"] - walk + 1, nights, safety)
        if not later or later[-1]["arrive"] > best[-1]["arrive"] or len(later) > len(best):
            break
        best = later
    return best


def _search(city: City, origin: str, goal: str, day: dt.date, start: int, nights: tuple, safety: int) -> list[dict] | None:
    runs = []
    for night in nights:
        shift = night * DAY
        for service in city.feed.services(day + dt.timedelta(days=night)):
            for route, trip, calls, window, rough in city.feed.runs.get(service, []):
                final = city.feed.last_of_day.get((service, route, calls[0][0]), 0) - safety
                runs.append((shift, route, trip, calls, window, rough, final))
    goals = set(city.stops_at.get(goal, []))
    ready: dict[str, tuple[int, list]] = {stop: (start, []) for stop in city.stops_at.get(origin, [])}
    for stop in list(ready):  # the first ride may leave from a stop you can walk to
        for other, seconds in city.walks[stop].items():
            if city.place_of[other] != origin and start + seconds < ready.get(other, (10**9,))[0]:
                ready[other] = (start + seconds, [walk_leg(stop, other, start, seconds)])
    reached = {s: v for s, v in ready.items() if s in goals}
    best = min(reached.values(), key=lambda v: v[0])[1] if reached else None
    best_time = best[-1]["arrive"] if best else 10**9
    seen: dict[str, int] = {}
    for _ in range(MAX_RIDES):
        arrived: dict[str, tuple[int, list]] = {}
        for shift, route, trip, calls, window, rough, final in runs:
            aboard = None  # (when this vehicle left its first stop, legs so far, where and when boarded)
            for stop, arrive, leave, up, off in calls:
                if aboard and off:
                    at = aboard[0] + arrive
                    if at < min(arrived.get(stop, (10**9,))[0], seen.get(stop, 10**9), best_time + 1):
                        arrived[stop] = (at, aboard[1] + [{
                            "kind": "ride", "route": route, "trip": trip, "from": aboard[2], "to": stop,
                            "leave": aboard[3], "arrive": at, "every": window[2] if window else 0, "about": rough,
                            "end": calls[-1][0]}])
                if up and stop in ready:
                    now, legs = ready[stop]
                    if window:
                        # No exact times are published, so count on the longest wait: one full gap.
                        begin, end = window[0] + leave + shift, min(window[1], final) + leave + shift
                        board = max(now, begin) + window[2]
                        if board <= end and (aboard is None or board - leave < aboard[0]):
                            aboard = (board - leave, legs, stop, max(now, begin))
                    elif aboard is None and now <= leave + shift - (safety if rough else 0):
                        aboard = (shift, legs, stop, leave + shift)
        ready = {}
        for stop, (at, legs) in arrived.items():
            seen[stop] = at
            if stop in goals and at < best_time:
                best, best_time = legs, at
            for other, seconds in city.walks[stop].items():
                if at + seconds < ready.get(other, (10**9,))[0]:
                    ready[other] = (at + seconds, legs + ([walk_leg(stop, other, at, seconds)] if other != stop else []))
                    if other in goals and city.place_of[other] != city.place_of[stop] and at + seconds < best_time:
                        best, best_time = ready[other][1], at + seconds
        if not ready:
            break
    return best


def walk_leg(a: str, b: str, at: int, seconds: int) -> dict:
    return {"kind": "walk", "from": a, "to": b, "leave": at, "arrive": at + seconds, "seconds": seconds}


def last_trip(city: City, origin: str, goal: str, day: dt.date) -> tuple[int, list[dict]] | None:
    """The latest start on this service day that still gets there, and its trip. If you can make it
    when you leave at nine, you can also make it when you leave earlier, so halving the gap finds it."""
    if not find_trip(city, origin, goal, day, 0, (0,)):
        return None
    low, high = 0, 2 * DAY
    while high - low > 1:
        middle = (low + high) // 2
        if find_trip(city, origin, goal, day, middle, (0,)):
            low = middle
        else:
            high = middle
    return low, find_trip(city, origin, goal, day, low, (0,))

# ---------------------------------------------------------------------------
# Stop names: every spelling, with the endings Kannada and Tamil join to a name
# ---------------------------------------------------------------------------
# Words that only say "a stop". After a stop's name they add nothing: "Lake View metro station".
STOP_WORDS = [plain(w) for w in (
    "metro|station|stop|bus|stand|मेट्रो|स्टेशन|स्टॉप|बस|स्टैंड|ಮೆಟ್ರೋ|ಮೆಟ್ರೊ|ಸ್ಟೇಷನ್|ನಿಲ್ದಾಣ|ಸ್ಟಾಪ್|ಬಸ್|ಸ್ಟ್ಯಾಂಡ್|"
    "மெட்ரோ|ஸ்டேஷன்|நிலையம்|நிறுத்தம்|ஸ்டாப்|பஸ்|ஸ்டாண்ட்").split("|")]


def endings(word: str) -> dict[str, str]:
    """A name's last word with the endings for from, to and at. Wrong joins do no harm: nobody says them."""
    forms = {word: ""}
    last, cut = word[-1], word[:-1]
    if "\u0c80" <= last <= "\u0cff":  # Kannada
        for end in ("ನಿಂದ", "ದಿಂದ", "ಯಿಂದ", "ವಿನಿಂದ", "ಇಂದ"):
            forms[word + end] = "from"
        for end in ("ಗೆ", "ಕ್ಕೆ", "ನಿಗೆ", "ವಿಗೆ"):
            forms[word + end] = "to"
        for end in ("ನಲ್ಲಿ", "ದಲ್ಲಿ", "ಯಲ್ಲಿ", "ವಿನಲ್ಲಿ"):
            forms[word + end] = "from"  # "I am at Lake View" is where the rider starts
        if last == "\u0ccd":
            forms |= {cut + "ಿನಿಂದ": "from", cut + "ಿಂದ": "from", cut + "ಿಗೆ": "to", cut + "ಿನಲ್ಲಿ": "from",
                      cut + "ದಿಂದ": "from", cut + "ಕ್ಕೆ": "to", cut + "ದಲ್ಲಿ": "from"}
        forms |= {word + end: "" for end in ("ದ", "ನ", "ಯ")}  # "near the Clock Tower"
    if "\u0b80" <= last <= "\u0bff":  # Tamil
        stems = [cut] if last in "\u0bcd\u0bc1" else [word + "ய", word + "வ"]
        if last == "\u0bcd":
            stems.append(word + word[-2])  # a doubled last letter: கேட் becomes கேட்டிலிருந்து
        if word.endswith("ம்"):
            stems.append(word[:-2] + "த்த")
        for stem in stems:
            for end in ("ிலிருந்து", "ிலேருந்து", "ிலேர்ந்து", "ில்", "ுல", "ுலிருந்து", "ுலேருந்து"):
                forms[stem + end] = "from"
            for end in ("ுக்கு", "ிற்கு", "ுக்கான"):
                forms[stem + end] = "to"
        forms |= {word + "க்கு": "to", word + "ல": "from", word + "லிருந்து": "from", word + "லேருந்து": "from"}
    return {plain(k): v for k, v in forms.items()}


STOP_WORD_FORMS = {form: role for word in STOP_WORDS for form, role in endings(word).items()}


SHORT = str.maketrans("ीूईऊೀೂಈಊೇೋಏಓீூஈஊேோஏஓ", "िुइउಿುಇಉೆೊಎಒிுஇஉெொஎஒ")


def name_key(tokens) -> tuple:
    """Long and short vowels are the same in a stop's name: யூனிவர்சிட்டி is யுனிவர்சிட்டி."""
    return tuple(token.translate(SHORT) for token in tokens)


def place_names(places: dict) -> dict[tuple, dict]:
    """Every way to say a stop -> {place: said in full?} and the role its ending gives. A part of a name counts
    too, but then the rider is always asked which stop they mean."""
    names: dict[tuple, dict] = {}

    def add(words: list[str], pid: str, full: bool) -> None:
        for last, role in endings(words[-1]).items():
            entry = names.setdefault(name_key((*words[:-1], last)), {"places": {}, "role": role})
            entry["places"][pid] = entry["places"].get(pid, False) or full

    for pid, place in places.items():
        for name in [*place["say"].values(), *place.get("also", [])]:
            words = plain(name).split()
            add(words, pid, True)
            add(["".join(words)], pid, True)  # Prisma can write Hill Gate as Hillgate
            for start in range(len(words)):  # "Badli" is in Samaypur Badli and in Haiderpur Badli Mor
                for end in range(start + 1, len(words) + 1):
                    if end - start < len(words) and len("".join(words[start:end])) > 2 \
                            and not all((w,) in NUMBER_OF for w in words[start:end]):  # not the I in "I N A", not the "one" in "twenty one"
                        add(words[start:end], pid, False)
    return names


class Said:
    """A stop the rider named: the places it could be, whether the name was said in full, and its role."""

    def __init__(self, places: dict, role: str, start: int, end: int):
        self.places, self.role, self.start, self.end = places, role, start, end
        self.refused = False  # "not from Hill Gate"
        self.odd = False  # a word the program doesn't know stands right before a one-word name: "Nehru Stadium"

    @property
    def sure(self) -> str:
        """The one place it must be, or ''. 'University' is not sure when there is also a University Gate."""
        return next(iter(self.places)) if len(self.places) == 1 and all(self.places.values()) else ""


def words(text: str) -> set[str]:
    return {plain(w) for w in text.split("|")}


FROM_AFTER = words("से|se|ಇಂದ|ಇಂದಾ|ನಿಂದ|ದಿಂದ|ಯಿಂದ|இருந்து|லிருந்து|இருந்தா")
AT_AFTER = words("पर|में|पे|par|pe|mein|me|ನಲ್ಲಿ|ದಲ್ಲಿ|ಹತ್ರ|ಹತ್ತಿರ|கிட்ட|பக்கத்துல|பக்கத்தில்|அருகில்|के पास|ke paas")
TO_AFTER = words("को|तक|के|जाना|जाने|पहुँचना|पहुँचने|जाऊँ|ko|tak|ke|jana|jaana|jane|pahunchna|ಕಡೆಗೆ|ಗೆ|ಕ್ಕೆ|க்கு")
FROM_BEFORE = words("from|at|leaving")
TO_BEFORE = words("to|reach|for|towards|reaching")


# Words that often stand before a stop. Any other word there may be part of a longer name, so the rider is asked.
MAY_STAND_BEFORE = FROM_BEFORE | TO_BEFORE | set(STOP_WORDS) | words(
    "the|and|go|goes|going|i|how|next|please|me|get|which|मुझे|मुझको|मैं|हम|हमें|अभी|कि|और|यहाँ|भैया|भाई|जी|प्लीज़|अगली|लिए|mujhe|main|hum|abhi|bhaiya|bhai|liye|"
    "ना|na|तक|tak|पर|हूँ|है|hoon|hun|hai|कब|kab|से|को|के|का|की|ka|ki|ke|on|am|now|is|"
    "ನಾನು|ನನಗೆ|ನಂಗೆ|ಇದ್ದೀನಿ|ಇದೀನಿ|ಇದ್ದೇನೆ|ನಾವು|ಈಗ|ಮತ್ತು|ಸರ್|நான்|எனக்கு|இருக்கேன்|இருக்கிறேன்|நாங்க|நாங்கள்|இப்போ|இப்போது|அடுத்த|சார்|அண்ணா")


def known_time_word(token: str) -> bool:
    return token in PERIOD_OF or token in DAY_OF or token in WEEKDAY_OF or token in FIRST | LAST | AFTER | O_CLOCK | MINUTES | HOURS \
        or (token,) in NUMBER_OF or token.startswith(("மணி", "நிமி", "ಗಂಟೆ", "ನಿಮಿಷ")) or token[0].isdigit()


def find_places(text: str, names: dict[tuple, dict]) -> tuple[list[Said], list[str]]:
    """Stops named in a sentence, longest name first, and the words that are left."""
    tokens, found, rest, i = plain(text).split(), [], [], 0
    longest = max(map(len, names))
    while i < len(tokens):
        size = next((n for n in range(min(longest, len(tokens) - i), 0, -1) if name_key(tokens[i:i + n]) in names), 0)
        if not size:
            rest.append(tokens[i])
            i += 1
            continue
        entry = names[name_key(tokens[i:i + size])]
        said = Said(dict(entry["places"]), entry["role"], i, i + size)
        lead = tokens[i - 1] if i and rest[-1:] != ["|"] else ""
        said.odd = size == 1 and bool(lead) and lead not in MAY_STAND_BEFORE and not known_time_word(lead)
        said.refused = lead == "not" or (lead in FROM_BEFORE | TO_BEFORE and i > 1 and tokens[i - 2] in NOT_WORDS - {"no"})  # "no, to AIIMS" is a change
        i += size
        while i < len(tokens) and tokens[i] in STOP_WORD_FORMS and not said.role:
            said.role = STOP_WORD_FORMS[tokens[i]]
            i += 1
        after = tokens[i] if i < len(tokens) else ""
        if after in FROM_AFTER or after in ("ல", "லயிருந்து"):
            said.role = "from"
            i += 1
            if after == "ல" and i < len(tokens) and tokens[i] in FROM_AFTER:
                i += 1
        elif not said.role and (after in AT_AFTER or " ".join(tokens[i:i + 2]) in AT_AFTER):
            said.role, i = "from", i + 1
        elif not said.role and after in TO_AFTER:
            said.role = "to"
            i += after in ("तक", "tak")  # "Saket tak" is a place. After a time, "tak" means "by nine"
        elif not said.role and rest:
            before = rest[-2] if rest[-1] == "the" and len(rest) > 1 else rest[-1]
            said.role = "from" if before in FROM_BEFORE else "to" if before in TO_BEFORE else ""
        if not said.role and after == "to":
            said.role = "from"  # "Clock Tower to Airport"
        said.refused |= bool(said.role) and i < len(tokens) and tokens[i] in NOT_WORDS
        rest.append("|")  # a wall, so words on two sides of a stop are never read as one time
        found.append(said)
    return found, rest


# Letters that sound close, in Hindi script. Kannada and Tamil letters are moved to the same places first.
SOUNDS = {ord(letter): sound for letters, sound in (
    ("कखगघ", "k"), ("चछजझसशष", "s"), ("टठडढतथदध", "t"), ("पफबभव", "p"), ("नमणङञंः", "n"), ("रऱ", "l"), ("लळऴ", "l"), ("य", "y"),
    ("ह", "h"), ("इईिी", "i"), ("उऊुू", "u"), ("एऐऍऎेैॅॆ", "e"), ("ओऔऑऒोौॉॊ", "o"), ("अआा", "a"), ("ऋृ", "li"), ("्", ""))
    for letter in letters}


def sound_key(text: str) -> str:
    """A rough sound of a name in any of the four scripts, only used to suggest a stop and ask about it."""
    out = []
    for c in plain(text):
        code = ord(c)
        if 0x0B80 <= code <= 0x0BFF or 0x0C80 <= code <= 0x0CFF:  # Tamil and Kannada letters sit in the same order as Hindi
            c = chr(0x0900 + (code & 0x7F))
        out.append(c)
    text = "".join(out).translate(SOUNDS)
    for a, b in (("sh", "s"), ("ch", "s"), ("ph", "p"), ("th", "t"), ("ee", "i"), ("oo", "u")):
        text = text.replace(a, b)
    text = text.translate(str.maketrans("gqcxjzdbfvwmr", "kkkssst" + "pppp" + "nl"))
    return re.sub(r"(.)\1+", r"\1", re.sub(r"[\sa]", "", text))


def sounds_like(text: str, names: dict[tuple, dict]) -> list[str]:
    """Up to three places whose full name sounds close to these words. The rider is always asked."""
    key, scores = sound_key(text), {}
    if len(key) < 3:
        return []
    for name, entry in names.items():
        other = sound_key(" ".join(name))
        if abs(len(other) - len(key)) > 3:
            continue
        score = difflib.SequenceMatcher(None, key, other).ratio()
        for pid, full in entry["places"].items():
            if full and score >= 0.75:
                scores[pid] = max(scores.get(pid, 0), score)
    top = max(scores.values(), default=0)
    return [pid for pid, score in sorted(scores.items(), key=lambda s: -s[1]) if score >= top - 0.1][:3]


# ---------------------------------------------------------------------------
# When: the time a rider said, read by fixed rules. Anything unclear becomes a question.
# ---------------------------------------------------------------------------
NUMBER_OF = {tuple(plain(w).split()): n for table in NUMBERS.values() for n, w in enumerate(table)}
NUMBER_OF |= {(plain(w),): n for w, n in {
    "छः": 6, "छे": 6, "छै": 6, "पांच": 5, "पन्द्रह": 15, "नो": 9, "ಒಂಭತ್ತು": 9, "ಒಂದ್": 1, "ಎರಡ್": 2, "ಐದ್": 5, "ಹತ್": 10, "ஒரு": 1, "ஒண்ணு": 1,
    "ரெண்டு": 2, "மூணு": 3, "நாலு": 4, "அஞ்சு": 5, "ஒம்பது": 9, "பதினொரு": 11, "பதினொண்ணு": 11, "பன்னெண்டு": 12,
    "ek": 1, "do": 2, "teen": 3, "char": 4, "chaar": 4, "paanch": 5, "panch": 5, "dus": 10, "chhah": 6, "chhe": 6, "che": 6, "saat": 7,
    "aath": 8, "nau": 9, "das": 10, "gyarah": 11, "barah": 12, "bees": 20, "tees": 30}.items()}
for ten, stem in ((20, "இருபத்"), (30, "முப்பத்"), (40, "நாற்பத்"), (50, "ஐம்பத்")):  # Tamil joins tens and units in several ways
    NUMBER_OF[plain(stem + "தி"), "ஒரு"] = ten + 1
    for unit, end in enumerate("ொன்று ிரண்டு ிமூன்று ிநான்கு ைந்து ாறு ேழு ெட்டு ொன்பது".split(), start=1):
        NUMBER_OF[(plain(stem + "த" + end),)] = ten + unit
        NUMBER_OF[(plain(f"{stem}தி{TAMIL[unit]}"),)] = ten + unit
    NUMBER_OF[(plain(stem + "தொரு"),)] = ten + 1
CASE_END = re.compile("(ಗೆ|ಕ್ಕೆ|க்கு|ுக்கு)$")  # "at" joined to a time: ಎಂಟೂವರೆಗೆ, எட்டரைக்கு
HALVES: dict[str, tuple[int, int]] = {}  # one word that is an hour and a part of it: ಎಂಟೂವರೆ, எட்டரை
for h in range(1, 13):
    for extra, end in ((15, "ೂಕಾಲು"), (15, "ೂ ಕಾಲು"), (15, "ೂಕಾಲಿ"), (15, "ೂ ಕಾಲಿ"), (30, "ೂವರೆ"), (30, "ೂ ವರೆ"), (45, "ೂಮುಕ್ಕಾಲು"),
                       (45, "ೂ ಮುಕ್ಕಾಲು"), (45, "ೂಮುಕ್ಕಾಲಿ"), (45, "ೂ ಮುಕ್ಕಾಲಿ")):
        HALVES[plain(KANNADA[h][:-1] + end)] = (h, extra)
    for extra, end in ((15, "ேகால்"), (15, "ே கால்"), (30, "ரை"), (45, "ேமுக்கால்"), (45, "ே முக்கால்"),
                       (15, "ேகால"), (15, "ே கால"), (45, "ேமுக்கால"), (45, "ே முக்கால")):
        for name in {TAMIL[h], {3: "மூணு", 4: "நாலு", 5: "அஞ்சு", 2: "ரெண்டு", 9: "ஒம்பது"}.get(h, TAMIL[h])}:
            HALVES[plain(name[:-1] + end)] = (h, extra)
HALVES |= {plain("डेढ़"): (1, 30), plain("ढाई"): (2, 30), "dedh": (1, 30), "dhai": (2, 30)}
PART_BEFORE = {plain("साढ़े"): 30, plain("सवा"): 15, plain("पौने"): -15, "saadhe": 30, "sadhe": 30, "sawa": 15, "paune": -15,
               "saade": 30, "sade": 30, "sarhe": 30, "saarhe": 30, "sava": 15, "savaa": 15, "pone": -15, "pauna": -15, "paune": -15,
               plain("साढे"): 30, plain("पोने"): -15, plain("सव्वा"): 15}
PERIOD_OF = {w: p for p, group in {
    "morning": "morning|am|सुबह|सवेरे|subah|savere|ಬೆಳಿಗ್ಗೆ|ಬೆಳಗ್ಗೆ|ಬೆಳಿಗ್ಗೆಯ|ಮುಂಜಾನೆ|காலை|காலையில்|காலைல|அதிகாலை",
    "noon": "afternoon|दोपहर|dopahar|dopeher|ಮಧ್ಯಾಹ್ನ|மதியம்|மத்தியானம்|பிற்பகல்",
    "evening": "evening|शाम|shaam|sham|ಸಂಜೆ|ಸಾಯಂಕಾಲ|மாலை|மாலையில்|சாயங்காலம்|சாயந்திரம்",
    "night": "night|tonight|रात|raat|ರಾತ್ರಿ|இரவு|ராத்திரி|நைட்", "pm": "pm"}.items() for w in words(group)}
DAY_OF = {w: d for d, group in {
    0: "today|tonight|आज|aaj|ಇವತ್ತು|ಇಂದು|இன்று|இன்னைக்கு|இன்னிக்கு", 1: "tomorrow|कल|kal|ನಾಳೆ|நாளை|நாளைக்கு", 2: "परसों|parson|ನಾಡಿದ್ದು",
    }.items() for w in words(group)}
WEEKDAY_OF = {plain(w): n for table in WEEKDAYS.values() for n, w in enumerate(table)} | {plain(w): n for w, n in {
    "raviwar": 6, "somwar": 0, "mangalwar": 1, "budhwar": 2, "guruwar": 3, "shukrawar": 4, "shaniwar": 5, "itwar": 6, "रवीवार": 6,
    "सैटरडे": 5, "फ्राइडे": 4, "थर्सडे": 3, "वेडनेसडे": 2, "ट्यूज़डे": 1, "மண்டே": 0, "ಮಂಡೇ": 0, "ಆದಿತ್ಯವಾರ": 6,
    "ஞாயிறன்று": 6, "திங்களன்று": 0, "செவ்வாயன்று": 1, "புதனன்று": 2, "வியாழனன்று": 3, "வெள்ளியன்று": 4, "சனியன்று": 5,
    "ஞாயித்துக்கிழமை": 6, "செவ்வாய்": 1, "புதன்": 2, "வியாழன்": 3, "வெள்ளி": 4,
    "सोम": 0, "मंगल": 1, "बुध": 2, "गुरु": 3, "शुक्र": 4, "शनि": 5, "रवि": 6, "बृहस्पति": 3, "मंडे": 0, "ट्यूजडे": 1, "थर्सडे": 3, "फ्राइडे": 4,
    "som": 0, "mangal": 1, "budh": 2, "guru": 3, "shukra": 4, "shukr": 4, "shani": 5, "ravi": 6,
    "ಸೋಮ": 0, "ಮಂಗಳ": 1, "ಬುಧ": 2, "ಗುರು": 3, "ಶುಕ್ರ": 4, "ಶನಿ": 5, "ರವಿವಾರ": 6, "ಫ್ರೈಡೇ": 4, "ಸ್ಯಾಟರ್ಡೇ": 5, "ಸಂಡೆ": 6, "ಮಂಡೆ": 0,
    "ஃப்ரைடே": 4, "சாட்டர்டே": 5, "somvar": 0, "mangalvar": 1, "budhvar": 2, "guruvar": 3, "shukravar": 4, "shanivar": 5, "ravivar": 6, "itvar": 6, "sunday": 6, "मंडे": 0,
    "संडे": 6, "इतवार": 6, "बृहस्पतिवार": 3, "ಸಂಡೇ": 6, "ಶನಿವಾರ": 5, "ಆದಿತ್ಯವಾರ": 6, "சண்டே": 6, "ஞாயிறு": 6, "திங்கள்": 0, "சனி": 5}.items()}
OTHER_DAY = words("yesterday|ನಿನ್ನೆ|நேற்று|date|तारीख|तारीख़|tareekh|ತಾರೀಖು|தேதி|week|हफ़्ते|ವಾರ|வாரம்|holiday|"
                  + "|".join(m for table in MONTHS.values() for m in table if plain(m) not in ("may", "मई", "மே"))) | {plain("மறுநாள்")}
FIRST = words("first|पहली|पहला|pehli|pahli|ಮೊದಲ|ಮೊದಲನೇ|ಮೊದಲನೆಯ|முதல்")
LAST = words("last|final|आखरी|आख़री|लास्ट वाली|आखिरी|आख़िरी|अंतिम|लास्ट|aakhri|akhri|aakhiri|ಕೊನೆಯ|ಕೊನೇ|ಕೊನೆ|ಲಾಸ್ಟ್|கடைசி|லாஸ்ட்")
AFTER = words("बाद|baad|ನಂತರ|ಬಿಟ್ಟು|ಆದಮೇಲೆ|ಆದ್ಮೇಲೆ|கழித்து|கழிச்சு|பிறகு|later")
AFTER_BEFORE = words("in|after")
STILL = words("இன்னும்|ಇನ್ನು|ಇನ್ನೂ")  # "in another twenty minutes"
ARRIVE_WORDS = words("by|before|तक|पहले|tak|pehle|ಒಳಗೆ|ಮೊದಲು|முன்|முன்னாடி|முன்பு")
HALF = words("half|आधे|आधा|aadhe|aadha|ಅರ್ಧ|அரை")
O_CLOCK = words("बजे|बजकर|बजके|बज|baje|bajkar|bajke|o'clock|oclock|clock")
HOURS = words("hour|hours|घंटे|घंटा|घंटों|ghante|ghanta")
MINUTES = words("minute|minutes|mins|min|मिनट|minat")
NOT_WORDS = words("not|no|don't|dont|नहीं|नही|मत|nahi|nahin|mat|ಅಲ್ಲ|ಬೇಡ|ಇಲ್ಲ|இல்லை|இல்ல|வேண்டாம்")


def time_marks(tokens: list[str]) -> list:
    """Words to marks: 8, ('clock', 8, 30), 'OCLOCK', 'MIN', 'HOUR', 'NEED' and so on. Other words become None."""
    marks, i = [], 0
    while i < len(tokens):
        w = tokens[i]
        size = next((n for n in (2, 1) if tuple(tokens[i:i + n]) in NUMBER_OF), 0)
        clock = re.fullmatch(r"(\d\d?):(\d\d)", w)
        if clock:
            marks.append(("clock", int(clock[1]), int(clock[2])))
        elif two := HALVES.get(CASE_END.sub("", " ".join(tokens[i:i + 2]))):  # ಆರೂ ಕಾಲಿಗೆ, அஞ்சே கால்
            marks.append(("half", *two))
            i += 1
        elif w.isdigit():
            marks.append(int(w))
        elif w == "do" and not (tokens[i + 1:i + 2] and tokens[i + 1] in O_CLOCK | HOURS | MINUTES or i and tokens[i - 1] in PART_BEFORE):
            marks.append(w)  # "how do I get there", not the Hindi "do" (two)
        elif size:
            marks.append(NUMBER_OF[tuple(tokens[i:i + size])])
            i += size - 1
        elif half := HALVES.get(CASE_END.sub("", w)):
            marks.append(("half", *half))
        elif w in PART_BEFORE:
            marks.append(("part", PART_BEFORE[w]))
        elif w.startswith(plain("மணிக்குள்")) or re.match(plain("ಗಂಟೆ") + plain("(ಯೊಳಗೆ|ಯ ಒಳಗೆ|ಒಳಗೆ)"), w):
            marks += ["OCLOCK", "BY"]
        elif w.startswith("மணி"):
            if tokens[i + 1:i + 2] and tokens[i + 1].startswith(("நேர",)):
                marks.append("HOUR")
                i += 1
            else:
                marks.append("OCLOCK")
        elif w.startswith("ಗಂಟೆ"):  # one Kannada word for "hour" and "o'clock"; the word after it tells
            following = tokens[i + 1] if i + 1 < len(tokens) else ""
            marks.append("HOUR" if following in AFTER else "OCLOCK")
        elif w in O_CLOCK:
            marks.append("OCLOCK")
        elif w in HOURS:
            marks.append("HOUR")
        elif w in MINUTES or w.startswith(("ನಿಮಿಷ", "நிமிட", "நிமிஷ")):
            marks.append("MIN")
        elif w in HALF:
            marks.append("HALF")
        elif w == "oh" and marks and type(marks[-1]) is int:
            pass  # "eight oh five"
        elif w in ("quarter", "past"):
            marks.append(w.upper())
        else:
            marks.append(w)
        i += 1
    return marks


def read_time(tokens: list[str]) -> tuple[str, int, int] | None:
    """('clock', 8, 30), ('after', 0, 20), ('by', 9, 0), ('unclear', 0, 0), or None when no time was said."""
    tokens = ["बाद" if n and t in ("में", "मे", "mein", "me") and (tokens[n - 1] in HOURS | MINUTES) else t for n, t in enumerate(tokens)]
    marks = time_marks([t for n, t in enumerate(tokens) if not (t in ("के", "ke") and tokens[n + 1:n + 2] in (["बाद"], ["baad"]))])
    found, used, i = [], set(), 0
    number = lambda k: k < len(marks) and type(marks[k]) is int  # noqa: E731

    def period_at(k: int) -> bool:  # "pm", "in the evening", "at night"
        near = marks[k:k + 3]
        return any(mark in PERIOD_OF and all(m in ("in", "at", "the") for m in near[:n]) for n, mark in enumerate(near))

    def take(kind: str, h: int, m: int, start: int, end: int) -> None:
        nonlocal i
        found.append((kind, h, m))
        used.update(range(start, end))
        i = end

    while i < len(marks):
        x = marks[i]
        nxt = marks[i + 1] if i + 1 < len(marks) else None
        before = marks[i - 1] if i else None
        if x == "HALF" and nxt == "PAST" and number(i + 2):
            take("clock", marks[i + 2], 30, i, i + 3)
        elif x == "HALF":  # half an hour later
            j = i + 1 + (nxt in ("an", "a"))
            ok = j < len(marks) and marks[j] in ("HOUR", "OCLOCK") and (
                before in AFTER_BEFORE or (j + 1 < len(marks) and marks[j + 1] in AFTER))
            take("after" if ok else "unclear", 0, 30, i, min(j + 1, len(marks)))
        elif x == "QUARTER" and nxt in ("PAST", "to") and number(i + 2):
            take("clock", *part_hour(marks[i + 2], 15 if nxt == "PAST" else -15), i, i + 3)
        elif type(x) is int and nxt == "PAST" and number(i + 2):
            take("clock", marks[i + 2], x, i, i + 3)
        elif type(x) is int and nxt == "MIN" and (before in AFTER_BEFORE or before in STILL or (i + 2 < len(marks) and marks[i + 2] in AFTER)):
            take("after", 0, x, i, i + 2)
        elif x == "an" and nxt == "HOUR" and marks[i + 2:i + 3] != ["and"]:
            take("after" if before in AFTER_BEFORE or marks[i + 2:i + 3] == ["later"] else "unclear", 1, 0, i, i + 2)
        elif type(x) is int and nxt == "HOUR":
            ok = before in AFTER_BEFORE or (i + 2 < len(marks) and marks[i + 2] in AFTER)
            take("after" if ok else "unclear", x, 0, i, i + 2)
        elif isinstance(x, tuple) and x[0] == "part":
            if number(i + 1):
                take("clock", *part_hour(marks[i + 1], x[1]), i, i + 2)
            else:
                take("unclear", 0, 0, i, i + 1)
        elif isinstance(x, tuple) and nxt == "HOUR":  # "डेढ़ घंटे बाद"
            ok = i + 2 < len(marks) and marks[i + 2] in AFTER
            take("after" if ok else "unclear", x[1], x[2], i, i + 2)
        elif isinstance(x, tuple):
            take("clock", x[1], x[2], i, i + 1)
        elif type(x) is int and nxt == "OCLOCK" and isinstance(before, str) and not may_precede_time(before):
            take("unclear", 0, 0, i, i + 2)  # "saadhay saat baje": an unknown word may change the time, so ask
        elif type(x) is int and nxt == "OCLOCK":
            if number(i + 2) and (i + 3 < len(marks) and marks[i + 3] == "MIN" or tokens_have_bajkar(tokens)):
                take("clock", x, marks[i + 2], i, i + 3 + (i + 3 < len(marks) and marks[i + 3] == "MIN"))
            else:
                take("clock", x, 0, i, i + 2)
        elif type(x) is int and (before in ("at", "by", "before") or before in PERIOD_OF or period_at(i + 1 + number(i + 1))):
            two = number(i + 1)
            take("clock", x, marks[i + 1] if two else 0, i, i + 1 + two)
        else:
            i += 1
    # A by-word right after or before the time means an arrival time.
    if "BY" in marks or any(k not in used and mark in ARRIVE_WORDS and (k - 1 in used or k + 1 in used
                            or (k - 2 in used and marks[k - 1] == "OCLOCK")) for k, mark in enumerate(marks)):
        return "by", 0, 0
    left = [k for k, mark in enumerate(marks) if k not in used and (mark in ("MIN", "HOUR") or type(mark) is int)]
    if len(found) > 1 or (left and (found or any(marks[k] in ("MIN", "HOUR") for k in left))):
        return "unclear", 0, 0
    if not found:
        return None  # "what time" has a clock word and no number
    kind, h, m = found[0]
    if kind == "clock" and not (0 <= h <= 24 and 0 <= m < 60):
        return "unclear", 0, 0
    return found[0]


def may_precede_time(word: str) -> bool:
    return word == "|" or word in YES or word in PERIOD_OF or word in DAY_OF or word in WEEKDAY_OF or word in MAY_STAND_BEFORE | FIRST | LAST | ARRIVE_WORDS \
        or word in words("को|के|ko|ke|at|by|around|about|करीब|लगभग|ठीक|theek|kareeb|से|se|है|hai|ट्रेन|train|ಸರಿಯಾಗಿ|ಸುಮಾರು|சரியா|சுமார்")


def part_hour(hour: int, minutes: int) -> tuple[int, int]:
    """A quarter to one is 12:45, not 0:45."""
    return divmod((hour * 60 + minutes - 60) % 720 + 60, 60) if hour <= 12 else divmod(hour * 60 + minutes, 60)


def tokens_have_bajkar(tokens: list[str]) -> bool:
    return any(t in words("बजकर|बजके|bajkar|bajke") for t in tokens)


JOINED = [(plain(a), plain(b)) for a, b in (
    ("day after tomorrow", "parson"), ("next day", "date"), ("नेक्स्ट डे", "date"), ("अगले दिन", "date"), ("अगला दिन", "date"), ("agle din", "date"), ("ಮರುದಿನ", "date"), ("நாளை மறுநாள்", "parson"), ("நாளைக்கு மறுநாள்", "parson"),
    ("ನಾಳೆ ಬಿಟ್ಟು ನಾಡಿದ್ದು", "parson"), ("12 noon", "noon"), ("twelve noon", "noon"), ("next one", ""), ("which one", ""))]
NOON = words("noon|midday")
MIDNIGHT = words("midnight|ಮಧ್ಯರಾತ್ರಿ|நள்ளிரவு")
# Beginnings of words about time. If such a word isn't understood, the voice asks instead of answering for "now".
TIME_STEMS = tuple(plain(w) for w in (
    "midnight|noon|evening|morning|tomor|weekend|week|month|holiday|number|आधी|रात|सुब|शाम|दोप|बजे|घंट|मिनट|मिनिट|कल|परस|सप्ताह|हफ्त|महीन|छुट्टी|"
    "ಮಧ್ಯರಾತ್ರಿ|ರಾತ್ರಿ|ಬೆಳ|ಸಂಜೆ|ಮಧ್ಯಾಹ್ನ|ಗಂಟೆ|ನಿಮಿಷ|ನಾಳೆ|ನಾಡಿದ್ದು|ವಾರ|ರಜೆ|நள்ளிரவு|இரவு|ராத்திரி|காலை|மாலை|மதிய|சாயங்|மணி|நிமி|நாளை|நாளன்|வாரம்|விடுமுறை").split("|"))
TIME_VOCABULARY = [w for w in {*PERIOD_OF, *DAY_OF, *WEEKDAY_OF, *FIRST, *LAST} if len(w) > 3]


@functools.lru_cache(maxsize=None)
def maybe_time(token: str) -> bool:
    """A word that looks like a time word but isn't one the program knows: "midnight", "sundey", "[number]"."""
    if known_time_word(token) or token in NOON | MIDNIGHT | ARRIVE_WORDS | HALF | AFTER_BEFORE | STILL or len(token) < 3 \
            or token in MAY_STAND_BEFORE | FROM_AFTER | TO_AFTER | AT_AFTER or HALVES.get(CASE_END.sub("", token)):
        return False
    return token.startswith(TIME_STEMS) or len(token) > 4 and bool(difflib.get_close_matches(token, TIME_VOCABULARY, 1, 0.8))


def is_day(token: str) -> bool:
    return token in DAY_OF or token in WEEKDAY_OF


def corrected(tokens: list[str]) -> list[str]:
    """"At eight, no no, half past eight" is half past eight. "Not tomorrow, Thursday" is Thursday."""
    cut = max((n for n, t in enumerate(tokens) if t in NOT_WORDS), default=-1)
    if cut < 0:
        return tokens
    before, after = tokens[:cut], tokens[cut + 1:]
    if after and is_day(after[0]) and any(map(is_day, after[1:])):
        after = after[1:]
    if any(map(is_day, after)):
        before = [t for t in before if not is_day(t)]
    if read_time(after) and read_time(before):
        before = [t for t in before if is_day(t) or t in PERIOD_OF and not any(a in PERIOD_OF for a in after)]
    return [*before, "|", *after]


def read_when(tokens: list[str], now: dt.datetime, meant: dt.date | None = None) -> dict:
    """What the rider said about time: {'kind': now | at | first | last} with a day and seconds,
    or {'ask': ask_period | passed | arrive_by | ask_time | ask_day}. meant: the day from an earlier turn."""
    today = now.date()
    text = f" {' '.join(tokens)} "
    for said, meaning in JOINED:  # "day after tomorrow" is one word in Hindi
        text = text.replace(f" {said} ", f" {meaning} ")
    tokens = corrected(text.split())
    tokens = [t for n, t in enumerate(tokens) if t != "am" or n and (tokens[n - 1][0].isdigit() or tokens[n - 1] in O_CLOCK
              or (tokens[n - 1],) in NUMBER_OF)]  # "8 am", not "I am"
    late = now.hour < 4  # at 1 a.m. people still call it "tonight"
    days = {today + dt.timedelta(days=DAY_OF[t]) for t in tokens if t in DAY_OF}
    days |= {today + dt.timedelta(days=(WEEKDAY_OF[t] - today.weekday()) % 7) for t in tokens if t in WEEKDAY_OF}
    if meant and not days:
        days = {meant}
    if len(days) > 1 or any(t in OTHER_DAY for t in tokens):
        near = {n + step for n, t in enumerate(tokens) if t in OTHER_DAY for step in (-1, 0, 1)}  # "31 तारीख", "31 December"
        return {"ask": "ask_day", "rest": [t for n, t in enumerate(tokens) if not is_day(t) and t not in OTHER_DAY
                                           and not (n in near and (t.isdigit() or (t,) in NUMBER_OF))]}
    day = next(iter(days), today)
    known = {"day": day, "named": bool(days)}  # kept when the time has to be asked for
    periods = {PERIOD_OF[t] for t in tokens if t in PERIOD_OF}
    if "pm" in periods and "morning" not in periods:
        periods = periods - {"pm"} or periods  # "5 pm in the evening" says the same thing twice
    ends = [t for t in tokens if t in FIRST | LAST]
    timed = read_time(tokens)
    if ends and not timed:
        kind = "first" if ends[0] in FIRST else "last"
        return {"kind": kind, "day": day, "named": bool(days)} if len({t in FIRST for t in ends}) == 1 else {"ask": "ask_time", **known}
    if timed is None and any(t in MIDNIGHT for t in tokens) and not days - {today}:
        timed, periods = ("clock", 12, 0), {"night"}  # tonight's midnight. "Tomorrow at midnight" can mean two nights
    if timed is None and any(t in NOON for t in tokens):
        timed, periods = ("clock", 12, 0), {"noon"}
    if timed is None:
        if not days and not periods and not any(map(maybe_time, tokens)):
            return {"kind": "now", "day": today, "seconds": seconds_of(now)}
        return {"ask": "ask_time", **known}
    kind, h, m = timed
    if kind == "by":
        return {"ask": "arrive_by", **known}
    if kind == "unclear" or ends or len(periods) > 1 or any(maybe_time(t) for t in tokens):
        return {"ask": "ask_time", **known}
    if kind == "after":
        if days - {today}:
            return {"ask": "ask_time", **known}
        return {"kind": "at", "day": today, "seconds": seconds_of(now) + h * 3600 + m * 60}
    period = next(iter(periods), "")
    if h > 12 or h == 0:
        if period == "morning" and h > 12:
            return {"ask": "ask_time", **known}
        return settle(day, (h % 24) * 3600 + m * 60, bool(days), now)
    hour = {"morning": h if 3 <= h <= 11 else None, "noon": h if h == 11 else h % 12 + 12 if h == 12 or h <= 4 else None,
            "evening": h + 12 if 3 <= h <= 9 else None, "pm": h % 12 + 12,
            "night": h + 12 if 7 <= h <= 11 else 24 + h % 12 if h == 12 or h <= 3 else None}.get(period)
    if "am" in tokens:
        hour = h % 12
    if hour is None:
        return {"ask": "ask_time", **known} if period else {"ask": "ask_period", "hour": h, "minute": m, "day": day,
                                                               "named": bool(days)}
    if hour >= 24 and late and not days:
        hour -= 24
    return settle(day, hour * 3600 + m * 60, bool(days), now)


def settle(day: dt.date, seconds: int, named: bool, now: dt.datetime) -> dict:
    """Keep the time if it is still to come. If it has passed today, ask before moving it to tomorrow."""
    if day == now.date() and seconds < seconds_of(now) - 60:
        return {"ask": "passed", "seconds": seconds, "day": day}
    return {"kind": "at", "day": day + dt.timedelta(days=seconds // DAY), "seconds": seconds % DAY, "named": named,
            "tonight": seconds >= DAY and day == now.date()}


def seconds_of(moment: dt.datetime) -> int:
    return moment.hour * 3600 + moment.minute * 60 + moment.second


# ---------------------------------------------------------------------------
# The answer: look up the trip, then fill in ready-made sentences with timetable facts
# ---------------------------------------------------------------------------
FILL_IN = {
    "which": ["options"], "did_you_mean": ["stop"], "confirm": ["from", "to", "when"], "ask_period": ["hour", "first", "second"],
    "passed": ["time"], "same": ["stop"], "expired": ["date", "operator"], "not_started": ["date", "operator"],
    "no_route": ["from", "to", "operator"], "greeting": ["covers"], "too_close": ["day", "operator"],
    "not_running": [], "no_first_time": ["operator"], "not_here": ["stop", "operator"],
    "no_more": ["on", "next_on"], "not_that_day": ["on", "next_on"], "no_more_at_all": ["on", "operator"],
    "last_intro": ["day"], "last_gone": ["day", "operator"], "first_intro": ["day"], "last": ["day"], "first": ["day"],
    "on_day": ["on"], "ride": ["from", "time", "line", "towards"], "ride_every": ["from", "line", "towards", "minutes"],
    "be_there_by": ["from", "time"], "get_off": ["stop"], "walk": ["to", "minutes"], "arrive": ["time", "to"],
    "ride_about": ["from", "time", "line", "towards"], "arrive_about": ["time", "to"],
    "source": ["date", "operator"], "source_unofficial": ["date", "operator"],
    **dict.fromkeys(("ask_from", "ask_to", "unknown_stop", "arrive_by", "ask_time", "ask_day", "not_heard", "staff", "now",
                     "or"), [])}
SAYS_AI = re.compile(r"\bAI\b|एआई|ए आई|ಎಐ|ಎ ಐ|ஏஐ|ஏ ஐ|செயற்கை நுண்ணறிவு")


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
    """The sentences, checked before anything is paid for: none missing, and no fact left out of one."""
    lines = load_json(path)
    for code in LANGUAGES:
        lang = lines["languages"].get(code)
        if not lang:
            raise ValueError(f"{path.name} has no sentences for {code}.")
        check_voice(lang["voice"], f"{path.name}, {code}")
        for name, fields in FILL_IN.items():
            text = str(lang.get(name, "")).strip()
            if not text:
                raise ValueError(f"{code} in {path.name} has no text for: {name}.")
            check_tags(text)
            try:
                found = [field for _, field, _, _ in string.Formatter().parse(text) if field is not None]
            except ValueError:
                raise ValueError(f"The {code} line '{name}' in {path.name} has a curly bracket without its pair.") from None
            for field in fields:
                if field not in found:
                    raise ValueError(f"The {code} line '{name}' in {path.name} must contain {{{field}}}.")
            for field in found:
                if field not in fields:
                    raise ValueError(f"The {code} line '{name}' in {path.name} has {{{field}}}, which the program can't fill in there.")
        if not SAYS_AI.search(lang["greeting"]):
            raise ValueError(f"The {code} greeting in {path.name} must tell the rider they are talking to an AI.")
    if lines["fallback_language"] not in LANGUAGES:
        raise ValueError(f"fallback_language in {path.name} must be one of: {', '.join(LANGUAGES)}.")
    return lines


def start_trouble(city: City, legs: list[dict], day: dt.date, start: int) -> str:
    """'' if the trip can be trusted. 'not_running': a ride only opens after the rider would be there, so the wait
    could be hours. 'first_unsure': it has just opened, and the first trains of a rough timetable are often wrong."""
    ready = start
    for leg in legs:
        if leg["kind"] == "ride" and leg["about"]:
            for night in (0, -1):
                begins, covered = [], False
                for service in city.feed.services(day + dt.timedelta(days=night)):
                    for route, _, calls, window, rough in city.feed.runs.get(service, []):
                        at = {stop: n for n, (stop, *_) in enumerate(calls)}
                        if route != leg["route"] or not rough or not at.get(leg["from"], 10**6) < at.get(leg["to"], -1):
                            continue
                        begin = (window[0] if window else 0) + calls[at[leg["from"]]][2] + night * DAY
                        begins.append(begin)
                        if window and leg["leave"] - ready <= 2 * window[2]:  # not last night's trains for a morning ride
                            covered |= begin <= ready <= begin + window[1] - window[0]
                if begins and (covered or not leg["every"] and min(begins) <= ready):
                    if ready < min(begins) + city.opening:
                        return "first_unsure"
                    break
            else:
                return "not_running"
        ready = leg["arrive"]
    return ""


def is_rough(legs: list[dict]) -> bool:
    return any(leg.get("about") for leg in legs)


def look_up(city: City, origin: str, goal: str, when: dict, now: dt.datetime) -> dict:
    """The result for one question: a 'result' word, and the legs when there is a trip."""
    feed, today, day = city.feed, now.date(), when["day"]
    if day > feed.last_day:
        return {"result": "expired"}
    if day < feed.first_day:
        return {"result": "not_started"}
    legs, start = None, when.get("seconds", 0)
    if when["kind"] == "last":
        if now.hour < 4 and not when["named"]:  # after midnight, yesterday's last trips may still be running
            night = day - dt.timedelta(days=1)
            found = last_trip(city, origin, goal, night)
            if found and found[0] - DAY >= seconds_of(now):
                return {"result": "last", "day": night, "legs": found[1]}
            if city.safety and find_trip(city, origin, goal, night, DAY + seconds_of(now), (0,), 0):
                return {"result": "too_close", "day": today}
        found = last_trip(city, origin, goal, day)
        if found and day == today and found[0] < seconds_of(now):
            soon = city.safety and find_trip(city, origin, goal, day, seconds_of(now), (0,), 0)
            return {"result": "too_close" if soon else "last_gone", "day": day}
        if found:
            return {"result": "last", "day": day, "legs": found[1]}
    elif when["kind"] == "first":
        legs = find_trip(city, origin, goal, day, 0, (0,))
        if legs and day == today and legs[0]["leave"] < seconds_of(now) and day < feed.last_day:
            day += dt.timedelta(days=1)  # today's first trip has gone
            legs = find_trip(city, origin, goal, day, 0, (0,))
        if legs and is_rough(legs):
            return {"result": "first_unsure", "day": day}
        if legs:
            return {"result": "first", "day": day, "legs": legs}
    else:
        legs = find_trip(city, origin, goal, day, start)
        trouble = start_trouble(city, legs, day, start) if legs else "none"
        if legs and not trouble:
            return {"result": "trip", "day": day, "legs": legs}
        near = city.safety and find_trip(city, origin, goal, day, start, safety=0)
        if near and not start_trouble(city, near, day, start):
            return {"result": "too_close", "day": day}  # there is one, but so near its rough time that it may be gone
        if legs:
            return {"result": trouble, "day": day}
    ran_today = find_trip(city, origin, goal, day, 0, (0,))
    for ahead in range(1, LOOK_AHEAD + 1):
        later = day + dt.timedelta(days=ahead)
        if later <= feed.last_day and (legs := find_trip(city, origin, goal, later, 0, (0,))):
            if is_rough(legs):  # the next one is a first train, and its time can't be trusted
                return {"result": "not_running", "day": day}
            return {"result": "no_more" if ran_today else "not_that_day", "day": day, "next_day": later, "legs": legs}
    return {"result": "no_more_at_all", "day": day} if ran_today else {"result": "no_route"}


def answer_words(city: City, lang: dict, code: str, origin: str, goal: str, when: dict, found: dict, now: dt.datetime) -> str:
    """The spoken answer. Every stop, line and time in it comes from the timetable."""
    def name(place: str) -> str:
        return city.places[place]["say"][code]

    def at(stop: str) -> str:
        return name(city.place_of[stop])

    today, result, feed = now.date(), found["result"], city.feed
    ask_who = city.operator[code]
    dated = lang["source_unofficial" if city.unofficial else "source"].format(date=date_words(city.dated, code), operator=ask_who)
    if result in ("expired", "not_started"):
        return lang[result].format(date=date_words(feed.last_day if result == "expired" else feed.first_day, code),
                                   operator=ask_who)
    if result == "no_route":
        return f"{lang[result].format(**{'from': name(origin), 'to': name(goal), 'operator': ask_who})} {dated}"
    day = day_words(found["day"], today, code)
    if result == "no_more_at_all":
        return f"{lang[result].format(on=day['on'], operator=ask_who)} {dated}"
    if result in ("not_running", "first_unsure"):
        unsure = lang["no_first_time"].format(operator=ask_who)
        return f"{lang['not_running']} {unsure}" if result == "not_running" else unsure
    if result in ("last_gone", "too_close"):
        return lang[result].format(day=day["day"], operator=ask_who)
    parts = []
    if result in ("no_more", "not_that_day"):
        parts.append(lang[result].format(on=day["on"], next_on=day_words(found["next_day"], today, code)["on"]))
    elif result in ("last", "first"):
        parts.append(lang[f"{result}_intro"].format(day=day["day"]))
    elif found["day"] != today and not when.get("tonight"):  # "tonight at half past twelve" is not "tomorrow"
        parts.append(lang["on_day"].format(on=day["on"]))
    legs = found["legs"]
    for n, leg in enumerate(legs):
        if leg["kind"] == "walk":
            if city.place_of[leg["from"]] != city.place_of[leg["to"]]:
                parts.append(lang["walk"].format(to=at(leg["to"]), minutes=minute_count(-(-leg["seconds"] // 60), code)))
            continue
        facts = {"from": at(leg["from"]), "line": city.lines[leg["route"]][code], "towards": at(leg["end"])}
        if city.place_of[leg["end"]] == city.place_of[leg["from"]]:  # a line that runs in a circle
            facts["towards"] = at(leg["to"])
        if n == 0 and leg["about"] and (result == "last" or not leg["every"]):
            be_there = leg["leave"] - (0 if leg["every"] else city.safety)
            parts.append(lang["be_there_by"].format(**{"from": facts["from"], "time": time_words(be_there // 300 * 300, code, "by")}))
        if leg["every"]:
            parts.append(lang["ride_every"].format(**facts, minutes=minute_count(-(-leg["every"] // 60), code)))
        elif leg["about"]:
            parts.append(lang["ride_about"].format(**facts, time=time_words(leg["leave"] // 300 * 300, code)))
        else:
            parts.append(lang["ride"].format(**facts, time=time_words(leg["leave"], code)))
        if n < len(legs) - 1:
            parts.append(lang["get_off"].format(stop=at(leg["to"])))
    if any(leg["kind"] == "ride" for leg in legs):
        about = any(leg.get("about") for leg in legs)  # then the time is rounded up to five minutes
        step = 300 if about else 60
        arrive = time_words(-(-legs[-1]["arrive"] // step) * step, code, "by")
        parts.append(lang["arrive_about" if about else "arrive"].format(to=name(goal), time=arrive))
    return " ".join([*parts, dated])


# ---------------------------------------------------------------------------
# One conversation: what to ask, and when to answer. No network in here.
# ---------------------------------------------------------------------------
YES = words("yes|yeah|yep|yes please|yes it is|yes that's right|yes that is right|that's right|right|correct|yes correct|ok|okay|"
            "हाँ|हां|हाँ जी|जी हाँ|जी|हाँ सही है|जी सही है|सही है|हाँ बिल्कुल|बिल्कुल|हाँ यही|हाँ वही|हाँ ठीक है|हाँ जाना है|haan|haan ji|ji haan|haan sahi hai|"
            "ಹೌದು|ಹೂಂ|ಹಾ|ಹೌದು ಸರಿ|ಸರಿ|ಹೌದು ಸರಿಯಾಗಿದೆ|ಸರಿಯಾಗಿದೆ|ಹೌದು ಅದೇ|ஆமா|ஆமாம்|சரி|ஆமாம் சரி|ஆமா சரி|சரிதான்|ஆமாம் அதேதான்|ஆம்")
NO = words("no|nope|no it's not|no that's wrong|that's wrong|wrong|not that|no not that|नहीं|नही|जी नहीं|नहीं जी|नहीं गलत है|गलत है|यह गलत है|यह नहीं|nahi|"
           "nahin|ji nahi|ಇಲ್ಲ|ಅಲ್ಲ|ಇಲ್ಲ ತಪ್ಪು|ತಪ್ಪು|ಅದಲ್ಲ|ಬೇಡ|இல்லை|இல்ல|இல்லை தப்பு|தப்பு|அது இல்லை|வேண்டாம்")
NOW = words("now|right now|अभी|अब|abhi|ಈಗ|ಈಗಲೇ|இப்போது|இப்போ|இப்பவே|இப்ப")
ROUTE_WORDS = words("route|way|रास्ता|रूट|ದಾರಿ|ರೂಟ್|வழி|ரூட்")
ORDINALS = [tuple(plain(w) for w in group.split("|")) for group in (  # beginnings, so "पहली वाली" counts too
    "first|1st|पहल|pehl|pahl|ಮೊದಲ|முதல|முதலா", "second|2nd|दूसर|dusr|doosr|ಎರಡ|இரண்டா|ரெண்டா", "third|3rd|तीसर|teesr|ಮೂರ|மூன்றா|மூணா")]
VEHICLES = words("train|metro|bus|ट्रेन|मेट्रो|गाड़ी|बस|ರೈಲು|ಟ್ರೈನ್|ಮೆಟ್ರೋ|ಮೆಟ್ರೊ|ಬಸ್|ரயில்|ட்ரெயின்|மெட்ரோ|வண்டி|பஸ்")
SMALL_WORDS = words("the|a|an|please|to|from|ji|जी|कृपया")


def hide_numbers(text: str) -> str:
    """Hide long numbers (a phone number, a card, a PIN) before anything is sent to Evon or saved.
    A clock time or a bus number is at most three digits in a row, or 10:45."""
    out, run = [], []

    def digits(token: str) -> str:
        bare = plain(token)
        if bare in ("double", "triple", "डबल", "ट्रिपल", "ಡಬಲ್", "டபுள்"):
            return "x"
        joined = re.sub(r"\D", "", bare)
        if joined and not re.search(r"[^\W\d_]", bare) and not re.fullmatch(r"\d\d?:\d\d", bare):
            return joined
        n = NUMBER_OF.get((bare,))
        return str(n) if n is not None else ""

    def flush(following: str = "") -> None:
        found = [digits(t) for t in run]
        if len(run) == 1 and re.fullmatch(r"([01]\d|2[0-3])[0-5]\d", found[0]) and (
                out and plain(out[-1]) in ("at", "around", "about") or plain(following) in O_CLOCK | HOURS | {"hrs"}):
            out.append(f"{found[0][:2]}:{found[0][2:]}")  # "at 2130" is a time, not a private number
            run.clear()
            return
        total = sum(map(len, found))
        hide = any(len(d) >= 4 for d in found) or len(run) >= 4 or total >= 6
        out.extend(["[number]"] if hide else run)
        run.clear()

    for token in text.split():
        if digits(token):
            run.append(token)
        else:
            flush(token)
            out.append(token)
    flush()
    return " ".join(out)


class Talk:
    """One rider. reply() takes what was heard and returns what to say. It ends with an answer or with the staff line."""

    def __init__(self, city: City, lang: dict, code: str, now: dt.datetime):
        self.city, self.lang, self.code, self.now = city, lang, code, now
        self.places: dict[str, str | None] = {"from": None, "to": None}
        self.when: dict | None = None
        self.sure = True  # False: read the trip back and wait for a yes
        self.asked: dict = {}  # the question the rider is answering now
        self.unclear: dict = {}  # side -> what was said for a stop that still has to be settled
        self.lost = 0
        self.refusals = 0  # how often the rider said no to the whole trip
        self.outcome = ""
        self.found: dict = {}

    def name(self, place: str) -> str:
        return self.city.places[place]["say"][self.code]

    def named_elsewhere(self, text: str) -> list[dict]:
        """Places the rider named that are known to be missing from this timetable, such as Terminal 1."""
        heard = f" {plain(text)}"
        return [e for e in self.city.elsewhere.values()
                if any(f" {plain(w)}" in heard and not heard.split(f" {plain(w)}", 1)[1][:1].isdigit() for w in (*e["say"].values(), *e.get("also", [])))]

    def ask(self, kind: str, line: str, **more) -> str:
        self.asked = {"kind": kind, "line": line, **more}
        return line

    def not_understood(self, line: str = "") -> str:
        """Ask again, and after MAX_LOST tries send the rider to a person."""
        self.lost += 1
        if self.lost >= MAX_LOST:
            self.outcome = "sent to staff"
            return self.lang["staff"]
        return line or f"{self.lang['not_heard']} {self.asked.get('line', '')}".strip()

    def reply(self, text: str, evon) -> str:
        """evon: a function that returns Evon's note for this sentence. It is only called for a whole question."""
        if not text:
            return self.not_understood()
        found, rest = find_places(text, self.city.names)
        gone = [] if any(t in NOT_WORDS for t in rest) else self.named_elsewhere(text)
        if gone:
            self.outcome = "not_here"
            return self.lang["not_here"].format(stop=gone[0]["say"][self.code], operator=self.city.operator[self.code])
        settled = self.change_part(found, rest) if self.asked else None
        if settled is None and self.asked:
            settled = self.settle_question(text, found, rest)
        if settled is None:  # a new question, or the first one
            settled = self.understand(text, found, rest, evon())
        if settled:  # a line to say straight away
            return settled
        self.lost = 0
        return self.next_line()

    # --- answers to the bot's own question ---
    def picked_option(self, found: list[Said], rest: list[str]) -> str:
        """"The first one" after "which Badli?" picks a stop. It is not a wish for the first train."""
        if self.asked["kind"] != "choose" or found or any(t in NOT_WORDS for t in rest):
            return ""
        options = self.asked["options"]
        said = {n for n, stems in enumerate(ORDINALS) if any(t.startswith(stems) for t in rest)}
        if not said and any(t in LAST for t in rest):
            said = {len(options) - 1}
        if len(said) != 1 or max(said) >= len(options) or any(t in VEHICLES for t in rest):
            return ""
        return options[said.pop()]

    def change_part(self, found: list[Said], rest: list[str]) -> str | None:
        """'No, to AIIMS' or 'no, at eleven' in the middle of a question: change that part and keep all the others.
        None = this isn't a change. The stop the bot was asking about is kept too, and asked again if it still matters."""
        asked, side = self.asked, self.asked.get("side")
        if self.picked_option(found, rest):
            return None
        if side and asked["kind"] != "need":
            self.unclear[side] = dict.fromkeys(asked.get("options") or [asked["place"]], False)
        before = self.when or {}
        day = before.get("day") if before.get("named") or before.get("day") != self.now.date() else None
        when = read_when(rest, self.now, day) if read_when(rest, self.now).get("kind") != "now" else None
        if when and any(map(is_day, rest)) and when.get("ask") == "ask_time" and not read_time(rest) \
                and not any(t in PERIOD_OF or maybe_time(t) for t in rest) and (before.get("kind") in ("at", "first", "last") or "hour" in before):
            when = {**before, "day": when["day"], "named": True, "tonight": False}  # "no, on Wednesday" keeps the time
        if when and when.get("ask") == "ask_period" and before.get("kind") == "at" \
                and before["seconds"] % (12 * 3600) == (when["hour"] % 12) * 3600 + when["minute"] * 60:
            when = {**before, "day": when["day"]}  # "yes, five o'clock" after "five in the evening"
        spoken = found[0] if len(found) == 1 and not found[0].refused else None
        role = (spoken.role or side) if spoken else None
        no = any(t in NOT_WORDS for t in rest)
        other = bool(role and side and role != side)
        if len(found) > 1 or found and not role or not (role or when) or not (no or other or when and (side or asked["kind"] == "confirm") and not found):
            return None
        if when and asked["kind"] == "period" and "hour" not in when and not read_time(rest):
            return None  # "no, in the morning" answers the question
        if asked["kind"] == "confirm" and not no and (not role or spoken.sure == self.places[role]) \
                and all(not when or when.get(k) == before.get(k) for k in ("kind", "day", "seconds")):
            self.sure = True  # "yes, on Thursday": the same trip in other words is a yes
        if when:
            self.when = when
        if role:
            self.places[role] = spoken.sure or None
            self.unclear.pop(role, None)
            if not spoken.sure:
                self.unclear[role] = spoken.places
        self.asked = {}
        return ""

    def settle_question(self, text: str, found: list[Said], rest: list[str]) -> str | None:
        """'' = settled, a line = say it, None = treat the sentence as a new question."""
        asked, kind, said = self.asked, self.asked["kind"], plain(text)
        if len(found) > 1:
            return None
        refused = any(t in NOT_WORDS for t in rest)
        if kind == "choose":
            options, side = asked["options"], asked["side"]
            picked = self.picked_option(found, rest)
            if found and not refused:
                fits = [p for p in found[0].places if p in options]
                full = [p for p in fits if found[0].places[p]]
                picked = full[0] if len(full) == 1 else fits[0] if len(fits) == 1 else picked
                if not fits:
                    return self.take_stop(side, found, rest, text)
            if not picked:
                return self.not_understood()
            self.places[side], self.asked = picked, {}
            self.unclear.pop(side, None)
            return ""
        if kind == "did_you_mean":
            if said in YES:
                self.places[asked["side"]], self.asked = asked["place"], {}
                self.unclear.pop(asked["side"], None)
                return ""
            if said in NO:
                return self.need(asked["side"])
            return self.take_stop(asked["side"], found, rest, text) if found and not refused else self.not_understood()
        if kind == "need":
            if found and found[0].role and found[0].role != asked["side"]:
                return None
            return self.take_stop(asked["side"], found, rest, text)
        if kind == "confirm":
            if said in YES:
                self.sure, self.asked = True, {}
                return ""
            if said in NO:
                # The stops are asked again. The time is kept and read back again; after a second no, it is asked again too.
                self.refusals += 1
                kept = self.when if self.refusals == 1 else {"ask": "ask_time"}
                self.places, self.when, self.sure, self.unclear = {"from": None, "to": None}, kept, False, {}
                return self.need("from")
            return None if found else self.not_understood()
        # The rest are questions about the time.
        if found:
            return None
        if kind == "passed" and said in YES | NO:
            if said in NO:
                return self.ask("time", self.lang["ask_time"])
            self.when = {"kind": "at", "day": asked["day"] + dt.timedelta(days=1), "seconds": asked["seconds"]}
        elif said in NOW:
            self.when = read_when([], self.now)
        elif kind == "day":
            when = read_when(rest, self.now)
            if not when.get("named"):  # still no day: never guess that it is today
                return self.not_understood()
            again = read_when(asked["rest"], self.now, when["day"])
            self.when = when if when.get("ask") != "ask_time" or again.get("kind") == "now" else again
        else:
            tokens = rest
            if kind == "period" and not read_time(rest) and any(t in PERIOD_OF for t in rest):
                tokens = [*rest, f"{asked['hour']}:{asked['minute']:02d}"]
            when = read_when(tokens, self.now, asked.get("day"))
            if refused or when.get("kind") == "now" and not any(t in NOW for t in rest) or (when.get("ask") == "ask_time" and "ask_time" in self.asked.get("again", "")):
                return self.not_understood()
            self.when = when
        self.asked = {}
        return ""

    def need(self, side: str) -> str:
        self.places[side] = None
        self.unclear.pop(side, None)
        return self.ask("need", self.lang[f"ask_{side}"], side=side)

    def take_stop(self, side: str, found: list[Said], rest: list[str], text: str) -> str:
        """The rider answered with a stop name."""
        when = read_when(rest, self.now)
        if when.get("kind") != "now":
            self.when = when
        self.asked = {}
        self.unclear.pop(side, None)
        if found:
            return self.use_stop(side, found[0].places)
        return self.guess_stop(side, " ".join(t for t in rest if t != "|"))

    def use_stop(self, side: str, places: dict) -> str:
        """'' if the stop is certain, otherwise the question that settles it."""
        if len(places) == 1:
            place, full = next(iter(places.items()))
            if full:
                self.places[side] = place
                return ""
            return self.ask("did_you_mean", self.lang["did_you_mean"].format(stop=self.name(place)), side=side, place=place)
        options = list(places)
        if len(options) > 3:
            self.ask("need", self.lang["unknown_stop"], side=side)
            return self.not_understood(self.lang["unknown_stop"])
        names = f" {self.lang['or']} ".join(map(self.name, options))
        return self.ask("choose", self.lang["which"].format(options=names), side=side, options=options)

    def guess_stop(self, side: str, spoken: str) -> str:
        """No stop has this name. Offer the ones that sound like it, or ask for the name again."""
        close = sounds_like(spoken, self.city.names)
        if not close and spoken.endswith(plain("த்")):  # Evon may copy a Tamil name without its ending: சாகியத்(துக்கு)
            close = sounds_like(spoken + plain("துக்கு"), self.city.names)
        if close:
            return self.use_stop(side, dict.fromkeys(close, False))
        self.ask("need", self.lang["unknown_stop"], side=side)
        return self.not_understood(self.lang["unknown_stop"])

    # --- a whole question ---
    def understand(self, text: str, found: list[Said], rest: list[str], noted: dict | None) -> str:
        """Fixed rules and Evon both say which stop is "from" and which is "to". The rules read the small words
        around each name; Evon reads the whole sentence. If they disagree, the rider is asked."""
        self.asked, self.sure = {}, noted is not None and not any(t in NOT_WORDS for t in rest)
        noted = noted or {}
        kept = [s for s in found if not s.refused]
        if len(kept) >= 2:  # "not from Hill Gate, from Lake View to Airport"
            found = kept
        roles = {side: [s for s in found if s.role == side] for side in ("from", "to")}
        loose = [s for s in found if not s.role]
        if len(found) == 2 and len(loose) == 1:  # "Hill Gate se Old Fort": the other one is the destination
            roles["to" if roles["from"] else "from"] = loose
            loose = []
        when = read_when(rest, self.now)
        if self.when is None or when.get("kind") != "now":
            self.when = when
        heard, choice, unknown = plain(text), {}, {}
        for side in ("from", "to"):
            mine = roles[side][0] if len(roles[side]) == 1 else None
            if len(roles[side]) > 1 or len(found) > 2:
                self.sure = False
            span = plain(str(noted.get(side) or ""))
            theirs, extra = None, False
            if f" {span}" not in f" {heard}":  # it may leave out a Kannada or Tamil ending
                span = ""  # Evon may only copy the rider's own words
            if span:
                named, left = find_places(span, self.city.names)
                extra = bool([t for t in left if t != "|" and t not in SMALL_WORDS | FROM_AFTER | TO_AFTER | FROM_BEFORE | TO_BEFORE])
                theirs = named[0] if len(named) == 1 else None
                if not named and not mine:
                    unknown[side] = span
            if mine and theirs and mine.places == theirs.places:
                choice[side] = mine
                self.sure &= not (extra and mine.sure) and not mine.odd  # a half-heard name gets its own question
            elif mine:
                choice[side] = mine
                self.sure &= not mine.odd and not span
            elif theirs:
                other = roles["to" if side == "from" else "from"]
                if len(found) == 1 and other:
                    continue  # one stop was named, and its own small word already says which side it is
                choice[side] = theirs
                self.sure = False
        if not choice and not unknown and not any(self.places.values()):
            if len(found) == 1:
                self.places["to"] = found[0].sure or None  # just a stop name: most people name where they want to go
                self.sure = False
                return "" if self.places["to"] else self.use_stop("to", found[0].places)
            if any(t in VEHICLES | ROUTE_WORDS for t in rest):  # "I want to know the metro route"
                return self.need("from")
            return self.not_understood()
        for side in ("from", "to"):
            if side in choice or side in unknown:
                said = choice.get(side)
                self.places[side] = said.sure or None if said else None
                self.unclear.pop(side, None)
                if not self.places[side]:
                    self.unclear[side] = said.places if said else unknown[side]
        return self.settle_unclear()

    def settle_unclear(self) -> str:
        """Ask about one unclear stop. The other one is kept, so the rider never has to say it twice."""
        for side in ("from", "to"):
            said = self.unclear.pop(side, None)
            if said and not self.places[side]:
                return self.guess_stop(side, said) if isinstance(said, str) else self.use_stop(side, said)
        return ""

    # --- what comes next ---
    def next_line(self) -> str:
        lang, code, when = self.lang, self.code, self.when
        if line := self.settle_unclear():
            return line
        for side in ("from", "to"):
            if not self.places[side]:
                return self.need(side)
        origin, goal = self.places["from"], self.places["to"]
        if origin == goal:
            self.need("to")
            self.asked["line"] = lang["same"].format(stop=self.name(origin))
            return self.asked["line"]
        if when is None:
            when = self.when = read_when([], self.now)
        if when.get("ask") == "ask_period":
            clock = when["hour"] * 3600 + when["minute"] * 60
            first, second = (period_word(h, code) for h in (when["hour"] % 12, when["hour"] % 12 + 12))
            hour = time_words(clock, code, "plain")
            for word in PERIODS[code]:
                hour = hour.replace(word, "").strip()
            hour = re.sub(" (बजे|ಗಂಟೆಯ|மணி)$", "", hour)
            line = lang["ask_period"].format(hour=hour, first=first, second=second)
            line = line[0].upper() + line[1:]
            return self.ask("period", line, hour=when["hour"], minute=when["minute"], day=when["day"] if when["named"] else None)
        if when.get("ask") == "ask_day":
            return self.ask("day", lang["ask_day"], rest=when["rest"])
        if when.get("ask") == "passed":
            return self.ask("passed", lang["passed"].format(time=time_words(when["seconds"], code, "plain")),
                            day=when["day"], seconds=when["seconds"])
        if when.get("ask"):
            return self.ask("time", lang[when["ask"]], day=when.get("day"))
        if not self.sure:
            line = lang["confirm"].format(**{"from": self.name(origin), "to": self.name(goal), "when": self.when_words()})
            return self.ask("confirm", line)
        self.found = look_up(self.city, origin, goal, when, self.now)
        self.outcome = self.found["result"]
        return answer_words(self.city, lang, code, origin, goal, when, self.found, self.now)

    def when_words(self) -> str:
        when, lang = self.when, self.lang
        if when["kind"] == "now":
            return lang["now"]
        day = day_words(when["day"], self.now.date(), self.code)
        if when["kind"] in ("first", "last"):
            return lang[when["kind"]].format(day=day["day"])
        return f"{day['on']} {time_words(when['seconds'], self.code)}"


# ---------------------------------------------------------------------------
# Prisma: the rider's voice to words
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
    if spoken in LANGUAGES:
        return spoken
    for letters, code in (("[\u0c80-\u0cff]", "kn-IN"), ("[\u0b80-\u0bff]", "ta-IN"), ("[\u0900-\u097f]", "hi-IN"), ("[a-zA-Z]", "en-IN")):
        if not spoken and re.search(letters, text):
            return code
    return lines["fallback_language"]


# ---------------------------------------------------------------------------
# Evon: copies the rider's words for "from" and "to" into a tool call. It never sees the timetable.
# ---------------------------------------------------------------------------
SYSTEM = (
    "A bus and metro rider speaks in Hindi, Kannada, Tamil or English. Call find_route once. "
    "Copy the stop names exactly as they are written in the rider's words, in the same script, one unbroken piece of the text. "
    "Never translate, correct, complete or guess a name. Leave a field empty if the rider did not say it."
)
TOOL = {"type": "function", "function": {
    "name": "find_route",
    "description": "Look up a route in the timetable. The program checks the names and does the search.",
    "parameters": {"type": "object", "required": ["from", "to"], "properties": {
        "from": {"type": "string", "description": "The stop where the rider starts or is now. Empty if not said."},
        "to": {"type": "string", "description": "The stop where the rider wants to go. Empty if not said."}}}}}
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


def ask_evon(llm, usage: dict, text: str) -> dict | None:
    """One request with the rider's words only: no timetable and no earlier turns."""
    import openai

    for attempt in range(1, EVON_TRIES + 1):
        wait = LAST_EVON[0] + 1.1 - time.monotonic()  # Evon allows about 1 request per second per key
        if wait > 0:
            time.sleep(wait)
        LAST_EVON[0] = time.monotonic()
        try:
            response = llm.chat.completions.create(
                model=os.environ["LLM_MODEL"].strip(), temperature=0, max_tokens=200, **thinking_off(),
                messages=[{"role": "system", "content": SYSTEM}, {"role": "user", "content": f"Rider: {text}"}],
                tools=[TOOL], tool_choice="required")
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
        return {side: str(noted.get(side) or "") for side in ("from", "to")}
    except (AttributeError, TypeError, IndexError, ValueError):  # no usable tool call: the rider is asked to confirm
        return None


# ---------------------------------------------------------------------------
# Commands
# ---------------------------------------------------------------------------
def india_now() -> dt.datetime:
    """The time in India, whatever the computer's own time zone is."""
    return dt.datetime.now(INDIA).replace(tzinfo=None)


def a_moment(value: str) -> dt.datetime:
    try:
        moment = dt.datetime.fromisoformat(value)
    except ValueError:
        raise ValueError(f"{value!r} is not a time like \"2026-12-28 08:02\".") from None
    if moment.tzinfo or len(value) < 16:
        raise ValueError(f"{value!r} is not a time like \"2026-12-28 08:02\". It is always India time.")
    return moment


def open_city(args) -> tuple[City, dict]:
    lines = load_lines(args.lines)
    feed = Feed(args.timetable)
    names = args.names or (args.timetable / "city_names.json" if args.timetable.is_dir() else None)
    if names is None:
        raise ValueError(f"Give the names file for {args.timetable.name} with --names.")
    return City(feed, names), lines


def one_place(city: City, typed: str) -> str:
    """The place for a typed name or id. Two that fit stop the program, like the bot, which asks."""
    if typed in city.places:
        return typed
    found, rest = find_places(typed, city.names)
    if len(found) == 1 and found[0].sure and set(rest) <= {"|"}:
        return found[0].sure
    fits = list(found[0].places) if len(found) == 1 else sounds_like(typed, city.names)
    if fits:
        raise ValueError(f"'{typed}' could be: {', '.join(city.places[p]['say']['en-IN'] for p in fits)}. Type the full name.")
    raise ValueError(f"No stop called '{typed}'. The stops are: {', '.join(p['say']['en-IN'] for p in city.places.values())}.")


def clock(seconds: int) -> str:
    return f"{seconds // 3600 % 24:02d}:{seconds // 60 % 60:02d}"


def print_legs(city: City, legs: list[dict]) -> None:
    for leg in legs:
        a, b = (city.places[city.place_of[leg[k]]]["say"]["en-IN"] for k in ("from", "to"))
        if leg["kind"] == "walk" and a == b:
            print(f"  change         {-(-leg['seconds'] // 60)} min  at {a}")
        elif leg["kind"] == "walk":
            print(f"  walk           {-(-leg['seconds'] // 60)} min  {a} -> {b}")
        elif leg["every"]:
            print(f"  every {-(-leg['every'] // 60):>2} min   by {clock(-(-leg['arrive'] // 60) * 60)}  {a} -> {b}  ({leg['route']})")
        else:
            print(f"  {clock(leg['leave'])} - {clock(-(-leg['arrive'] // 60) * 60)}  {'about' if leg['about'] else '     '}  {a} -> {b}  ({leg['route']})")


def cmd_route(args) -> None:
    city, lines = open_city(args)
    now = a_moment(args.at) if args.at else india_now()
    origin, goal = one_place(city, args.start), one_place(city, args.goal)
    if origin == goal:
        raise ValueError("The two stops are the same.")
    when = {"kind": args.trip, "day": now.date(), "named": False}
    if args.trip == "next":
        when = {"kind": "now", "day": now.date(), "seconds": seconds_of(now)}
    found = look_up(city, origin, goal, when, now)
    print(f"{found['result']}  {found.get('next_day') or found.get('day') or ''}".rstrip())
    print_legs(city, found.get("legs", []))
    for code in args.language or LANGUAGES:
        print(f"  {code}  {answer_words(city, lines['languages'][code], code, origin, goal, when, found, now)}")


def cmd_check(args) -> None:
    city, lines = open_city(args)
    feed, today = city.feed, india_now().date()
    runs = [run for service in feed.runs.values() for run in service]
    print(f"  timetable   {feed.first_day} to {feed.last_day}, dated {city.dated}")
    print(f"  credit      {city.credit}")
    print(f"  places      {len(city.places)}, lines {len(city.lines)}, trips {sum(r[3] is None for r in runs)}, "
          f"'every N minutes' windows {sum(r[3] is not None for r in runs)}")
    for day in (today + dt.timedelta(days=n) for n in range(3)):
        inside = feed.first_day <= day <= feed.last_day
        print(f"  {day}  {', '.join(sorted(feed.services(day))) or 'nothing runs' if inside else 'outside the timetable'}")
    shared: dict[str, set] = {}
    for name, entry in city.names.items():
        full = [p for p, whole in entry["places"].items() if whole]
        if len(full) > 1:
            shared.setdefault(", ".join(sorted(full)), set()).add(" ".join(name))
    for places in shared:
        print(f"  Note: {places} share a name, so the bot asks which one.")
    for warning in feed.warnings:
        print(f"  Note: {warning}")
    for code in LANGUAGES:  # say every stop and line once, so a mistake shows up now
        date_words(city.dated, code), date_words(feed.last_day, code), date_words(feed.first_day, code)
    print("  Warning: this timetable has ended. The bot will give no times. Get a new one."
          if today > feed.last_day else "All files are ready to use.")


def cmd_extract(args) -> None:
    """Copy whole lines from a big timetable. Every trip of a chosen line is kept, so 'next' stays true."""
    out: Path = args.out
    if out.exists() and any(out.iterdir()):
        raise ValueError(f"{out} already has files in it. Give a new folder name with --out.")
    tables = read_tables(args.feed)
    routes = {r.strip() for r in args.routes.split(",") if r.strip()}
    known = {r["route_id"]: r.get("route_long_name") or r.get("route_short_name") or "" for r in tables["routes"]}
    if not routes or routes - set(known):
        listed = ", ".join(f"{i} ({n})" for i, n in list(known.items())[:40])
        raise ValueError(f"Give route ids from routes.txt with --routes. This timetable has: {listed}.")
    tables["routes"] = [r for r in tables["routes"] if r["route_id"] in routes]
    owners = {r.get("agency_id", "") for r in tables["routes"]}
    tables["agency"] = [r for r in tables["agency"] if len(tables["agency"]) == 1 or r.get("agency_id", "") in owners]
    tables["trips"] = [r for r in tables["trips"] if r["route_id"] in routes]
    trips, services = {r["trip_id"] for r in tables["trips"]}, {r["service_id"] for r in tables["trips"]}
    tables["stop_times"] = [r for r in tables["stop_times"] if r["trip_id"] in trips]
    tables["frequencies"] = [r for r in tables["frequencies"] if r["trip_id"] in trips]
    stops = {r["stop_id"] for r in tables["stop_times"]}
    stops |= {r["parent_station"] for r in tables["stops"] if r["stop_id"] in stops and r.get("parent_station")}
    tables["stops"] = [r for r in tables["stops"] if r["stop_id"] in stops]
    tables["transfers"] = [r for r in tables["transfers"] if {r["from_stop_id"], r["to_stop_id"]} <= stops]
    for name in ("calendar", "calendar_dates"):
        tables[name] = [r for r in tables[name] if r["service_id"] in services]
    out.mkdir(parents=True, exist_ok=True)
    for name, rows in tables.items():
        if rows:
            with open(out / f"{name}.txt", "w", encoding="utf-8", newline="") as f:
                writer = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n", restval="")
                writer.writeheader()
                writer.writerows(rows)
            print(f"  {name + '.txt':<20} {len(rows):>6} rows")
    stations = [r for r in tables["stops"] if not (r.get("parent_station") and r["parent_station"] in stops)]
    blank = dict.fromkeys(LANGUAGES, "")
    names = {"timetable_date": "", "credit": "", "unofficial": True, "change_minutes": 3, "safety_minutes": 10, "opening_minutes": 30,
             "files": [name for name, rows in tables.items() if rows], "not_here": [],
             "operator": {**blank}, "covers": {**blank},
             "places": [{"id": r["stop_id"], "stops": [r["stop_id"]], "say": {**blank, "en-IN": r["stop_name"]}, "also": []}
                        for r in stations],
             "lines": {r["route_id"]: {**blank, "en-IN": known[r["route_id"]]} for r in tables["routes"]}}
    save_json(out / "city_names.json", names)
    print(f"Saved {len(routes)} line(s) to {out}. Now fill in {out / 'city_names.json'}: the timetable's date, "
          "the credit its licence asks for, and every name in each language.")


def turn_file(audio: Path, rider: dict, n: int) -> Path:
    return audio / rider["id"] / f"turn_{n}.wav"


def load_riders(path: Path) -> list[dict]:
    riders = load_json(path)["riders"]
    if len({r["id"] for r in riders}) != len(riders):
        raise ValueError(f"Two riders in {path.name} have the same id.")
    for rider in riders:
        if not re.fullmatch(r"[A-Za-z0-9_-]+", rider["id"]):
            raise ValueError(f"The id {rider['id']!r} in {path.name} may only have English letters, digits, _ and -.")
        if not rider["turns"]:
            raise ValueError(f"{rider['id']} in {path.name} has no turns.")
        if rider.get("asked_at"):
            a_moment(rider["asked_at"])
    return riders


def cmd_make_sample(args) -> None:
    keep_sample(args.out, HERE / "sample_riders", args.force)
    riders = load_riders(args.riders)
    for rider in riders:
        check_voice(rider["voice"], rider["id"])
        for text in rider["turns"]:
            check_tags(text)
    client, billable = TimbreClient(), 0
    for rider in riders:
        for n, text in enumerate(rider["turns"], start=1):
            path = turn_file(args.out, rider, n)
            client.synthesize(text, voice=rider["voice"], language=rider["language"], audio_config=AUDIO, output_file=path)
            billable += len(text)
            print(f"  {rider['id']:<14} turn {n}  {seconds(read_wav(path)):4.1f}s  {text}")
    print(f"Saved {sum(len(r['turns']) for r in riders)} rider turns to {args.out}. Billable characters: {billable}")


def save_json(path: Path, value) -> None:
    """Write to a new file first, so a stopped run never leaves half a file behind."""
    path.parent.mkdir(parents=True, exist_ok=True)
    fresh = path.with_name(path.name + ".new")
    fresh.write_text(json.dumps(value, ensure_ascii=False, indent=2, default=str) + "\n", encoding="utf-8")
    fresh.replace(path)


def cmd_ask(args) -> None:
    city, lines = open_city(args)
    riders = load_riders(args.riders)
    audio: dict[tuple, bytes] = {}
    for rider in riders:
        for n in range(1, len(rider["turns"]) + 1):
            path = turn_file(args.audio, rider, n)
            if not path.exists():
                raise ValueError(f"{path} is missing. Run make-sample first.")
            audio[rider["id"], n] = read_wav(path)  # every file is opened before the first paid request
            if not 0.3 <= seconds(audio[rider["id"], n]) <= 30:
                raise ValueError(f"{path} is {seconds(audio[rider['id'], n]):.1f} s. Each turn must be 0.3 to 30 seconds.")
    replay = {} if args.llm else load_json(args.replay)
    if missing := [] if args.llm else [r["id"] for r in riders if r["id"] not in replay]:
        raise ValueError(f"{args.replay.name} has no saved notes for {', '.join(missing)}.")
    client = TimbreClient()
    llm = make_llm() if args.llm else None

    paid = args.out / "clips" / "clips.json"  # the text of every clip, so a second run doesn't pay for it again
    clips: dict[str, str] = load_json(paid) if paid.is_file() and not os.getenv("TIMBRE_DRY_RUN") else {}
    log, turns = [], {}
    usage, heard_seconds, billable = {"calls": 0, "input": 0, "output": 0}, 0.0, 0
    gap = bytes(int(0.5 * RATE) * 2)

    def say(text: str, code: str) -> bytes:
        nonlocal billable
        voice = lines["languages"][code]["voice"]
        key = f"{voice}|{code}|{text}"
        path = args.out / "clips" / clips.get(key, f"{len(clips) + 1:03d}.wav")
        if key not in clips or not path.is_file():
            client.synthesize(text, voice=voice, language=code, audio_config=AUDIO, output_file=path)
            billable += len(text)
            clips[key] = path.name
            save_json(paid, clips)
        return read_wav(path)

    for rider in riders:
        now = a_moment(rider["asked_at"]) if rider.get("asked_at") else india_now()
        print(f"Rider {rider['id']}, {now:%a %d %b %Y %H:%M}:")
        sound, talk, entry = b"", None, {"rider": rider["id"], "asked_at": f"{now:%Y-%m-%d %H:%M}", "outcome": "", "timetable": city.credit, "turns": []}
        log.append(entry)
        turns[rider["id"]] = []
        for n in range(1, len(rider["turns"]) + 1):
            saved = replay[rider["id"]][n - 1] if not args.llm and n <= len(replay[rider["id"]]) else {}
            text, detected = transcribe(turn_file(args.audio, rider, n), client.api_key)
            heard_seconds += seconds(audio[rider["id"], n])
            if os.getenv("TIMBRE_DRY_RUN") and saved:  # the pretend Prisma always hears the same sentence
                text, detected = saved["heard"], saved["detected"]
            text, note = hide_numbers(text), {}
            if talk is None:  # the language of the first turn is the language of the conversation
                code = pick_language(detected, text, lines)
                talk = Talk(city, lines["languages"][code], code, now)
                greeting = " ".join(talk.lang["greeting"].format(covers=city.covers.get(code, "")).split())
                sound += say(greeting, code) + gap
                print(f"  bot    {greeting}")

            def evon() -> dict | None:
                note.update((ask_evon(llm, usage, text) if llm else saved.get("noted")) or {})
                return note or None

            line = talk.reply(text, evon)
            sound += audio[rider["id"], n] + gap + say(line, talk.code) + gap
            turns[rider["id"]].append({"heard": text, "detected": detected, "noted": note})
            entry["turns"].append({"heard": text, "noted": note, "said": line})
            entry["outcome"] = talk.outcome or "not finished"
            if talk.found.get("legs"):
                entry["legs"] = talk.found["legs"]
            print(f"  rider  {text or '(nothing heard)'}")
            if note:
                print(f"    evon   from: {note['from'] or '-'}   to: {note['to'] or '-'}")
            print(f"  bot    {line}", flush=True)
            save_json(args.out / "conversations.json", log)  # after every turn, so a stopped run keeps what happened
            save_json(args.out / "turns.json", turns)
            if talk.outcome:
                break
        write_wav(args.out / f"{rider['id']}.wav", sound)
        print(f"  -> {entry['outcome']}, {seconds(sound):.0f} s")
    print(f"Saved {len(riders)} conversations to {args.out}. Billable characters: {billable}. "
          f"Prisma audio: {heard_seconds:.1f} s. "
          f"Evon: {usage['calls']} calls, {usage['input']} input and {usage['output']} output tokens.")
    print(f"Timetable: {city.credit}")


def main() -> None:
    for stream in (sys.stdout, sys.stderr):  # Windows can't print Hindi to a file or a pipe without this
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = parser.add_subparsers(dest="command", required=True)
    files = argparse.ArgumentParser(add_help=False)
    files.add_argument("--timetable", type=Path, default=HERE / "delhi_metro", help="a folder of GTFS files, or a GTFS zip")
    files.add_argument("--names", type=Path, help="names of the stops (default: city_names.json in the timetable's folder)")
    files.add_argument("--lines", type=Path, default=HERE / "spoken_lines.json")
    r = sub.add_parser("route", parents=[files], help="find a route with typed stop names (free)")
    r.add_argument("start", help="where the trip starts, in quotes")
    r.add_argument("goal", help="where it ends, in quotes")
    r.add_argument("--at", help='India time, such as "2026-12-28 08:02" (default: now)')
    r.add_argument("--trip", choices=("next", "first", "last"), default="next")
    r.add_argument("--language", action="append", choices=LANGUAGES, help="show the answer in this language only")
    sub.add_parser("check", parents=[files], help="check the timetable, the names and the sentences (free)")
    x = sub.add_parser("extract", help="copy chosen lines from a downloaded GTFS zip into a small folder (free)")
    x.add_argument("feed", type=Path, help="the GTFS zip or folder you downloaded")
    x.add_argument("--routes", default="", help="route ids from routes.txt, with commas between them")
    x.add_argument("--out", type=Path, default=Path("my_city"))
    m = sub.add_parser("make-sample", help="voice the sample riders with Timbre 3")
    m.add_argument("--riders", type=Path, default=HERE / "sample_riders.json")
    m.add_argument("--out", type=Path, default=HERE / "sample_riders")
    m.add_argument("--force", action="store_true", help="replace the sample that comes with this cookbook")
    a = sub.add_parser("ask", parents=[files], help="answer every sample rider")
    a.add_argument("--riders", type=Path, default=HERE / "sample_riders.json", help="who asks, when, and how many turns")
    a.add_argument("--audio", type=Path, default=HERE / "sample_riders", help="folder with RIDER_ID/turn_N.wav for every turn")
    a.add_argument("--out", type=Path, default=HERE / "out")
    a.add_argument("--llm", action=argparse.BooleanOptionalAction, default=True,
                   help="--no-llm replays the notes saved in --replay instead of asking Evon (free)")
    a.add_argument("--replay", type=Path, default=HERE / "sample_evon_turns.json")
    args = parser.parse_args()
    {"route": cmd_route, "check": cmd_check, "extract": cmd_extract, "make-sample": cmd_make_sample, "ask": cmd_ask}[args.command](args)


def name_locked_file() -> None:
    try:
        main()
    except PermissionError as err:
        name = err.filename2 or err.filename
        raise ValueError(f"Can't open {name or 'a file'}. It is probably open in another program. Close it there and try again.") from None


if __name__ == "__main__":
    run(name_locked_file)
```

</details>
