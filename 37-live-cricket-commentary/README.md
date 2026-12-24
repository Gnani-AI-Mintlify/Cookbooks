# Live Hindi cricket commentary from a ball-by-ball feed with Gnani Timbre 3

> **Reading this in VS Code, Notepad or TextEdit?** You're looking at the raw text, full of symbols like `#`, `**`, `|` and `` ``` ``. In **VS Code**, press **Ctrl + Shift + V** (Mac: **Cmd + Shift + V**) to see the formatted page, with real headings, bold text, tables and clickable links. On GitHub the page is formatted automatically.

Turn a cricket scoring app's ball-by-ball feed into live spoken Hindi commentary with Gnani Timbre 3 text-to-speech, for matches no human commentator covers. Gnani's Evon AI writes excited calls for fours, sixes and wickets, and Timbre 3 voices speak every ball and the exact score.

> **Hear the result first:** open [sample.mp3](sample.mp3). It is 45 seconds, a shortened extract of the 82 seconds a real run makes. You hear the scorer set up the chase (21 needed from 12 balls), the commentator shout Vikas Joshi's catch, and the score after the wicket. Then a single to end the 19th over and the score, two runs in the last over, the winning four, and the scorer announcing the win by three wickets.

| | |
|---|---|
| **Time needed** | About 20 minutes the first time |
| **Cost** | About ₹1.90 to run the sample: ₹1.76 for 976 characters of speech, and under ₹0.16 for Evon. The test in [Step 4](#step-4-test-it-for-free) is free. |
| **Difficulty** | Intermediate. The sample runs as it is, with nothing to change. For your own match you write the match and its ball-by-ball feed in two settings files. No coding. |
| **Language of the sample** | Hindi, written in Hindi script (देवनागरी). See [Which languages does this work with?](#which-languages-does-this-work-with) |
| **What else you need** | Nothing extra |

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
12. [Before it airs](#before-it-airs)
13. [Cost of Gnani Timbre 3 and Evon](#cost-of-gnani-timbre-3-and-evon)
14. [Next steps](#next-steps)
15. [FAQ](#faq)

## What this does, in plain words

It is built for a sports app that streams district T20 matches with no TV commentator. The app already gets a **ball-by-ball feed** from the scorer's tablet: one small record per ball saying who bowled, who batted, how many runs, and whether anyone was out. This program turns that feed into spoken commentary.

**You give it two files:**

| File | What's in it | Example |
|---|---|---|
| **The match** ([match.json](match.json)) | The teams, the target, the starting score, the two voices, how each player's name is spoken, and the fixed lines for ordinary balls. | `"Sameer Khan": "समीर ख़ान"`, target 171 |
| **The ball-by-ball feed** ([balls.json](balls.json)) | One line per ball, as the scoring app sends it. | `{"id": "20.1", "bowler": "Imran Qureshi", "batter": "Sameer Khan", "runs": 6}` |

**For each ball, it:**

| Step | What happens | Which Gnani service does it |
|---|---|---|
| 1. **Keeps the score** | Adds the runs, the ball and any wicket. | None. The program does this itself. |
| 2. **Writes the line** | An ordinary ball gets one of your fixed lines. A four, a six, a wicket or the winning ball goes to Evon, which writes one excited line. If Evon's line is wrong twice, the fixed line is used. | **Evon**, Gnani's AI writing model |
| 3. **Speaks it** | The commentator says the line. After a wicket, each over and the result, a second voice, the scorer, reads the exact score. | **Timbre 3**, Gnani's text-to-speech service (it turns written text into speech) |

**The score is never left to the AI.** The scorer says every score from a fixed table of Hindi number words ("एक सौ छप्पन रन, सात विकेट"). An Evon line with a digit or a Hindi number word in it is rejected, in every common spelling, and so is a line that says the match is won when it isn't.

**You get** a clip for every ball, all the clips joined in one file, and a log of every line. Most balls are ready in under 2 seconds, and a wicket in about 3, long before the next ball.

## Which languages does this work with?

| Set `language` in [match.json](match.json) to | Write your fixed lines and player names in | What to expect |
|---|---|---|
| `hi-IN` (Hindi) | Hindi script | **Recommended.** This is what the sample uses and what was tested. |
| `mr-IN` (Marathi), `ta-IN` (Tamil), `bn-IN` (Bengali) and other Indian languages | That language's own script | **Not tested.** The score is said in digits, which Timbre reads itself. Also translate the `facts` words (see [The checks for Evon](#the-checks-for-evon-facts)). |
| `en-IN` (Indian English) | English | **Not tested.** Every Evon line would be rejected for its English letters, so only the fixed lines would be spoken. |

**Why Hindi script and not English letters?** The voice reads exactly what you write. In Hindi script (देवनागरी) every letter tells the voice how the word sounds; the same words in English letters ("shandaar chauka") can be read in more than one way. Write player names as `"समीर ख़ान"`, not `"Sameer Khan"`. **Hindi typed in English letters is not recommended, and not tested.**

## What's in this folder

| File | What it is | Do you need to change it? |
|---|---|---|
| [commentate_match.py](commentate_match.py) | **The program itself.** You run this. It also holds the Hindi number words for the score. | No |
| [dry_run.py](dry_run.py) | **The free tester.** Runs the program against a pretend Gnani service, so nothing is charged ([Step 4](#step-4-test-it-for-free)). | No |
| [match.json](match.json) | **The match:** teams, target, starting score, voices, players' spoken names, the fixed lines and the checks for Evon. The sample is the last two overs of a made-up T20 final in Indore. | **Yes**, for your own match ([how](#write-your-own-match)) |
| [balls.json](balls.json) | **The ball-by-ball feed:** the 12 deliveries (11 legal balls and one wide) of the last two overs. | **Yes**, for your own match ([how](#write-the-ball-by-ball-feed)) |
| [sample_evon_lines.json](sample_evon_lines.json) | The lines Evon wrote for the sample's big moments on a real run, saved so you can replay them for free. | No |
| [.env.example](.env.example) | **A template for your private API key** and the Evon settings. You copy it to a file called `.env`. | **Yes, once** ([Step 3](#step-3-add-your-api-key)) |
| [requirements.txt](requirements.txt) | The list of Python add-ons this program needs. | No |
| [sample.mp3](sample.mp3) | What the result sounds like, so you know what to expect. | No |
| `out/` | Appears after your first run. The clips, the joined commentary and the log are saved here. | No |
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

Your key needs **LLM access** (an **LLM** is the kind of AI that writes text), so it can use Evon. If you're not sure, the program tells you on the first real run (see [If something goes wrong](#if-something-goes-wrong)). The free test in [Step 4](#step-4-test-it-for-free) doesn't need it.

### 3. A terminal open in this folder

A **terminal** is a window where you type commands.

- **Windows:** open this folder (`37-live-cricket-commentary`) in File Explorer. Click the address bar at the top, type `powershell` and press **Enter**. A blue or black window opens, already inside this folder.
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

This creates a folder called `.venv` (a "virtual environment") that keeps this program's add-ons separate from the rest of your computer. "Switching it on" (**activating** it) makes the terminal use that folder.

**1a. Create the space** (only once). It prints nothing when it works:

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
> **Windows:** if you see "running scripts is disabled on this system", run `Set-ExecutionPolicy -Scope Process Bypass` (if it asks, type `Y` and press **Enter**), then run 1b again. This only affects the window you have open.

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

**You should see** a line starting with `Successfully installed`. A `[notice] A new release of pip is available` line after it is safe to ignore.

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

1. **No quotes and no spaces** around the key.
2. **Leave the two Evon lines as they are.** `LLM_BASE_URL` and `LLM_MODEL` are already filled in.
3. **Leave `LLM_API_KEY` empty.** Evon uses the same Gnani key.
4. **Save the file and close the editor.**

No key yet? The free test in Step 4 sends nothing, so you can leave the key empty for now. You need your real key only for Step 5.

> **Mac:** files that start with a dot are hidden. Press **Cmd + Shift + .** in Finder to see them.

### Step 4: Test it for free

This runs the whole program against a pretend version of Gnani's service. **Nothing is sent and nothing is charged.** It tells you how many characters a real run would bill. The `--no-llm` option means Evon isn't asked either: the program replays the lines Evon wrote on a real run, saved in [sample_evon_lines.json](sample_evon_lines.json).

**Windows:**

```powershell
python dry_run.py commentate_match.py --no-llm --out out/test
```

**Mac:**

```bash
python3 dry_run.py commentate_match.py --no-llm --out out/test
```

**You should see** one line per ball, with the scorer's updates under the balls that have them, then a summary. You don't need to read the Hindi; if your terminal shows it as boxes or odd symbols, that's fine. Check the last two lines (`...` marks lines left out here; your times can differ a little):

```text
Malwa T20 League final, Holkar ground, Indore: target 171, 150/6 with 12 balls left. Commentator Harshad, scorer Shivani.
  start   scorer  3.4s         जीत के लिए बारह गेंदों में इक्कीस रन चाहिए।
  19.1    fixed   3.4s   0.0s  अर्जुन राठौड़ की कसी हुई गेंद, कोई रन नहीं।
  ...
  19.4    saved   8.8s   0.1s  <shouting> अर्जुन राठौड़ ने विकास जोशी को कैच आउट करा दिया, राहुल मिश्रा ने लपका! भीड़ में उत्साह का माहौल है।
          scorer  7.3s         इंदौर टाइगर्स का स्कोर एक सौ छप्पन रन, सात विकेट। जीत के लिए आठ गेंदों में पंद्रह रन चाहिए।
  ...
  20.5    saved   5.8s   0.1s  <excited> दिनेश पटेल ने इमरान क़ुरैशी की गेंद पर चौका जड़ा, मैच जीत लिया!
          scorer  8.3s         इंदौर टाइगर्स का स्कोर एक सौ बहत्तर रन, सात विकेट। <excited> इंदौर टाइगर्स ने तीन विकेट से मैच जीत लिया!
Slowest ball: 19.4, 0.1 s from delivery to audio. Every ball was ready and spoken within the 30 s gap.
Saved commentary.wav (92 s), commentary.json, evon_lines.json and 16 clips to out\test. Billable characters: 976. Evon: 0 call(s), 0 tokens.
[dry run] 16 request(s), 976 billable characters
```

(On a Mac the folder is shown as `out/test`.) The audio files in `out/test` are just beeps, and the second time on each line (how long the ball took to get ready) is near zero, because nothing goes over the internet. **That's expected.** `saved` means the line came from [sample_evon_lines.json](sample_evon_lines.json); `fixed` means it came from your fixed lines in [match.json](match.json).

> **Always keep `--no-llm` in a test run.** Without it, the test asks the real Evon, and Evon is billed.

### Step 5: Run the sample match for real

**Where to type this:** in the same terminal window as Steps 1 to 4. Check the line still starts with `(.venv)`. If you closed the window, open a new terminal in this folder ([how](#3-a-terminal-open-in-this-folder)) and run [Step 1b](#step-1-make-a-private-python-space) first.

**Windows:**

```powershell
python commentate_match.py
```

**Mac:**

```bash
python3 commentate_match.py
```

This needs your real key in `.env` and credit on your Gnani account. It takes about 20 seconds and costs about ₹1.90. **You should see** (shortened with `...`):

```text
Malwa T20 League final, Holkar ground, Indore: target 171, 150/6 with 12 balls left. Commentator Harshad, scorer Shivani.
  start   scorer  3.0s         जीत के लिए बारह गेंदों में इक्कीस रन चाहिए।
  19.1    fixed   3.0s   0.6s  अर्जुन राठौड़ की कसी हुई गेंद, कोई रन नहीं।
  19.2    fixed   2.7s   2.2s  <excited> समीर ख़ान का शानदार चौका!
          note: Evon's line failed a check: say no numbers (you said चार), so the fixed line was used
  ...
  19.4    evon    6.6s   2.5s  <shouting> अर्जुन राठौड़ ने विकास जोशी को कैच आउट करा दिया, राहुल मिश्रा ने लपका! भीड़ में उत्साह का माहौल है।
          scorer  6.6s         इंदौर टाइगर्स का स्कोर एक सौ छप्पन रन, सात विकेट। जीत के लिए आठ गेंदों में पंद्रह रन चाहिए।
  ...
  20.1    evon    7.0s   1.4s  <shouting> इमरान क़ुरैशी की गेंद पर समीर ख़ान ने छक्का जड़ा, भीड़ झूम उठी! <pauses> अब मैच बराबरी पर है।
  ...
  20.5    evon    4.6s   2.2s  <excited> दिनेश पटेल ने इमरान क़ुरैशी की गेंद पर चौका जड़ा, मैच जीत लिया!
          scorer  7.3s         इंदौर टाइगर्स का स्कोर एक सौ बहत्तर रन, सात विकेट। <excited> इंदौर टाइगर्स ने तीन विकेट से मैच जीत लिया!
Slowest ball: 19.4, 2.5 s from delivery to audio. Every ball was ready and spoken within the 30 s gap.
Saved commentary.wav (82 s), commentary.json, evon_lines.json and 16 clips to out. Billable characters: 976. Evon: 5 call(s), 2802 tokens.
```

**How to read a ball line** (it starts with the ball's `id` from the feed, like `19.4`):

| Part | What it means |
|---|---|
| `evon`, `fixed` or `saved` | Where the line came from: Evon, your fixed lines, or the saved Evon lines (with `--no-llm`). |
| `6.6s` | How long the spoken clip is. |
| `2.5s` | How long it took from the ball arriving to the audio being ready: Evon's writing plus Timbre's speaking. |
| `note: ...` | Evon's line failed a check twice, so the fixed line was spoken. The reason follows. |

Three of the four big moments got an Evon line, and the four at 19.2 fell back to the fixed line because Evon said "चार" (four) twice. Every ordinary ball was ready in under 2 seconds and every big moment in under 3. The scores are all correct, because they come from the program. **Evon's lines can still get the match situation wrong.** At 20.1 it added "अब मैच बराबरी पर है" ("the match is level now"), with 6 still needed from 5 balls. The checks catch the facts that matter most (out or not out, four or six, won or lost, and numbers), not every opinion; see [Before it airs](#before-it-airs). Evon's wording changes on every run, so yours will differ.

### Step 6: Listen to your result

Open this cookbook's folder (`37-live-cricket-commentary`) in File Explorer (Mac: Finder). After the real run in [Step 5](#step-5-run-the-sample-match-for-real), the results are in the `out` folder inside it. If you have only done the free test, open `out`, then `test`, instead: it has the same files, but every clip is a beep. You'll find:

| File | What it is | How to open it |
|---|---|---|
| **commentary.wav** | All the clips in order, with a short gap between balls, so you hear the whole spell in about a minute and a half. | **Double-click to play.** It should sound like a longer [sample.mp3](sample.mp3). |
| **clips** (folder) | One clip per ball, like `05_19.4.wav`, plus the scorer's updates, like `05_19.4_score.wav`. The number at the front keeps them in order. | Double-click any clip. |
| **commentary.json** | The log. It starts with the match, the voices, the result and a `too_slow` list of balls that weren't ready in time. Then every ball: its kind, where the line came from, the text and length of each clip, how long it took to make, and any note. | Any text editor. |
| **evon_lines.json** | The lines Evon wrote on this run, in the same form as [sample_evon_lines.json](sample_evon_lines.json). | Any text editor. |

> If the Hindi text looks like strange symbols in Notepad, open the file in VS Code instead. The file itself is fine.

### Step 7 (optional): Run it without Evon

To hear the real voices without paying for Evon, add `--no-llm`. Timbre runs for real, but the big moments use Evon's lines saved in [sample_evon_lines.json](sample_evon_lines.json), and any big moment without a saved line that fits gets your fixed line.

**Where to type this:** the same terminal, line starting `(.venv)`.

**Windows:**

```powershell
python commentate_match.py --no-llm
```

**Mac:**

```bash
python3 commentate_match.py --no-llm
```

This costs about ₹1.76 (976 characters). For your own match, `--no-llm` speaks only your fixed lines, which is a complete commentary on its own, just with less variety.

## Make it your own

### Write your own match

Open [match.json](match.json) in any text editor (Notepad, TextEdit, VS Code) and change it for your match.

> **Save it as plain text, UTF-8.** Notepad and VS Code do this by default. **In TextEdit (Mac), first choose Format > Make Plain Text**, or the program can't read the file.

> **Tip: typing in Hindi script without a Hindi keyboard.** Use [Google Input Tools](https://www.google.com/inputtools/try/) or the Hindi keyboard built into Windows, Mac or your phone. You type `chauka` in English letters and it turns into `चौका` as you go. Paste the result into [match.json](match.json).

The file has four parts: **the settings at the top**, **the checks for Evon** (`facts`), **the players** (`players`) and **the fixed lines** (`say`). Every field is **needed** except `match` and `_note`.

#### The settings at the top

| Setting | What it means | Example from the sample |
|---|---|---|
| `match` | The match's name. Shown on screen and given to Evon. Optional. | `"Malwa T20 League final, Holkar ground, Indore"` |
| `language` | The language of the commentary. See [Which languages does this work with?](#which-languages-does-this-work-with) | `"hi-IN"` |
| `voices` > `commentator` | The voice for every ball. One of [the 13 voices](#the-13-voices). | `"Harshad"` |
| `voices` > `scorer` | The voice for the score updates. Pick one that sounds different from the commentator. | `"Shivani"` |
| `batting_team`, `bowling_team` | The team names, as they should be spoken. The batting team is the one chasing. | `"इंदौर टाइगर्स"` |
| `overs` | Overs in the innings, 6 legal balls each. | `20` |
| `target` | Runs the batting team needs to win. | `171` |
| `start` | The score when commentary starts: `runs`, `wickets`, and legal `balls` already bowled in the innings. Use `{"runs": 0, "wickets": 0, "balls": 0}` from the first ball. | `{"runs": 150, "wickets": 6, "balls": 108}` (18 overs) |
| `ball_gap_seconds` | About how long between balls. A ball whose audio isn't ready and finished within this time is listed as too slow. | `30` |
| `max_line_chars` | The longest line Evon may write, in characters. 140 is about 10 seconds of Hindi. | `140` |
| `evon_for` | Which kinds of ball go to Evon. Any of `dot`, `runs`, `wide`, `no_ball`, `four`, `six`, `wicket`, `win`. Each one adds an Evon request and about 2 seconds. | `["four", "six", "wicket", "win"]` |
| `evon_tags` | The audio tags Evon may use. Only from [the 13 tags](#add-feelings-with-timbre-3-audio-tags). | `["excited", "shouting", "pauses", "sigh", "laugh"]` |

#### The checks for Evon (`facts`)

Each is a list of words. An Evon line is rejected unless it uses one of the words for what happened. Write them in the commentary language.

| Key | Evon's line must use one of these words when | Sample |
|---|---|---|
| `four` | the ball was a four | `["चौका", "चौके"]` |
| `six` | the ball was a six | `["छक्का", "छक्के"]` |
| `wicket` | a batter was out | `["आउट", "विकेट", "कैच", "बोल्ड", "पवेलियन"]` |
| `win` | the ball won the match | `["जीत", "जिता"]` |
| `out_words` | **must not** be used when nobody was out | `["आउट", "विकेट", "कैच", "पवेलियन"]` |

#### The players

Every name in the feed, written as the feed writes it, then the name as it should be spoken. A ball with a name that isn't here stops the program before anything is paid for.

```json
"players": {
  "Sameer Khan": "समीर ख़ान",
  "Rahul Mishra": "राहुल मिश्रा"
}
```

#### The fixed lines (`say`)

Words in curly brackets are filled in by the program. **Keep them exactly as written.**

| Line | When it is said | Filled in for you |
|---|---|---|
| `dot`, `runs`, `wide`, `no_ball` | Every ball of that kind. Each is a **list**: give several lines, and they are used in turn, so the commentary doesn't repeat itself. | `{batter}`, `{bowler}`, and `{runs}` (the runs off the ball, in words) |
| `four`, `six`, `wicket`, `win` | A big moment, when Evon isn't used or its line fails the checks. Also lists. | the same, plus `{how}` for `wicket` |
| `how_out` | How the batter was out, put into `{how}`. One line for each way of getting out the feed uses. | `{fielder}` |
| `score` | The scorer's update. | `{batting_team}`, `{runs}` and `{wickets}` (the score, in words) |
| `chase` | After the score, while the match is on. Also the first thing the scorer says. | `{balls}` (balls left, with the word for ball) and `{need}` |
| `ball`, `balls` | The word for one ball, and for several, put into `{balls}`. | nothing |
| `won`, `lost`, `tie` | After the score, at the end. | `{batting_team}`, `{bowling_team}`, `{wickets_left}`, `{margin}` (runs the bowling team won by) |

#### Example: one fixed line, explained

The left side is exactly what's in [match.json](match.json). The right side (after `->`) is an explanation and is **not** part of the file.

```text
"runs": [                                            -> the lines for a ball with 1, 2, 3 or 5 runs
  "गेंद गैप में, {batter} के बल्ले से {runs} रन।",       -> first time: "... समीर ख़ान के बल्ले से एक रन।"
  "तेज़ दौड़, {batter} के खाते में {runs} रन।"          -> second time; then back to the first
],                                                   -> comma: more lines follow
```

#### Write the ball-by-ball feed

[balls.json](balls.json) is a list with one entry per ball, in the order they were bowled:

| Field | What it means | Rules |
|---|---|---|
| `id` | The ball, like `"19.4"`. | **Needed.** Every entry needs a different one. A wide or no-ball is bowled again, so give it its own id, like `"19.4wd"`. |
| `bowler`, `batter` | Who bowled and who faced. | **Needed.** Exactly as written in `players`. |
| `runs` | All the runs from this ball, extras included. | **Needed.** A whole number from 0 to 7. A four is `4`, a six is `6`. |
| `extra` | `"wide"` or `"no_ball"`. | Optional. Leave it out for a normal ball. A wide or no-ball doesn't count as one of the balls in the over. |
| `out` | How the batter was out: `{"how": "caught", "fielder": "Rahul Mishra"}`. | Optional. `how` must be one of the `how_out` lines. `fielder` is needed when that line uses `{fielder}`. |

```json
[
  {"id": "19.1", "bowler": "Arjun Rathore", "batter": "Sameer Khan", "runs": 0},
  {"id": "19.4wd", "bowler": "Arjun Rathore", "batter": "Vikas Joshi", "runs": 1, "extra": "wide"},
  {"id": "19.4", "bowler": "Arjun Rathore", "batter": "Vikas Joshi", "runs": 0, "out": {"how": "caught", "fielder": "Rahul Mishra"}}
]
```

**Keep the punctuation exactly like the example:** quotes around every piece of text, a comma between items, and no comma after the last item in a list. If you break this, the program stops with a message like `Expecting ',' delimiter: line 12 column 5`, which tells you the line to look at.

The program plays the whole feed through the score before it starts. If the feed goes on after the match is won or lost, it stops and tells you, before anything is paid for.

#### Check your match for free

With your files saved as `my_match.json` and `my_balls.json` in this folder:

**Windows:**

```powershell
python dry_run.py commentate_match.py --match my_match.json --balls my_balls.json --no-llm --out out/test_mine
```

**Mac:**

```bash
python3 dry_run.py commentate_match.py --match my_match.json --balls my_balls.json --no-llm --out out/test_mine
```

This checks every voice, player, line, tag and ball, and plays the score through, without sending anything. Big moments use your fixed lines. The sample's saved Evon lines are only used for the sample match, because they name the sample's players. To replay the lines Evon wrote for your own match, add `--replay` and the `evon_lines.json` from that run.

#### Run your own match

**Windows:**

```powershell
python commentate_match.py --match my_match.json --balls my_balls.json --out out/my_match
```

**Mac:**

```bash
python3 commentate_match.py --match my_match.json --balls my_balls.json --out out/my_match
```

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

You can listen to the voices in the Gnani docs at [docs.gnani.ai](https://docs.gnani.ai). Pick two voices that are easy to tell apart, so listeners know when the score is coming.

### Add feelings with Timbre 3 audio tags

Evon starts each big-moment line with a tag from `evon_tags`, like `<shouting> आउट!`, and you can put tags in your fixed lines too, like `<sigh> {batter} का बल्ला चूका, डॉट बॉल।`. The effect lasts until the next tag or the end of the line.

**Only these 13 tags work:**

| Kind | Tags |
|---|---|
| Laughter | `<giggle>` `<laugh>` |
| Breath | `<sigh>` `<exhales>` `<sniffles>` `<yawns>` `<coughs>` `<clears throat>` |
| Voice | `<whispers>` `<shouting>` `<excited>` |
| Pace | `<slow>` |
| Silence | `<pauses>` (about half a second) |

If you make a typo like `<sighs>`, the program stops and tells you **before anything is charged**. Tags count as characters you pay for, angle brackets included.

### Evon tips for live commentary

- **Send only the big moments to Evon.** A dot ball or a single doesn't need fresh words, and a fixed line is ready in about half a second. Evon adds about 2 seconds and a few paise to each ball it writes.
- **Keep the score out of Evon's hands.** Evon says "चार" for a four even when told to say no numbers, which is why the number check exists. The scorer's fixed lines say every number.
- **Ask for words, not characters.** Evon can't count characters, and lines come back over a character limit. The program asks for about one word per 9 characters of `max_line_chars`, and still checks the characters.
- **Make the fact lists match how commentators talk.** A wicket line can say "कैच" or "पवेलियन" without "आउट". If too many lines fall back to the fixed ones, look at the `note` lines and add the missing words to `facts`.
- **Give it the last few lines.** Evon gets the three lines said before, so it doesn't open every big moment with the same phrase.
- **Have fixed lines that are good on their own.** When Evon is busy, slow or fails a check, the fixed line plays and the match carries on.

## Use it in your app

This part is for the developer who connects the program to a live scoring app.

- Your server receives each ball from the scoring app (a webhook or a WebSocket message) and calls `on_ball()`. It returns the clips to play, in order, usually in under 3 seconds:

  ```python
  from pathlib import Path

  from commentate_match import Commentator, connect_evon, load_match

  caster = Commentator(load_match(Path("match.json")), Path("out/live"), llm=connect_evon())  # llm=None: fixed lines only
  for clip in caster.opening():
      publish(clip)                    # your code: send the clip to listeners
  for ball in scoring_feed():          # your code: yields each ball as it is bowled
      for clip in caster.on_ball(ball)["clips"]:
          publish(clip)                # clip["file"] is relative to out/live, like "clips/05_19.4.wav"
  ```

- Check each ball as it arrives the way `load_balls()` does, so a typo from the scorer's tablet can't stop the match. Skip a bad ball rather than stopping.
- Keep one `Commentator` per match. It holds the score, so if your server restarts, set `start` in the match file to the current score first.

### Call the Gnani Timbre 3 API from Python

Each clip is one request to the Timbre 3 text-to-speech REST API, which answers with the finished audio. This is the request the program sends for a commentator line (the `timbre-client` block adds retries and fixes the WAV header):

```python
import os

import requests

response = requests.post(
    "https://api.vachana.ai/api/v1/tts/inference",
    headers={"X-API-Key-ID": os.environ["GNANI_API_KEY"], "Content-Type": "application/json"},
    json={
        "text": "<excited> समीर ख़ान का शानदार चौका!",
        "model": "timbre-v3.0",
        "voice": "Harshad",
        "language": "hi-IN",
        "audio_config": {"sample_rate": 24000, "encoding": "linear_pcm", "num_channels": 1,
                         "sample_width": 2, "container": "wav"},
    },
    timeout=60,
)
response.raise_for_status()
open("four.wav", "wb").write(response.content)  # 16-bit mono WAV, 24 kHz
```

## If something goes wrong

The program checks your files before it sends anything, so most mistakes cost nothing. Find the message you see:

| You see | What it means | How to fix it |
|---|---|---|
| `running scripts is disabled on this system` (Windows) | Windows blocks the activate command by default. | Run `Set-ExecutionPolicy -Scope Process Bypass` (if it asks, type `Y` and press **Enter**), then run `.venv\Scripts\activate` again. This only affects the window you have open. |
| `python is not recognized` or the Microsoft Store opens (Windows) | Python isn't installed, or "Add python.exe to PATH" wasn't ticked. | Run the Python installer again, choose **Modify**, and tick **Add Python to environment variables**. Then close and reopen the terminal. |
| `command not found: python` (Mac) | A Mac calls it `python3`. | Use the **Mac** boxes in this guide, which all say `python3`. |
| `No module named 'dotenv'`, `No module named 'requests'` or `No module named 'openai'` | The add-ons aren't installed, or `(.venv)` isn't active. | Run [Step 1b](#step-1-make-a-private-python-space), then [Step 2](#step-2-install-the-add-ons) again. |
| `Error: Set GNANI_API_KEY in your environment or in a .env file.` | The program can't find your key. | Check there is a file named exactly `.env` (not `.env.txt`) in this folder, with your key in it. See [Step 3](#step-3-add-your-api-key). |
| `Error: GNANI_API_KEY should start with vach_...` | The key was pasted with extra characters. | Open `.env` and make sure the line is `GNANI_API_KEY=vach_...` with no quotes or spaces. |
| `Timbre API returned 401` or `403` | The key is wrong or has expired. | Copy a fresh key from [app.gnani.ai](https://app.gnani.ai). |
| `Error: Set LLM_BASE_URL, LLM_MODEL in your .env file, or pass --no-llm.` | The two Evon lines are missing from `.env`. | Copy them from [.env.example](.env.example) into `.env`: `LLM_BASE_URL=https://api.vachana.ai/v1` and `LLM_MODEL=evon-v3.5`. |
| `Error: Evon returned 403. Your key needs LLM access.` | Your Gnani key can't use Evon yet. | Ask Gnani to turn on LLM access for your key at [app.gnani.ai](https://app.gnani.ai), or use `--no-llm` ([Step 7](#step-7-optional-run-it-without-evon)). |
| `Error: Evon returned 403. The key is wrong or no longer active. ...` (or `401`) | The key was mistyped, deleted or switched off. | Copy a fresh key from [app.gnani.ai](https://app.gnani.ai) into `.env`. |
| `note: Evon busy: RateLimitError, so the fixed line was used` | Evon was busy or slow on that ball. The match carried on with the fixed line. Nothing to fix. | If it happens on many balls, wait a minute, or send fewer kinds of ball to Evon (`evon_for`). |
| `note: Evon's line failed a check: ..., so the fixed line was used` | Evon's line broke a rule twice, for the reason given. The fixed line was spoken. | Nothing, for one ball. If the same reason keeps coming up, see [Evon tips for live commentary](#evon-tips-for-live-commentary). |
| `note: Evon's line failed a check: the answer was not one JSON object, so the fixed line was used` | Evon's reply twice wasn't in the form the program asked for. | Nothing. The match carries on with the fixed line. |
| `Error: Set LLM_API_KEY in your .env file to your key for ...` | `LLM_BASE_URL` points at another AI provider, and your Gnani key is never sent there. | Put that provider's key in `LLM_API_KEY`, or set `LLM_BASE_URL` back to `https://api.vachana.ai/v1`. |
| `Error from the LLM (Evon or the model in LLM_BASE_URL): ...` | Evon, or the AI service in `LLM_BASE_URL`, refused the request. The rest of the line says why. | Check `GNANI_API_KEY`, or `LLM_API_KEY` and `LLM_BASE_URL`, in `.env`. Or use `--no-llm` ([Step 7](#step-7-optional-run-it-without-evon)). |
| `note: the saved line doesn't fit this ball: ...` | With `--no-llm`, a saved Evon line names another player or says something that didn't happen on this ball. The fixed line was spoken. | Nothing, or use the `evon_lines.json` from a run of this same match. |
| `Error: Missing field 'X' in an input file. Check that file for a missing or misspelled name.` | A field a ball needs (`id`, `bowler`, `batter`, `runs`, or `how` in `out`) is missing, or a fixed line has a word in curly brackets the program doesn't know, such as `{Batter}` instead of `{batter}`. | Compare your file with [Write the ball-by-ball feed](#write-the-ball-by-ball-feed) or [The fixed lines](#the-fixed-lines-say). |
| `Error: match.json needs a 'target' field.` | A setting is missing from [match.json](match.json). | Add the field it names. See [The settings at the top](#the-settings-at-the-top). |
| `Error: match.json needs a voice for the scorer in "voices".` | One of the two voices is missing. | Add both `commentator` and `scorer` under `voices`. |
| `Error: 'Harshed' (commentator) is not a voice this cookbook uses. Choose one of: ...` | A voice name is misspelled. | Use a name from [the 13 voices](#the-13-voices), exactly as written. |
| `Error: "start" > "runs" in match.json must be a whole number, 0 or more.` (or `wickets`, `balls`) | The starting score has a missing or wrong value. | Use whole numbers without quotes, like `"runs": 150`. |
| `Error: "start" in match.json is already the end of the match. ...` | The starting score has already reached the target, 10 wickets or the last ball. | Check `start`, `target` and `overs`. |
| `Error: "evon_for" in match.json has [...]. ...` | A kind of ball in `evon_for` is misspelled. | Use only `dot`, `runs`, `wide`, `no_ball`, `four`, `six`, `wicket`, `win`. |
| `Error: "evon_tags" in match.json must list tags from: ...` | `evon_tags` is empty or has a tag that doesn't exist. | Use only [the 13 tags](#add-feelings-with-timbre-3-audio-tags), without angle brackets. |
| `Error: "facts" in match.json needs a "four" list of words, like ["..."].` | One of the five `facts` lists is missing or empty. | See [The checks for Evon](#the-checks-for-evon-facts). |
| `Error: match.json needs at least one "dot" line in "say", as a list: ["..."].` | A list of fixed lines is missing, empty, or written as plain text instead of a list. | Put the line in square brackets: `"dot": ["..."]`. |
| `Error: match.json has no 'score' line in "say".` | One of the single fixed lines is missing. | Add it under `say`. See [The fixed lines](#the-fixed-lines-say). |
| `Error: match.json needs "how_out" in "say", like {"caught": "...", "bowled": "..."}.` | The ways of getting out are missing or empty. | Add `how_out`, as in the sample. |
| `Error: Player 'X' in match.json needs a spoken name, like "X": "...".` | A player has an empty spoken name. | Write how the name should be spoken, in the commentary's script. |
| `Error: balls.json must be a list of deliveries: ...` | The feed isn't a list, or is empty. | Start the file with `[` and end it with `]`, as in [Write the ball-by-ball feed](#write-the-ball-by-ball-feed). |
| `Error: Ball ids in balls.json must be unique: 19.4 is used twice.` | Two balls have the same `id`, often a wide and the ball bowled again. | Give the wide its own id, like `19.4wd`. |
| `Error: Ball 19.1: 'Arjun Rathor' is not in "players" in the match file. ...` | A name in the feed isn't in `players`, or is spelled differently. | Add the player to `players`, spelled exactly as in the feed. |
| `Error: Ball 20.1: "runs" must be a whole number from 0 to 7.` | `runs` is not a whole number (for example it has quotes around it, or a decimal point), is below 0, or is more than 7. A ball with no `runs` at all gives the `Missing field 'runs'` message above. | Write it like `"runs": 6`. |
| `Error: Ball 19.4: "extra" must be "wide" or "no_ball", or left out.` | `extra` has another value. | Use `"wide"` or `"no_ball"`, or remove it. Byes and leg byes go in `runs` with no `extra`. |
| `Error: Ball 19.4: a wide is worth at least 1 run. ...` | A wide or no-ball has `"runs": 0`. | Put the total runs from the ball, at least 1. |
| `Error: Ball 19.4: out "catch" has no line in "how_out". Use one of: ...` | The way of getting out isn't one of the `how_out` lines. | Use one of the names listed, or add a line for it to `how_out`. |
| `Error: Ball 19.4: out "caught" needs a "fielder" who is in "players".` | A catch (or any `how_out` line with `{fielder}`) has no fielder, or the fielder isn't in `players`. | Add `"fielder": "..."`, spelled as in `players`. |
| `Error: balls.json has deliveries after the match ended at ball 20.5. Remove them.` | The feed goes on after the result. | Remove the balls after the one named, or check `target` and `start`. |
| `Error: File not found: ...` | A file named in the command isn't there. | Check the file name and that it is in this folder. |
| `Error: Expecting ',' delimiter: line 9 column 3 ...` (or another `Expecting ...` message) | [match.json](match.json) or [balls.json](balls.json) has a punctuation mistake near that line: a missing comma or quote, or an extra comma after the last item. | Compare that line with the examples in [Write your own match](#write-your-own-match). |
| `Error: Unknown audio tag(s) [...]` | A tag in a fixed line, or in a saved Evon line, is misspelled or not supported. | Use only the [13 tags](#add-feelings-with-timbre-3-audio-tags). |
| `Error: clips/05_19.4.wav is not 24000 Hz 16-bit mono. Delete out and run again.` | A clip came back in a different format from the one the program asked for (`RATE`, 24 kHz by default), so the clips can't be joined. The clips were already charged. | Run again with a new `--out` folder. If you changed `RATE`, set it back to `24000` or `16000`. |
| `Retrying (1 of 3): the API sent back empty audio` | A temporary hiccup at Gnani's end. | Nothing. The program tries again by itself. |
| `.env.txt` instead of `.env` (Windows) | Notepad added `.txt` when saving. | Run `ren .env.txt .env` in the terminal. |
| Names or lines sound wrong, or are read like English | A spoken name or fixed line is typed in English letters, or `language` doesn't match it. | Write Hindi in Hindi script and check `language` in [match.json](match.json). See [Which languages does this work with?](#which-languages-does-this-work-with) |

## How it works, in one picture

```mermaid
flowchart LR
  F[ball from<br/>the feed] --> S[score kept<br/>by the program]
  S --> K{big moment?}
  K -- no --> X[fixed line<br/>from match.json]
  K -- yes --> E[Evon writes<br/>one tagged line]
  E --> C{checks pass?}
  C -- no, twice --> X
  C -- yes --> T[Timbre 3<br/>commentator voice]
  X --> T
  S --> W{wicket, end of over<br/>or result?}
  W -- yes --> N[score in<br/>number words]
  N --> V[Timbre 3<br/>scorer voice]
  T --> O[clips, commentary.wav,<br/>commentary.json]
  V --> O
```

Reading it left to right:

1. **Ball from the feed**: one entry from [balls.json](balls.json), or from your scoring app.
2. **Score kept by the program**: runs, balls and wickets are added up, so every number is exact.
3. **Big moment?** A four, a six, a wicket or the winning ball goes to Evon; anything else gets a fixed line from [match.json](match.json).
4. **Checks pass?** Evon's line must name the batter, use the right word for what happened (चौका, छक्का, आउट, जीत), not say "out" when nobody is out, not call a four a six, not say anyone has won or lost before the winning ball ("दिल जीत लिया", won hearts, is fine), and say no numbers. It gets one second chance, then the fixed line is used.
5. **Timbre 3 commentator voice** speaks the line.
6. **Wicket, end of over or result?** Only then does the **scorer voice** read the score in number words.
7. **Clips, commentary.wav, commentary.json** are saved in the `out` folder.

## For developers: how the code works

Everything is in one file, [commentate_match.py](commentate_match.py). Two things you will most likely change are not in the code:

- **Voices, languages, player names and every fixed line are in [match.json](match.json)**, not in the script. Changing the commentator is one line (`"voices": {"commentator": "Avinash", ...}`).
- **The feed format is read in `load_balls()`.** It turns the file into a list of `{id, bowler, batter, runs, extra?, out?}` dicts and checks them. To read a CSV or your scoring app's own JSON, change the first line of `load_balls()` to build that same list; everything after it stays the same.

The main pieces:

| Part of the file | What it does |
|---|---|
| `timbre-client` block (top) | A small client for the Timbre 3 REST API, shared by every cookbook. It retries empty audio and fixes the WAV header. The same block is used in the other Timbre cookbooks, so if you change it, change it there too. |
| [dry_run.py](dry_run.py) (separate file) | Swaps `requests.post` for a fake that returns a beep as long as the text. Runs `commentate_match.py` unchanged, logs every request to `out/dry_run_requests.json` and prints the billable character count. Evon is not faked, so use `--no-llm`. |
| `ALLOWED_TAGS`, `check_tags()`, `check_voice()` | The 13 supported tags and the 13 voices, checked before any paid request. |
| `NUMBERS`, `say_number()` | Hindi number words for 0 to 999, used for every number that is spoken. |
| `load_match()`, `load_balls()`, `check_feed()` | Read and check both files, fill every fixed line with dummy values to catch unknown `{fields}`, and play the feed through `Score` to catch balls after the result. |
| `Score`, `kind_of()` | The chase state, and the kind of each ball: `dot`, `runs`, `wide`, `no_ball`, `four`, `six`, `wicket` or `win`. |
| `SYSTEM`, `ask_evon()`, `check_line()`, `evon_line()` | Ask Evon for one JSON line, check it, ask once more with what to fix, and raise `EvonSkipped` when it can't be used. |
| `number_key()`, `number_words()`, `says()` | Match number words however they are spelled (पाँच/पांच, पंद्रह/पन्द्रह), and find a fact word at the start of a word. |
| `connect_evon()`, `load_replay()` | The Evon client from `.env`, or the saved lines for `--no-llm`. |
| `Commentator` | `on_ball()` updates the score, gets the line from `line_for()` (fixed, saved or Evon, with `evon_info()` building what Evon is told), speaks it, adds the scorer's update, and times it. `fields()` builds the `{batter}`, `{runs}`, `{need}`… values for the fixed lines from the score. |
| `join_clips()`, `print_entry()`, `main()` | Join the clips into `commentary.wav`, print one line per clip, write the log, and the command-line options. |

### Settings in the code

These are constants near the top of [commentate_match.py](commentate_match.py), not in match.json:

| Constant | Default | What it controls |
|---|---|---|
| `RATE` | `24000` | Sample rate of every clip and of `commentary.wav`. Use `16000` for smaller files. |
| `TRIES` (in the `timbre-client` block) | `4` | Timbre requests per clip when the API sends empty audio, a 429 or a 5xx. It waits 2, 4, then 6 seconds between tries, so a bad moment can delay one ball by up to 12 s. |
| `BALLS_PER_OVER`, `MAX_WICKETS`, `MAX_RUNS` | `6`, `10`, `7` | The cricket rules the score follows: balls in an over (end-of-over update), wickets that end the innings, and the most `runs` one delivery may carry. Change them for another format. |
| `CLIP_GAP`, `BALL_GAP` | `0.5`, `1.0` | Seconds of silence in `commentary.wav` between a ball and its score update, and between balls. |
| `EVON_TRIES`, `CHECK_TRIES` | `2`, `2` | Requests per Evon call when it is busy, and lines Evon may write per ball before a failed check means the fixed line. |
| `EVON_TIMEOUT`, `EVON_GAP` | `8.0`, `1.1` | Seconds before an Evon request is given up, and the minimum seconds between requests (about 1 a second per key). |
| `CHARS_PER_WORD` | `9` | Evon is asked for `max_line_chars // 9` words. |

Two timing settings are per match, in [match.json](match.json): `max_line_chars` (140, the longest Evon line accepted) and `ball_gap_seconds` (30, the time between balls; a ball whose latency plus clip length is longer goes in `too_slow`). Evon's `temperature` (0.7) is in `ask_evon()`.

Evon's settings come from `.env`: `LLM_BASE_URL` and `LLM_MODEL` (needed unless `--no-llm`), `LLM_API_KEY` (only for a non-Gnani endpoint; Gnani's endpoint uses `GNANI_API_KEY`), and `LLM_REASONING_EFFORT` (`none` by default; leave it empty for LLMs that reject the option).

### The match and the feed

`match.json` holds everything specific to a match and a language: voices, team and player names as spoken, the fixed lines in lists, `how_out` phrases, and the `facts` words for the checks. `balls.json` is a list of deliveries with `id`, `bowler`, `batter`, `runs`, and optional `extra` and `out`. Feed names map to spoken names through `players`, so the scoring app's English names never reach Timbre. Before any request, `check_feed()` runs the whole feed through `Score`, so a feed that runs past the result costs nothing.

### Big moments go to Evon, ordinary balls don't

`kind_of()` decides the kind, and `line_for()` sends only kinds in `evon_for` to Evon:

```python
if kind not in self.match["evon_for"]:
    return self.fixed(kind, ball), "fixed", ""
if bid in self.replay:  # a saved line must fit this ball: ids such as 19.4 come up in every match
    problem = check_line(self.replay[bid], self.evon_info(ball, kind, before, result), self.match, [])
    if problem:
        return self.fixed(kind, ball), "fixed", f"the saved line doesn't fit this ball: {problem}"
    return self.replay[bid], "saved", ""
if self.llm is None:
    return self.fixed(kind, ball), "fixed", ""
try:
    text = evon_line(self.llm, self.usage, self.match, self.evon_info(ball, kind, before, result),
                     self.previous[-3:])
except EvonSkipped as skipped:
    return self.fixed(kind, ball), "fixed", str(skipped)
```

Evon gets the spoken names, `what_happened`, the situation before and after (with numbers, for context only), `batter_out`, `match_won`, and `must_say`, the fact kinds the line has to state. It runs with `temperature` 0.7, so lines vary, `reasoning_effort` none, `response_format` json_object and an 8-second timeout. `EVON_TRIES` is 2 with a 1-second wait, not the usual 4 with backoff: by the time a fourth try would finish, the next ball is in. `CHECK_TRIES` is separate: a line that fails a check is sent back once with what to fix.

### Check Evon's line before it is spoken

```python
if not ball_info["batter_out"]:
    wrong = [w for w in facts["out_words"] if w in plain]
    if wrong:
        return f"nobody is out on this ball, so don't say {', '.join(wrong)}"
for kind in ball_info["must_say"]:
    if not any(w in plain for w in facts[kind]):
        return f"say that it is a {kind}, using one of: {', '.join(facts[kind])}"
```

- **Facts.** Without the `out_words` check, Evon can call a six with "समीर ख़ान को आउट किया, छक्का जड़ा" (Sameer is out, hit a six). A winning four must say both जीत and चौका.
- **No numbers.** Digits (ASCII and Devanagari) and Hindi number words 2 to 99 plus सौ are rejected. एक is allowed, because it also means "a".
- **Tags.** At least one, all from `evon_tags`. Evon's tags are kept, unlike most cookbooks, because choosing the emotion is its job here.
- **Script.** No Latin letters outside tags; the batter's full or first spoken name must appear; the line must not repeat a recent one.
- **Length.** The prompt asks for words (`max_line_chars // CHARS_PER_WORD`), because Evon overshoots a character limit; the check is still on characters.
- **Not checked:** opinions about the situation (see the 20.1 line in [Step 5](#step-5-run-the-sample-match-for-real)).

### Scores by rule

```python
def say_number(n: int, language: str) -> str:
    """159 -> 'एक सौ उनसठ'. Languages without a word table keep digits, which Timbre reads itself."""
```

The scorer speaks after a wicket, after the last legal ball of an over (`BALLS_PER_OVER`) and at the result: `score` plus `chase`, or `score` plus `won`/`lost`/`tie`. `{balls}` takes `ball` or `balls` so it reads "एक गेंद में" and "छह गेंदों में".

### Latency

`on_ball()` times from the ball arriving to the last clip being written. A ball with a fixed line took 0.5 to 0.8 s (1.6 to 1.7 s with a scorer update); an Evon line plus Timbre took 1.4 to 2.5 s; a big moment where Evon failed twice and the fixed line played took about 2.2 s. A ball is listed in `too_slow` when latency plus clip length exceeds `ball_gap_seconds`. For lower latency, stream the audio as it is made (the Low-latency narration server cookbook shows Timbre over SSE).

The outputs are listed in [Step 6](#step-6-listen-to-your-result). Clips are mono WAV at `RATE` (24 kHz by default); `commentary.wav` puts `CLIP_GAP` before a score update and `BALL_GAP` between balls.

### Command-line options

| Option | Default | Meaning |
|---|---|---|
| `--match` | `match.json` | Teams, voices, players, fixed lines and checks |
| `--balls` | `balls.json` | The ball-by-ball feed |
| `--out` | `out` | Where to save the clips and the log |
| `--llm` / `--no-llm` | `--llm` | `--no-llm` replays `--replay` (and fixed lines for any other big moment) instead of asking Evon (free) |
| `--replay` | `sample_evon_lines.json` for the sample match, none for your own | The saved Evon lines used by `--no-llm`. A saved line that doesn't fit its ball is replaced by the fixed line. A missing file means fixed lines only |

Defaults are found next to the script, so it runs from any folder.

## Before it airs

- **Listen to the first matches.** Evon's lines are checked for the key facts, but it can still add a wrong opinion about the match situation. Keep a producer listening at first, and add words to `facts` > `out_words` (or turn Evon off with `--no-llm`) if the same mistake keeps coming up.
- **Check the feed, not just the voice.** The commentary is only as right as the scorer's tablet. A wrong `runs` value is spoken as fact.
- **Label it as automated commentary** in your app, and give real names only to players and teams who have agreed to be streamed. The sample players and teams are made up, and the voices are Timbre 3 voices, not real commentators.

## Cost of Gnani Timbre 3 and Evon

You pay for two things in each match:

- **Evon: one request per big moment, sometimes two.** The sample sent 4 big moments and used 5 requests and 2,802 tokens (tokens are the small pieces of text an AI model is billed by), because one moment needed a second try. That is about 560 tokens a request.
- **Timbre 3: every line spoken.** 976 billable characters for the sample's 12 deliveries (11 legal balls and one wide), the opening line and 3 score updates, about 60 characters per clip. A full 20-over innings is about 125 balls and 25 score updates, so about 9,000 characters (about ₹16).

The rates:

| Service | What it does here | Price |
|---|---|---|
| Timbre 3 (`timbre-v3.0`) | The commentator's and scorer's voices | ₹18 per 10,000 characters (₹1.80 per 1,000) |
| Evon (`evon-v3.5`) | Lines for fours, sixes, wickets and the winning ball | Per 1 million tokens: ₹14 input, ₹55 output, ₹4 cached input |

At these rates, the sample is about ₹1.90: ₹1.76 Timbre and under ₹0.16 Evon.

[Step 4](#step-4-test-it-for-free) tells you the characters before you spend anything. Without `--no-llm`, a test run calls Evon for real, and Evon is billed.

Rates are from [app.gnani.ai](https://app.gnani.ai) as of 25 Nov 2026 and can change, so check there before you plan a budget.

> **Last tested:** 2 Dec 2026 with `evon-v3.5` and `timbre-v3.0`, Python 3.14. The players, teams and match are made up.

## Next steps

Other Gnani cookbooks that build on this one:

- **Low-latency narration server**, to stream each line as it is spoken instead of waiting for the whole clip
- **Hourly news bulletin**, another Evon-written script read by more than one voice
- **Railway and bus station announcements**, for fixed-rule numbers and the same announcement in several languages

## FAQ

- **Can AI do live cricket commentary in Hindi?** Yes. Gnani's Evon writes the lines for fours, sixes, wickets and the win, and Gnani Timbre 3 text-to-speech speaks every ball, usually within 3 seconds of the ball arriving.
- **Do I need to know how to code?** No. You copy and paste the commands in Steps 1 to 5, and write your match and its ball-by-ball feed in two settings files.
- **How much does it cost?** The sample's two overs cost about ₹1.90: Gnani Timbre 3 charges ₹18 per 10,000 characters, and Evon under ₹0.16. A full 20-over innings is about 9,000 characters, about ₹16 for the voice plus a few paise per Evon line.
- **Can the AI say the wrong score?** The score is always said by the scorer voice from fixed Hindi number words, never by the AI. An Evon line with a digit or a Hindi number word in it is rejected. For other languages, add the number words to `NUMBERS` first; until then only digits are caught.
- **Which Timbre 3 voices are female?** Shivani, Lakshmi, Kalpana, Chetana, Vasudha, Riyaa and Tarika. The sample's scorer is Shivani; the commentator is Harshad, a male voice.
- **Which languages work?** Hindi in Hindi script is tested. Other Indian languages that Timbre 3 speaks, like Marathi or Tamil, should work but are not tested; see [Which languages does this work with?](#which-languages-does-this-work-with)
- **How do I call the Timbre 3 API from my own code?** See [Call the Gnani Timbre 3 API from Python](#call-the-gnani-timbre-3-api-from-python).
- **Is there a free way to try it?** Yes. [Step 4](#step-4-test-it-for-free) runs the whole sample against a pretend service, and nothing is charged.

<details>
<summary><strong>Full script</strong> (the whole of commentate_match.py, for reading on the web)</summary>

```python commentate_match.py
"""Turn a ball-by-ball cricket feed into spoken Hindi commentary, with Evon for the big moments and Timbre 3 for the voice.

Run the sample (the last two overs of a T20 final):
    python3 commentate_match.py

Your own match:
    python3 commentate_match.py --match my_match.json --balls my_balls.json --out out/my_match

Add --no-llm to skip Evon: the lines saved in sample_evon_lines.json are replayed, and
any other big moment gets the fixed line from match.json.

The voices, player names and fixed lines are in match.json. To read another feed format
(a CSV, your scoring app's webhook), change load_balls().
"""

from __future__ import annotations

import argparse
import json
import os
import re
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

RATE = 24000  # Hz, for every clip and commentary.wav: clear on a phone speaker, small enough to stream (16000 is smaller)
AUDIO = AudioConfig(sample_rate=RATE)

# Cricket rules the score follows. T20 and one-day matches share them; change them for other formats.
BALLS_PER_OVER = 6
MAX_WICKETS = 10  # the innings ends at this many wickets
MAX_RUNS = 7  # most runs one delivery can be worth in the feed (a no-ball hit for six)

# Gaps in commentary.wav, in seconds.
CLIP_GAP = 0.5  # between a ball's line and the scorer's update
BALL_GAP = 1.0  # between one ball and the next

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
# Numbers are said by fixed rules, never by Evon, so the score is always exact.
# ---------------------------------------------------------------------------
NUMBERS = {
    "hi-IN": {
        "words": [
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
        ],
        "hundred": "सौ",
    },
}


def say_number(n: int, language: str) -> str:
    """159 -> 'एक सौ उनसठ'. Languages without a word table keep digits, which Timbre reads itself."""
    nums = NUMBERS.get(language)
    if nums is None or not 0 <= n <= 999:
        return str(n)
    words = nums["words"]
    hundreds, rest = divmod(n, 100)
    parts = [words[hundreds], nums["hundred"]] if hundreds else []
    if rest or not parts:
        parts.append(words[rest])
    return " ".join(parts)


# ---------------------------------------------------------------------------
# The match file and the ball feed, checked before anything is paid for
# ---------------------------------------------------------------------------
KINDS = ("dot", "runs", "wide", "no_ball", "four", "six", "wicket", "win")
EXTRAS = ("wide", "no_ball")
SAY_LISTS = KINDS
SAY_LINES = ("score", "chase", "ball", "balls", "won", "lost", "tie")
FACT_KEYS = ("four", "six", "wicket", "win", "out_words")
SAMPLE_FIELDS = {"batter": "X", "bowler": "X", "fielder": "X", "how": "X", "runs": "X", "batting_team": "X",
                 "bowling_team": "X", "wickets": "X", "need": "X", "balls": "X", "wickets_left": "X", "margin": "X"}


def load_match(path: Path) -> dict:
    match = json.loads(path.read_text(encoding="utf-8"))
    for key in ("language", "voices", "batting_team", "bowling_team", "overs", "target", "start",
                "ball_gap_seconds", "max_line_chars", "evon_for", "evon_tags", "facts", "players", "say"):
        if key not in match:
            raise ValueError(f"{path.name} needs a '{key}' field.")
    for key in FACT_KEYS:
        words = match["facts"].get(key)
        if not isinstance(words, list) or not words or not all(isinstance(w, str) and w.strip() for w in words):
            raise ValueError(f"\"facts\" in {path.name} needs a \"{key}\" list of words, like [\"...\"].")
    for role in ("commentator", "scorer"):
        if role not in match["voices"]:
            raise ValueError(f"{path.name} needs a voice for the {role} in \"voices\".")
        check_voice(match["voices"][role], role)
    start = match["start"]
    for key in ("runs", "wickets", "balls"):
        if not isinstance(start.get(key), int) or start[key] < 0:
            raise ValueError(f"\"start\" > \"{key}\" in {path.name} must be a whole number, 0 or more.")
    if (start["wickets"] >= MAX_WICKETS or start["balls"] >= match["overs"] * BALLS_PER_OVER
            or start["runs"] >= match["target"]):
        raise ValueError(f"\"start\" in {path.name} is already the end of the match. Check runs, wickets and balls.")
    unknown = [k for k in match["evon_for"] if k not in KINDS]
    if unknown:
        raise ValueError(f"\"evon_for\" in {path.name} has {unknown}. Use any of: {', '.join(KINDS)}.")
    bad = [t for t in match["evon_tags"] if t not in ALLOWED_TAGS]
    if bad or not match["evon_tags"]:
        raise ValueError(f"\"evon_tags\" in {path.name} must list tags from: {', '.join(sorted(ALLOWED_TAGS))}.")
    say = match["say"]
    for kind in SAY_LISTS:
        if not isinstance(say.get(kind), list) or not say[kind] or not all(isinstance(s, str) and s.strip() for s in say[kind]):
            raise ValueError(f"{path.name} needs at least one \"{kind}\" line in \"say\", as a list: [\"...\"].")
    for key in SAY_LINES:
        if not isinstance(say.get(key), str) or not say[key].strip():
            raise ValueError(f"{path.name} has no '{key}' line in \"say\".")
    if not isinstance(say.get("how_out"), dict) or not say["how_out"]:
        raise ValueError(f"{path.name} needs \"how_out\" in \"say\", like {{\"caught\": \"...\", \"bowled\": \"...\"}}.")
    # Fill every line with dummy values now, so a misspelled {name} stops the run before it is paid for.
    for text in [*sum((say[k] for k in SAY_LISTS), []), *(say[k] for k in SAY_LINES), *say["how_out"].values()]:
        text.format(**SAMPLE_FIELDS)
        check_tags(text)
    for name, spoken in match["players"].items():
        if not isinstance(spoken, str) or not spoken.strip():
            raise ValueError(f"Player '{name}' in {path.name} needs a spoken name, like \"{name}\": \"...\".")
    return match


def load_balls(path: Path, match: dict) -> list[dict]:
    """The feed as a list of {id, bowler, batter, runs, extra?, out?}. Change the first line for another format."""
    balls = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(balls, list) or not balls:
        raise ValueError(f"{path.name} must be a list of deliveries: [{{\"id\": \"19.1\", ...}}, ...].")
    seen = set()
    for ball in balls:
        bid = str(ball["id"])
        if bid in seen:
            raise ValueError(f"Ball ids in {path.name} must be unique: {bid} is used twice.")
        seen.add(bid)
        for role in ("bowler", "batter"):
            if ball[role] not in match["players"]:
                raise ValueError(f"Ball {bid}: '{ball[role]}' is not in \"players\" in the match file. Add them with their spoken name.")
        runs = ball["runs"]
        if isinstance(runs, bool) or not isinstance(runs, int) or not 0 <= runs <= MAX_RUNS:
            raise ValueError(f"Ball {bid}: \"runs\" must be a whole number from 0 to {MAX_RUNS}.")
        if ball.get("extra") not in (None, *EXTRAS):
            raise ValueError(f"Ball {bid}: \"extra\" must be \"wide\" or \"no_ball\", or left out.")
        if ball.get("extra") and runs < 1:
            raise ValueError(f"Ball {bid}: a {ball['extra']} is worth at least 1 run. Put the total in \"runs\".")
        if "out" in ball:
            how = ball["out"]["how"]
            if how not in match["say"]["how_out"]:
                raise ValueError(f"Ball {bid}: out \"{how}\" has no line in \"how_out\". Use one of: "
                                 f"{', '.join(match['say']['how_out'])}.")
            fielder = ball["out"].get("fielder")
            if "{fielder}" in match["say"]["how_out"][how] and fielder not in match["players"]:
                raise ValueError(f"Ball {bid}: out \"{how}\" needs a \"fielder\" who is in \"players\".")
    return balls


class Score:
    """The chase, ball by ball. Every number the listener hears comes from here."""

    def __init__(self, match: dict):
        self.target, self.total_balls = match["target"], match["overs"] * BALLS_PER_OVER
        self.runs, self.wickets, self.balls = match["start"]["runs"], match["start"]["wickets"], match["start"]["balls"]

    @property
    def need(self) -> int:
        return self.target - self.runs

    @property
    def left(self) -> int:
        return self.total_balls - self.balls

    def add(self, ball: dict) -> None:
        self.runs += ball["runs"]
        if ball.get("extra") not in EXTRAS:
            self.balls += 1
        if "out" in ball:
            self.wickets += 1

    def result(self) -> str | None:
        if self.need <= 0:
            return "won"
        if self.wickets >= MAX_WICKETS or self.left <= 0:
            return "tie" if self.need == 1 else "lost"
        return None


def check_feed(balls: list[dict], match: dict, path: Path) -> None:
    """Play the whole feed through the score first, so a feed that runs past the result stops here, for free."""
    score = Score(match)
    for i, ball in enumerate(balls):
        score.add(ball)
        if score.result() and i < len(balls) - 1:
            raise ValueError(f"{path.name} has deliveries after the match ended at ball {ball['id']}. Remove them.")


def kind_of(ball: dict, won: bool) -> str:
    if won:
        return "win"
    if "out" in ball:
        return "wicket"
    if ball.get("extra"):
        return ball["extra"]
    return {0: "dot", 4: "four", 6: "six"}.get(ball["runs"], "runs")


# ---------------------------------------------------------------------------
# Evon: one short, tagged line for each big moment
# ---------------------------------------------------------------------------
LANGUAGE_NAMES = {"hi-IN": "Hindi", "mr-IN": "Marathi", "bn-IN": "Bengali", "ta-IN": "Tamil", "te-IN": "Telugu",
                  "kn-IN": "Kannada", "ml-IN": "Malayalam", "gu-IN": "Gujarati", "pa-IN": "Punjabi", "en-IN": "Indian English"}
SYSTEM = (
    "You are a lively {language} TV cricket commentator calling {match} live for a sports app. "
    "You get one delivery as JSON and the lines already said. Write ONE short spoken line about this delivery.\n"
    "Rules:\n"
    "- {language} only, in its own script. Write player and team names exactly as given.\n"
    "- One or two short sentences, at most {max_words} words in all (the app allows {max_chars} characters).\n"
    "- Start with exactly one audio tag from this list: {tags}. You may add <pauses> once inside the line.\n"
    "- Never say a number, a score or a count of runs or balls. A scorer reads the score straight after you.\n"
    "- Keep every fact from the JSON: who batted, who bowled, who took the catch, whether it was out, "
    "whether it was a four or a six, whether the match is won. You may describe the shot and the crowd in general words. "
    "Don't say who is ahead or how close the match is; the scorer does that.\n"
    "- Unless match_won is true, never say that anyone has won or lost.\n"
    "- If batter_out is false, nobody is out: never use the words for out, wicket or catch.\n"
    "- Mention the batter by name. Don't repeat words or phrases from the previous lines.\n"
    "- No English letters, quotes, emoji or markdown.\n"
    'Reply with one JSON object: {{"line": "..."}}'
)
EVON_TRIES = 2  # requests per Evon call when it is busy; a live match can't wait for more
CHECK_TRIES = 2  # lines Evon may write per ball before a failed check means the fixed line is spoken
EVON_TIMEOUT = 8.0  # seconds; a slower answer would arrive after the next ball
EVON_GAP = 1.1  # seconds between Evon requests: Evon allows about 1 request per second per key
CHARS_PER_WORD = 9  # Evon is asked for words, not characters: max_line_chars // 9 words
LAST_EVON = [0.0]  # when the last Evon call went out
LATIN_RE = re.compile(r"[A-Za-z]")
DIGIT_RE = re.compile(r"\d")  # 0-9 and the digits of every Indian script
# Counts that are not in the 0 to 99 table, and short spellings that number_key() leaves alone.
OTHER_COUNTS = {"hi-IN": "छः छे छ डेढ़ ढाई दर्जन सैकड़ा शतक अर्धशतक पचासा".split()}
# 'एक' also means 'a' ('एक शानदार शॉट'), so it is only a count right before something the scorer counts.
ONE_RE = {"hi-IN": re.compile(r"(?<![\u0900-\u097F])एक\s+(?:(?:ही\s+)?(?:रन|गेंद|बॉल|विकेट|ओवर)|और\s+रन)")}


class EvonSkipped(Exception):
    """Evon was busy, slow or unusable for this ball; the fixed line is spoken instead."""


def parse_json(text: str) -> dict:
    """Evon's JSON, even with a code fence or a lead-in line around it."""
    text = text.strip()
    try:
        return json.loads(text)
    except ValueError:
        found = re.search(r"\{.*\}", text, re.S)
        if not found:
            raise ValueError("the answer was not one JSON object") from None
        return json.loads(found.group(0))


def number_key(word: str) -> str:
    """One key for the spellings of a Hindi number: पाँच/पांच, पंद्रह/पन्द्रह, बाईस/बाइस, सत्ताईस/सताईस."""
    word = unicodedata.normalize("NFD", word).replace("\u093c", "")  # the dot in ढ़
    word = re.sub(r"न्(?=[क-ह])", "ं", word).replace("ँ", "ं")
    if len(word) < 4:  # too short to loosen: 'नो बॉल' must not count as नौ
        return word
    word = re.sub(r"([क-ह])्(?=\1)|ट्(?=ठ)|ठ्(?=ठ)", "", word).replace("ं", "")
    return word.translate(str.maketrans("ीूैौई", "िुेोइ"))


def number_words(language: str) -> set[str]:
    """Keys of the number words Evon must not say. 'एक' is checked apart, by ONE_RE."""
    nums = NUMBERS.get(language)
    words = [*nums["words"][2:], nums["hundred"], *OTHER_COUNTS.get(language, [])] if nums else []
    return {number_key(w) for w in words}


def says(text: str, words: list[str], whole: bool = False) -> list[str]:
    """Which of these words the text has, at the start of a word: 'जीत' is in 'जीतने' but not in 'अजीत'."""
    end = r"(?![\w\u0900-\u0DFF])" if whole else ""
    return [w for w in words if re.search(rf"(?<![\w\u0900-\u0DFF]){re.escape(w)}{end}", text)]


# "Won hearts", "didn't give up" and "close to a win" don't say who won the match.
NOT_A_RESULT_RE = {"hi-IN": re.compile(r"(?:दिल|दिलों|भरोसा|महफ़िल|महफिल)(?: को| भी)? जीत\S*|हार (?:नहीं|न|ना) मान\S*"
                                       r"|जीत (?:की|के) (?:ओर|तरफ़|तरफ|क़रीब|करीब|नज़दीक|नजदीक|उम्मीद|उम्मीदें|राह)")}


def check_line(line, ball_info: dict, match: dict, previous: list[str]) -> str:
    """Empty string if Evon's line can be spoken as is, else what is wrong with it."""
    if not isinstance(line, str) or not line.strip():
        return "line is empty"
    line = line.strip()
    if len(line) > match["max_line_chars"]:
        return (f"line is {len(line)} characters, over the {match['max_line_chars']} allowed: "
                f"say it in one sentence of at most {match['max_line_chars'] // CHARS_PER_WORD} words")
    tags = TAG_RE.findall(line)
    if not tags:
        return f"start the line with one tag from {match['evon_tags']}"
    bad = [t for t in tags if t not in match["evon_tags"]]
    if bad:
        return f"use only these tags: {match['evon_tags']} (not {bad})"
    plain = TAG_RE.sub(" ", line)
    if LATIN_RE.search(plain):
        return "use no English letters"
    if DIGIT_RE.search(plain):
        return "say no numbers"
    counts = number_words(match["language"])
    numbers = sorted({w for w in re.findall(r"[\wऀ-ॿ]+", plain) if number_key(w) in counts})
    one = ONE_RE[match["language"]].search(plain) if match["language"] in ONE_RE else None
    if one:
        numbers.append(one.group())
    if numbers:
        return f"say no numbers (you said {', '.join(numbers)})"
    if ball_info["batter"] not in plain and ball_info["batter"].split()[0] not in plain:
        return f"mention the batter {ball_info['batter']}"
    # The facts a listener must never hear wrong: out or not out, four or six, won or not.
    facts, must = match["facts"], ball_info["must_say"]
    for name in sorted([*match["players"].values(), match["batting_team"], match["bowling_team"]], key=len, reverse=True):
        for part in (name, name.split()[0]):  # a player called जीतेंद्र or a team called विजेता is not a result
            plain = re.sub(rf"(?<![\w\u0900-\u0DFF]){re.escape(part)}(?![\w\u0900-\u0DFF])", " ", plain)
    if match["language"] in NOT_A_RESULT_RE:
        plain = NOT_A_RESULT_RE[match["language"]].sub(" ", plain)
    if "win" not in must:
        wrong = says(plain, facts["win"]) + says(plain, facts.get("result_words", []), whole=True)
        if wrong:
            return f"this ball does not win the match, so say nothing about winning or losing (you said {', '.join(wrong)})"
    for kind, other in (("four", "six"), ("six", "four")):
        if kind in must and says(plain, facts[other]):
            return f"this ball is a {kind}, so don't say {', '.join(says(plain, facts[other]))}"
    if not ball_info["batter_out"]:
        wrong = [w for w in facts["out_words"] if w in plain]
        if wrong:
            return f"nobody is out on this ball, so don't say {', '.join(wrong)}"
    for kind in must:
        if not (says(plain, facts[kind]) if kind == "win" else any(w in plain for w in facts[kind])):  # also in रनआउट
            return f"say that it is a {kind}, using one of: {', '.join(facts[kind])}"
    if line in previous:
        return "say something new"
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
    """One Evon request. Busy or slow means skip this ball, because the next one is coming."""
    import openai

    for attempt in range(1, EVON_TRIES + 1):
        wait = LAST_EVON[0] + EVON_GAP - time.monotonic()
        if wait > 0:
            time.sleep(wait)
        LAST_EVON[0] = time.monotonic()
        try:
            response = llm.chat.completions.create(
                model=os.environ["LLM_MODEL"],
                temperature=0.7,  # commentary should not sound the same every time
                **thinking_off(),  # thinking first would add seconds to every big moment
                response_format={"type": "json_object"},  # without it Evon can close the JSON early
                messages=messages,
                timeout=EVON_TIMEOUT,
            )
            break
        except (openai.RateLimitError, openai.InternalServerError, openai.APIConnectionError) as err:
            if attempt == EVON_TRIES:
                raise EvonSkipped(f"Evon busy: {err.__class__.__name__}") from None
            time.sleep(1)
        except openai.APIStatusError as err:
            hint = ("" if err.status_code not in (401, 403)
                    else " Your key needs LLM access." if "scope" in str(err).lower()
                    else " The key is wrong or no longer active. Copy a fresh one from https://app.gnani.ai into .env.")
            raise ValueError(f"Evon returned {err.status_code}.{hint}") from None
    usage["calls"] += 1
    usage["tokens"] += getattr(response.usage, "total_tokens", 0) or 0
    return response.choices[0].message.content or ""


def evon_line(llm, usage: dict, match: dict, ball_info: dict, previous: list[str]) -> str:
    """Evon's line for one big moment, checked, with one retry that says what to fix."""
    system = SYSTEM.format(language=LANGUAGE_NAMES.get(match["language"], match["language"]),
                           match=match.get("match", "a cricket match"), max_chars=match["max_line_chars"],
                           max_words=match["max_line_chars"] // CHARS_PER_WORD,
                           tags=", ".join(f"<{t}>" for t in match["evon_tags"]))
    messages = [{"role": "system", "content": system},
                {"role": "user", "content": json.dumps({"delivery": ball_info, "previous_lines": previous},
                                                       ensure_ascii=False)}]
    problem = ""
    for _ in range(CHECK_TRIES):
        content = ask_evon(llm, usage, messages)
        try:
            line = parse_json(content).get("line")
            problem = check_line(line, ball_info, match, previous)
        except (ValueError, AttributeError):
            problem = "the answer was not one JSON object"
        if not problem:
            return " ".join(line.split())
        messages += [{"role": "assistant", "content": content},
                     {"role": "user", "content": f"Fix this and send the JSON again: {problem}."}]
    raise EvonSkipped(f"Evon's line failed a check: {problem}")


# ---------------------------------------------------------------------------
# The commentator: one delivery in, one or more spoken clips out
# ---------------------------------------------------------------------------
def seconds_of(path: Path) -> float:
    with wave.open(str(path), "rb") as w:
        return w.getnframes() / w.getframerate()


class Commentator:
    """Call on_ball() for each delivery as it arrives. It returns the clips to play, in order."""

    def __init__(self, match: dict, out: Path, llm=None, replay: dict | None = None):
        self.match, self.say, self.lang = match, match["say"], match["language"]
        self.out, self.llm, self.replay = out, llm, replay or {}
        self.tts = TimbreClient()
        self.score = Score(match)
        self.usage = {"calls": 0, "tokens": 0}
        self.billable, self.turn, self.previous = 0, 0, []
        self.used = {k: 0 for k in KINDS}
        self.evon_lines: dict[str, str] = {}

    def speak(self, name: str, text: str, role: str) -> dict:
        check_tags(text)
        path = self.out / "clips" / f"{name}.wav"
        self.tts.synthesize(text, voice=self.match["voices"][role], model=MODEL, language=self.lang,
                            audio_config=AUDIO, output_file=path)
        self.billable += len(text)
        return {"file": f"clips/{path.name}", "role": role, "text": text, "seconds": round(seconds_of(path), 1)}

    def fields(self, ball: dict | None = None) -> dict:
        s, players = self.score, self.match["players"]
        balls_word = self.say["ball"] if s.left == 1 else self.say["balls"]
        f = {"batting_team": self.match["batting_team"], "bowling_team": self.match["bowling_team"],
             "runs": say_number(s.runs, self.lang), "wickets": say_number(s.wickets, self.lang),
             "need": say_number(max(s.need, 0), self.lang), "balls": f"{say_number(s.left, self.lang)} {balls_word}",
             "wickets_left": say_number(MAX_WICKETS - s.wickets, self.lang), "margin": say_number(max(s.need - 1, 0), self.lang)}
        if ball:
            fielder = ball.get("out", {}).get("fielder")
            f.update(batter=players[ball["batter"]], bowler=players[ball["bowler"]],
                     fielder=players.get(fielder, ""), runs=say_number(ball["runs"], self.lang))
            if "out" in ball:
                f["how"] = self.say["how_out"][ball["out"]["how"]].format(**f)
        return f

    def fixed(self, kind: str, ball: dict) -> str:
        lines = self.say[kind]
        text = lines[self.used[kind] % len(lines)]
        self.used[kind] += 1
        return text.format(**self.fields(ball))

    def score_text(self) -> str:
        f = self.fields()
        result = self.score.result()
        if result:
            return f"{self.say['score'].format(**f)} {self.say[result].format(**f)}"
        return f"{self.say['score'].format(**f)} {self.say['chase'].format(**f)}"

    def opening(self) -> list[dict]:
        f = self.fields()
        return [self.speak("00_start", self.say["chase"].format(**f), "scorer")]

    def evon_info(self, ball: dict, kind: str, before: tuple[int, int], result: str | None) -> dict:
        """What Evon is told about one delivery: spoken names, what happened, and the facts the line must state."""
        players, s = self.match["players"], self.score
        info = {"ball": str(ball["id"]), "bowler": players[ball["bowler"]], "batter": players[ball["batter"]],
                "what_happened": kind, "runs_off_this_ball": ball["runs"],
                "before": f"needed {before[0]} from {before[1]} balls",
                "after": f"needs {max(s.need, 0)} from {s.left} balls, {s.wickets} wickets down",
                "batter_out": "out" in ball, "match_won": result == "won"}
        shot = {4: "four", 6: "six"}.get(ball["runs"]) if not ball.get("extra") else None
        must = [kind] if kind in ("four", "six", "wicket") else []
        if kind == "win":
            must = ["win"] + ([shot] if shot else [])  # a winning four must say both
        info["must_say"] = must
        if "out" in ball:
            info["out"] = {"how": ball["out"]["how"], "fielder": players.get(ball["out"].get("fielder"), "")}
        return info

    def line_for(self, ball: dict, kind: str, before: tuple[int, int], result: str | None) -> tuple[str, str, str]:
        """The commentator's line, where it came from (evon, saved or fixed), and a note if Evon was skipped."""
        bid = str(ball["id"])
        if kind not in self.match["evon_for"]:
            return self.fixed(kind, ball), "fixed", ""
        if bid in self.replay:  # a saved line must fit this ball: ids such as 19.4 come up in every match
            problem = check_line(self.replay[bid], self.evon_info(ball, kind, before, result), self.match, [])
            if problem:
                return self.fixed(kind, ball), "fixed", f"the saved line doesn't fit this ball: {problem}"
            return self.replay[bid], "saved", ""
        if self.llm is None:
            return self.fixed(kind, ball), "fixed", ""
        try:
            text = evon_line(self.llm, self.usage, self.match, self.evon_info(ball, kind, before, result),
                             self.previous[-3:])
        except EvonSkipped as skipped:
            return self.fixed(kind, ball), "fixed", str(skipped)
        self.evon_lines[bid] = text
        return text, "evon", ""

    def on_ball(self, ball: dict) -> dict:
        started = time.monotonic()
        before = (self.score.need, self.score.left)
        self.score.add(ball)
        result = self.score.result()
        kind = kind_of(ball, result == "won")
        bid = str(ball["id"])
        self.turn += 1
        name = f"{self.turn:02d}_{bid}"

        text, source, note = self.line_for(ball, kind, before, result)
        self.previous.append(text)
        clips = [self.speak(name, text, "commentator")]

        # The scorer reads the score after a wicket, at the end of each over, and at the result.
        over_done = ball.get("extra") not in EXTRAS and self.score.balls % BALLS_PER_OVER == 0
        if result or "out" in ball or over_done:
            clips.append(self.speak(f"{name}_score", self.score_text(), "scorer"))
        latency = time.monotonic() - started
        return {"id": bid, "kind": kind, "source": source, "note": note, "clips": clips,
                "latency_seconds": round(latency, 1), "result": result}


# ---------------------------------------------------------------------------
# Output: every clip, one joined file and a log for the app
# ---------------------------------------------------------------------------
def join_clips(out: Path, entries: list[dict], gap: float, ball_gap: float) -> float:
    """All clips in order in one WAV, with a short gap between clips and a longer one between balls."""
    pcm = bytearray()
    for i, entry in enumerate(entries):
        for j, clip in enumerate(entry["clips"]):
            with wave.open(str(out / clip["file"]), "rb") as w:
                if w.getframerate() != RATE or w.getnchannels() != 1 or w.getsampwidth() != 2:
                    raise ValueError(f"{clip['file']} is not {RATE} Hz 16-bit mono. Delete {out} and run again.")
                pcm += w.readframes(w.getnframes())
            last = i == len(entries) - 1 and j == len(entry["clips"]) - 1
            if not last:
                pcm += bytes(int(RATE * (gap if j < len(entry["clips"]) - 1 else ball_gap)) * 2)
    with wave.open(str(out / "commentary.wav"), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(RATE)
        w.writeframes(bytes(pcm))
    return len(pcm) / 2 / RATE


def connect_evon():
    """An OpenAI-style client for Evon (or the model in LLM_BASE_URL), set up from .env."""
    missing = [k for k in ("LLM_BASE_URL", "LLM_MODEL") if not os.getenv(k, "").strip()]
    if missing:
        raise ValueError(f"Set {', '.join(missing)} in your .env file, or pass --no-llm.")
    import logging

    from openai import OpenAI
    logging.getLogger("httpx").setLevel(logging.WARNING)  # don't log request URLs
    # max_retries=0: ask_evon() decides how often to retry, because the next ball won't wait.
    return OpenAI(base_url=os.environ["LLM_BASE_URL"], api_key=llm_api_key(), max_retries=0)


def load_replay(path: Path | None) -> dict:
    """Evon's saved lines for --no-llm, keyed by ball id. No file means fixed lines only."""
    if path is None or not path.exists():
        return {}
    replay = json.loads(path.read_text(encoding="utf-8"))
    for text in replay.values():
        check_tags(text)
    return replay


def print_entry(entry: dict) -> None:
    """One line per clip: ball id, where the line came from, clip length, delivery-to-audio time, text."""
    for k, clip in enumerate(entry["clips"]):
        if k == 0:
            print(f"  {entry['id']:<7} {entry['source']:<6} {clip['seconds']:4.1f}s  "
                  f"{entry['latency_seconds']:4.1f}s  {clip['text']}")
        else:
            print(f"  {'':<7} {'scorer':<6} {clip['seconds']:4.1f}s         {clip['text']}")
    if entry["note"]:
        print(f"  {'':<7} note: {entry['note']}, so the fixed line was used")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--match", type=Path, default=HERE / "match.json", help="teams, voices, players and fixed lines")
    parser.add_argument("--balls", type=Path, default=HERE / "balls.json", help="the ball-by-ball feed")
    parser.add_argument("--out", type=Path, default=HERE / "out", help="where to save the clips and the log")
    parser.add_argument("--llm", action=argparse.BooleanOptionalAction, default=True,
                        help="--no-llm replays --replay (and fixed lines) instead of asking Evon (free)")
    parser.add_argument("--replay", type=Path, help="saved Evon lines for --no-llm, such as out/evon_lines.json "
                        "(default: the sample's lines for the sample match, none for your own)")
    args = parser.parse_args()
    own = args.match.resolve() != HERE / "match.json" or args.balls.resolve() != HERE / "balls.json"
    if args.replay is None and not own:  # the sample's lines name the sample's players
        args.replay = HERE / "sample_evon_lines.json"

    match = load_match(args.match)
    balls = load_balls(args.balls, match)
    check_feed(balls, match, args.balls)

    llm, replay = (connect_evon(), {}) if args.llm else (None, load_replay(args.replay))

    voices = match["voices"]
    caster = Commentator(match, args.out, llm, replay)
    s = caster.score
    print(f"{match.get('match', 'Match')}: target {match['target']}, {s.runs}/{s.wickets} with {s.left} balls left. "
          f"Commentator {voices['commentator']}, scorer {voices['scorer']}.")
    opening = caster.opening()
    entries = [{"id": "start", "kind": "start", "source": "scorer", "note": "", "clips": opening,
                "latency_seconds": None, "result": None}]
    print(f"  {'start':<7} {'scorer':<6} {opening[0]['seconds']:4.1f}s         {opening[0]['text']}")
    for ball in balls:
        entry = caster.on_ball(ball)
        entries.append(entry)
        print_entry(entry)

    gap = match["ball_gap_seconds"]
    timed = [e for e in entries if e["latency_seconds"] is not None]
    slowest = max(timed, key=lambda e: e["latency_seconds"])
    late = [e["id"] for e in timed if e["latency_seconds"] + sum(c["seconds"] for c in e["clips"]) > gap]
    args.out.mkdir(parents=True, exist_ok=True)
    total = join_clips(args.out, entries, gap=CLIP_GAP, ball_gap=BALL_GAP)
    log = {"match": match.get("match"), "language": match["language"], "voices": voices,
           "result": entries[-1]["result"], "ball_gap_seconds": gap, "too_slow": late, "balls": entries}
    (args.out / "commentary.json").write_text(json.dumps(log, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    (args.out / "evon_lines.json").write_text(json.dumps(caster.evon_lines, ensure_ascii=False, indent=2) + "\n",
                                              encoding="utf-8")
    print(f"Slowest ball: {slowest['id']}, {slowest['latency_seconds']:.1f} s from delivery to audio. "
          + (f"Too slow for a {gap} s gap: {', '.join(late)}." if late else
             f"Every ball was ready and spoken within the {gap} s gap."))
    print(f"Saved commentary.wav ({total:.0f} s), commentary.json, evon_lines.json and "
          f"{sum(len(e['clips']) for e in entries)} clips to {args.out}. Billable characters: {caster.billable}. "
          f"Evon: {caster.usage['calls']} call(s), {caster.usage['tokens']} tokens.")


if __name__ == "__main__":
    run(main)
```

</details>
