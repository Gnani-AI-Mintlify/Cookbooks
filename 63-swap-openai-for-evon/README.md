# Swap OpenAI for Gnani Evon

> **Reading this in VS Code, Notepad or TextEdit?** You're looking at the raw text, full of symbols like `#`, `**`, `|` and `` ``` ``. In **VS Code**, press **Ctrl + Shift + V** (Mac: **Cmd + Shift + V**) to see the formatted page, with real headings, bold text, tables and clickable links. On GitHub the page is formatted automatically.

Move an app that uses OpenAI to Evon, a model you can try as an OpenAI alternative for Indian languages, by changing a few lines. Then read both sets of answers side by side before you decide.

> **See the result first:** open [sample_comparison.md](sample_comparison.md). It holds Evon's real answers to 12 questions, one in each of 11 languages plus Hinglish. The OpenAI column says **not run**, because this cookbook doesn't come with an OpenAI key and never makes up answers. You fill that column with your own app's answers.

| | |
|---|---|
| **Time needed** | About 15 minutes the first time |
| **Cost** | About ₹0.09 for the 12 sample questions (4,751 Evon tokens). The test in [Step 4](#step-4-test-it-for-free) is free. |
| **Difficulty** | Beginner to run the comparison. Changing your own app takes someone who can edit its code. |
| **Language of the sample** | Hindi, Hinglish (Hindi typed in English letters), Tamil, Telugu, Kannada, Marathi, Bengali, Gujarati, Malayalam, Punjabi, Odia and English. See [Which languages does this work with?](#which-languages-does-this-work-with) |
| **What else you need** | Nothing for the first run. To fill the OpenAI column: answers saved from your own app, or your own OpenAI key |

## Contents

1. [What this does, in plain words](#what-this-does-in-plain-words)
2. [The change, line by line](#the-change-line-by-line)
3. [What Evon does differently](#what-evon-does-differently)
4. [Which languages does this work with?](#which-languages-does-this-work-with)
5. [What's in this folder](#whats-in-this-folder)
6. [Before you start (one time only)](#before-you-start-one-time-only)
7. [How to copy the commands in this guide](#how-to-copy-the-commands-in-this-guide)
8. [Run it, step by step](#run-it-step-by-step)
9. [Make it your own](#make-it-your-own)
10. [If something goes wrong](#if-something-goes-wrong)
11. [How it works, in one picture](#how-it-works-in-one-picture)
12. [For developers: how the code works](#for-developers-how-the-code-works)
13. [Privacy](#privacy)
14. [Cost](#cost)
15. [Next steps](#next-steps)

## What this does, in plain words

Naya Safar, a made-up bus ticket app in Nagpur, has a help assistant that answers travellers' questions with an OpenAI model. The team wants to know two things: how much code has to change to use **Evon**, Gnani's AI writing model, and whether the answers are good enough in their customers' languages.

This folder answers both:

| Part | What it shows |
|---|---|
| [app_before.py](app_before.py) and [app_after.py](app_after.py) | The same small app, before and after the change. |
| [compare_answers.py](compare_answers.py) | Asks Evon a list of questions and puts its answers next to your current app's answers. |

**You give the comparison these files:**

| File | What's in it | Example |
|---|---|---|
| [prompts.csv](prompts.csv) | The questions, one per line. A CSV is a simple spreadsheet that Excel can open. | `मेरी बस रात 9 बजे की है। शाम 6 बजे टिकट रद्द करूँ तो कितना पैसा कटेगा?` ("My bus is at 9 pm. If I cancel at 6 pm, how much money is cut?") |
| [system_prompt.txt](system_prompt.txt) | The app's instructions and facts for the model. | "Refunds reach the bank in 5 working days." |
| `my_old_answers.csv` (optional) | What your current app answered to the same questions. | `P02,"YOUR APP'S ANSWER"` |

**You get:**

| You get | What it is |
|---|---|
| `comparison.md` | Every question with both answers side by side. |
| `comparison.csv` | The same as a spreadsheet, with empty `better` and `notes` columns for a person to fill in. |

**The program does not pick a winner.** It only checks things a program can see: is the answer in the right script, does it have the words you expect, was it cut short. Whether an answer is correct and polite is for someone who speaks the language to say.

## The change, line by line

This is the whole difference between [app_before.py](app_before.py) and [app_after.py](app_after.py), apart from the description at the top. Lines with `-` are removed and lines with `+` are added:

```diff
...
 client = OpenAI(
-    api_key=os.getenv("OPENAI_API_KEY") or sys.exit("Error: Set OPENAI_API_KEY in your .env file."),
+    base_url="https://api.vachana.ai/v1",
+    api_key=os.getenv("GNANI_API_KEY") or sys.exit("Error: Set GNANI_API_KEY in your .env file."),
 )
...
     reply = client.chat.completions.create(
-        model="gpt-4o-mini",
+        model="evon-v3.5",
+        reasoning_effort="none",
         messages=[{"role": "system", "content": RULES}, {"role": "user", "content": question}],
```

| Line | Why |
|---|---|
| `base_url` | Sends the request to Gnani instead of OpenAI. |
| `api_key` | Uses your Gnani key. |
| `model` | `evon-v3.5` is the only model name Evon accepts. |
| `reasoning_effort="none"` | **Don't leave this out.** Evon thinks before it answers unless told not to, and the thinking counts towards the answer's length limit. |

The app keeps OpenAI's own Python library, the same messages and the same way of reading the answer.

**What happens without the last line:** the first Hindi sample question, sent with a shorter version of the instructions and without `reasoning_effort="none"`, used all 300 tokens on thinking and came back **empty**. With a limit of 1,500 tokens it was still empty, and took 6.4 seconds. With the line, the same question took 0.8 seconds.

In JavaScript the same change is `baseURL`, `apiKey`, `model` and `reasoning_effort: "none"`. The [Gnani migration guide](https://docs.gnani.ai/api/LLM/openai-compatibility) shows it, along with LangChain, LlamaIndex and the Vercel AI SDK. Only the Python version is tested here.

## What Evon does differently

Check your own code against this list before you switch. Each line is in the Gnani docs **and** was confirmed with a real request on 22 Dec 2026.

| If your app uses | Evon | What to do |
|---|---|---|
| Nothing about thinking | Thinks by default. Thinking counts as output tokens. | Send `reasoning_effort="none"` for short answers. |
| A model name such as `gpt-4o-mini` | `404 model_not_found` | Use `evon-v3.5`. |
| Pictures in a message | `400 model_rejected_request`. Evon is text only. | Keep another model for pictures. |
| `audio` (spoken answers) | `400 unsupported_parameter` | Send the text to Timbre 3, Gnani's text-to-speech service. |
| `tool_choice="required"` with 2 or more tools | `400 invalid_request` | Name the one function to call, or use `"auto"`. |
| A forced function call, and a check that `finish_reason` is `"tool_calls"` | `finish_reason` can be `"stop"` | Check whether `message.tool_calls` has something in it. |
| A misspelled or unknown field | `400 unknown_parameter`, naming the field | Fix the name, or remove the field. |
| `client.models.list()` | `404`. The endpoint isn't there. | Remove the call. |

From the docs only, not checked with a request here:

- **Temperature.** If your app doesn't set `temperature`, Evon uses 0.6. Set it yourself so both sides use the same value.
- **Limits.** Free and Pay-as-you-go keys get 1 request a second, 1 at a time, and 100,000 tokens a day ([limits](https://docs.gnani.ai/api/LLM/limits)). An app with many users at once needs a plan with higher limits.
- **More than one answer (`n`), `logprobs`, `/v1/responses` and `/v1/embeddings`** are listed as not supported. Go by the docs even if one of them seems to work on your key, because that can change.

These work the same, according to the docs: message roles, streaming, `max_tokens`, `max_completion_tokens`, `temperature`, `top_p`, `stop`, `seed`, function tools and JSON output. The full list is in the [migration guide](https://docs.gnani.ai/api/LLM/openai-compatibility) and the [parameter table](https://docs.gnani.ai/api/LLM/chat-completions).

## Which languages does this work with?

The Gnani docs list English and 10 Indian languages for Evon: Hindi, Bengali, Telugu, Tamil, Marathi, Gujarati, Kannada, Malayalam, Odia and Punjabi. Hinglish is **not** on that list, so test it with your own messages.

The sample has **one question per language**. That is enough to see the program work and far too few to say how good Evon is in any language. Use 20 or more of your own questions for each language you care about.

Each language should be written in its own script (Hindi as `रिफंड कब आएगा`). The sample questions and answers were read through by an AI, **not by a native speaker** of each language.

> **Tip: typing in Hindi script without a Hindi keyboard.** Use [Google Input Tools](https://www.google.com/inputtools/try/) or the Hindi keyboard built into Windows, Mac or your phone. You type `refund kab aayega` in English letters and it turns into `रिफंड कब आएगा` as you go. Paste the result into your file.

## What's in this folder

| File | What it is | Do you need to change it? |
|---|---|---|
| [compare_answers.py](compare_answers.py) | **The comparison program.** You run this. | No |
| [app_before.py](app_before.py) | The small app, using OpenAI. It needs your own OpenAI key to run. | No. Read it. |
| [app_after.py](app_after.py) | The same app, using Evon. | No. Copy its changes into your app. |
| [dry_run.py](dry_run.py) | **The free tester.** Runs the comparison with the internet switched off, so nothing is charged ([Step 4](#step-4-test-it-for-free)). | No |
| [prompts.csv](prompts.csv) | **The questions:** 12 made-up ones. | **Yes**, to use your own ([how](#write-your-own-questions)) |
| [system_prompt.txt](system_prompt.txt) | **The instructions** the app gives the model. | **Yes**, to use your app's own ([how](#write-your-own-questions)) |
| [old_answers_template.csv](old_answers_template.csv) | An empty sheet for your current app's answers. | **Copy it** and fill it in ([Step 7](#step-7-optional-fill-the-openai-column)) |
| [sample_evon_answers.json](sample_evon_answers.json) | Evon's answers from a real run, saved so you can replay them for free. | No |
| [sample_comparison.md](sample_comparison.md) | The side-by-side report from that run. OpenAI is marked "not run". | No |
| [.env.example](.env.example) | **A template for your private API key.** You copy it to a file called `.env`. | **Yes, once** ([Step 3](#step-3-add-your-api-key)) |
| [requirements.txt](requirements.txt) | The list of Python add-ons this program needs. | No |
| `out/` | Appears after your first run. The comparison is saved here. | No |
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

- **Windows:** open this folder (`63-swap-openai-for-evon`) in File Explorer. Click the address bar at the top, type `powershell` and press **Enter**. A blue or black window opens, already inside this folder.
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

No quotes and no spaces. **Leave the two `OPENAI_` lines empty** for now. **Save the file and close the editor.**

> **Mac:** files that start with a dot are hidden. Press **Cmd + Shift + .** in Finder to see them.

### Step 4: Test it for free

This runs the whole comparison with the internet switched off. Instead of asking Evon, it uses the answers saved in [sample_evon_answers.json](sample_evon_answers.json). **Nothing is sent and nothing is charged.** You don't need a key for this step.

**Windows:**

```powershell
python dry_run.py compare_answers.py --no-llm --out out/test_compare
```

**Mac:**

```bash
python3 dry_run.py compare_answers.py --no-llm --out out/test_compare
```

**You should see** one line per question:

```text
12 questions. Evon's answers are already saved.
  P01  Hindi      Evon: right script, expected words found, 0.7 s  |  OpenAI: not run
  P02  Hinglish   Evon: right script, expected words found, 0.3 s  |  OpenAI: not run
  P03  Tamil      Evon: right script, expected words found, 0.3 s  |  OpenAI: not run
  P04  Telugu     Evon: right script, expected words found, 0.3 s  |  OpenAI: not run
  ...
  P07  Bengali    Evon: right script, expected words found, 0.3 s  |  OpenAI: not run
  ...
  P11  Odia       Evon: right script, expected words found, 1.0 s  |  OpenAI: not run
  P12  English    Evon: right script, expected words found, 0.3 s  |  OpenAI: not run
The OpenAI column says 'not run'. Add your app's answers with --old, or ask OpenAI with --openai.
Saved comparison.md and comparison.csv to out\test_compare. Evon: 0 call(s), 0 input + 0 output tokens.
[dry run] Internet switched off, nothing sent, nothing charged.
```

(On a Mac the folder is shown as `out/test_compare`.) `0 call(s)` means Evon was not asked. The answers and times are real ones from an earlier run.

> **Always keep `--no-llm` in a test run.** It means "don't ask the AI model". If you leave it out, the tester stops and reminds you.

### Step 5: Run it for real

**Where to type this:** in the same terminal window as Steps 1 to 4. Check the line still starts with `(.venv)`. If you closed the window, open a new terminal in this folder ([how](#3-a-terminal-open-in-this-folder)) and run [Step 1b](#step-1-make-a-private-python-space) first.

**5a. Ask the changed app one question:**

**Windows:**

```powershell
python app_after.py "Refund kitne din mein aayega?"
```

**Mac:**

```bash
python3 app_after.py "Refund kitne din mein aayega?"
```

**You should see** an answer like this:

```text
Refund 5 working days mein aayega.
```

**5b. Run all 12 questions:**

**Windows:**

```powershell
python compare_answers.py
```

**Mac:**

```bash
python3 compare_answers.py
```

This takes about 15 seconds and costs about ₹0.09. **You should see:**

```text
12 questions. Asking Evon 12.
  P01  Hindi      Evon: right script, expected words found, 0.7 s  |  OpenAI: not run
  P02  Hinglish   Evon: right script, expected words found, 0.3 s  |  OpenAI: not run
  P03  Tamil      Evon: right script, expected words found, 0.3 s  |  OpenAI: not run
  P04  Telugu     Evon: right script, expected words found, 0.3 s  |  OpenAI: not run
  ...
  P07  Bengali    Evon: right script, expected words found, 0.3 s  |  OpenAI: not run
  ...
  P11  Odia       Evon: right script, expected words found, 1.0 s  |  OpenAI: not run
  P12  English    Evon: right script, expected words found, 0.3 s  |  OpenAI: not run
The OpenAI column says 'not run'. Add your app's answers with --old, or ask OpenAI with --openai.
Saved comparison.md and comparison.csv to ...\out. Evon: 12 call(s), 4161 input + 590 output tokens.
```

**How to read a line:**

| Part | Meaning |
|---|---|
| `P01  Hindi` | The question's id and language, from [prompts.csv](prompts.csv) |
| `right script` | Most letters are in that language's script. `WRONG SCRIPT` means they aren't. It can't tell Hindi from Marathi, which share a script. |
| `expected words found` | The answer has one of the words you listed for this question. Capitals (`EXPECTED WORDS MISSING`) mean **read this answer first**. Nothing is shown if you listed no words. |
| `WRONG WORDS FOUND` | The answer has a word that a right answer shouldn't have, such as `50` when the refund is full. **Read this one first too.** |
| `0.8 s` | How long the answer took. One try is not a speed test. |
| `OpenAI: not run` | There is no answer to compare with yet. [Step 7](#step-7-optional-fill-the-openai-column) adds yours. |

**Your answers can differ.** Evon can word the same answer differently on another run.

### Step 6: Read the comparison

Open the `out` folder inside this folder. You'll find:

| File | What it is | How to open it |
|---|---|---|
| `comparison.md` | **Start here.** Both answers to every question. | Any text editor. It looks best in VS Code (press **Ctrl + Shift + V**, or **Cmd + Shift + V** on a Mac, to see it formatted). |
| `comparison.csv` | The same, with `better` and `notes` columns to fill in. | Double-click to open it in Excel or Numbers. |
| `evon_answers.json` | Evon's answers with their token counts. The program reads this so it doesn't pay twice. | You don't need to open it. |

The top of the sample report, formatted, looks like this:

| | Evon (`evon-v3.5`) | OpenAI |
|---|---|---|
| Questions answered | 12 of 12 | **not run** |
| In the right script | 12 of 12 | not run |
| Has the expected words | 12 of 12 | not run |
| Has no wrong words | 2 of 2 | not run |
| Not empty or cut short | 12 of 12 | not run |

**Read every answer, not only the counts.** In this run all 12 answers match the rules in [system_prompt.txt](system_prompt.txt). They are not all well written: the Marathi answer (P06) is understandable but its grammar is off. No check sees that.

**12 right answers don't mean Evon is always right.** Seven more questions, which are not in this folder, went to Evon with the same instructions. Six answers were right. The wrong one was in Telugu: asked about two bags of 8 kg each, Evon said both are free, but the second bag costs ₹100. Your current model may or may not make the same mistake: run it on the same questions to find out.

> If the Hindi text looks like strange symbols in Notepad, open the file in VS Code instead. The file itself is fine.

> **Running it again is free.** Questions already answered in the `out` folder are not sent again unless you change the question, the instructions or a setting. To ask again anyway, add `--fresh`.

### Step 7 (optional): Fill the OpenAI column

There are two ways. **Way A needs no OpenAI key.**

**Way A: use answers your app already gave.** Make a copy of [old_answers_template.csv](old_answers_template.csv) and call it `my_old_answers.csv`. Ask your current app each question in [prompts.csv](prompts.csv) and paste its answer next to the same id. Put double quotes around any answer that has a comma in it. Leave an answer empty if you didn't ask that question, and the report says "not run" for it. Then:

**Windows:**

```powershell
python compare_answers.py --old my_old_answers.csv --out out/with_mine
```

**Mac:**

```bash
python3 compare_answers.py --old my_old_answers.csv --out out/with_mine
```

This works for any app, not only one that uses OpenAI. A developer can fill the file with [a few lines of code](#save-your-apps-answers-with-code).

**Way B: ask OpenAI now.** Put your own key in `OPENAI_API_KEY` and your app's model name in `OPENAI_MODEL` in `.env`. Then:

**Windows:**

```powershell
python compare_answers.py --openai --out out/with_openai
```

**Mac:**

```bash
python3 compare_answers.py --openai --out out/with_openai
```

Both models get the same instructions, questions and settings. OpenAI bills you for its side. **Way B has been tested only against a stand-in server, not against OpenAI itself.** If your model refuses `temperature`, add `--temperature off`, which leaves it out for both sides.

> **Make it a fair test.** Ask the person judging to hide the column headings, so they don't know which answer came from which model.

### Step 8 (optional): Reword the instructions

Instructions written for one model often need rewording for another. How a rule is worded changes the answers a lot, most of all when the answer needs a small sum. Compare two ways to write the same rule:

| Wording | The cancelling rule |
|---|---|
| Short | "Cancelling is free until 4 hours before departure. After that, 50% of the fare is kept." |
| Spelled out, as in [system_prompt.txt](system_prompt.txt) | "Cancelling: first count the hours from cancelling to departure, and say that number. 4 hours or more: full refund, nothing is cut. Less than 4 hours: 50% is cut and 50% is refunded. Examples: ..." |

These are Evon's results with each wording. The bag and child rules were short or spelled out in the same way:

| Questions | Short rules | Spelled-out rules |
|---|---|---|
| The 12 sample questions | 8 right | 12 right |
| 7 other questions, written before the rules were spelled out | 4 right, and 1 with the right amount for a wrong reason | 6 right |

The rules were spelled out after seeing the mistakes on the 12 sample questions, and the wording of P07 was made clearer too, so **the second line is the fairer test.** The numbers are small.

To try your own wording, save a changed copy of [system_prompt.txt](system_prompt.txt) as `my_system_prompt.txt`, then:

**Windows:**

```powershell
python compare_answers.py --system my_system_prompt.txt --out out/my_wording
```

**Mac:**

```bash
python3 compare_answers.py --system my_system_prompt.txt --out out/my_wording
```

Both columns should get the same instructions. If you use `--openai`, they do. If you use saved answers, change the instructions in your current app as well and save its answers again.

**Better wording helps, but don't rely on it for sums.** If an answer depends on a calculation, do the calculation in your app's code and give the model the result to put into words, for example "Refund for this ticket: 100%".

## Make it your own

### Write your own questions

Make a copy of [prompts.csv](prompts.csv), call it `my_prompts.csv`, and open it in Excel, Google Sheets or a text editor. Keep the first line with the column names.

| Column | What it means | Rules |
|---|---|---|
| `id` | The question's number | **Needed.** Each one different. |
| `language` | The language the answer should be in | **Needed.** Use `Hindi`, `Hinglish`, `English`, `Marathi`, `Bengali`, `Gujarati`, `Kannada`, `Malayalam`, `Odia`, `Punjabi`, `Tamil` or `Telugu`. Any other name works, but the script isn't checked. |
| `prompt` | The question | **Needed.** Real questions from your users are best, with personal details removed. |
| `must_include` | Words a right answer should have | Optional. Put a <code>&#124;</code> between choices. The answer needs **one** of them. |
| `must_not_include` | Words that show the answer is wrong | Optional. Put a <code>&#124;</code> between choices. **Any** of them raises a flag. |

A blank template, if you use a text editor. **Put double quotes around any text that has a comma in it:**

```text
id,language,prompt,must_include,must_not_include
1,Hindi,"YOUR FIRST QUESTION, WITH A COMMA",5|पाँच,
2,Tamil,YOUR SECOND QUESTION,,50
```

- **List a number both ways**, as a digit and as a word, because Evon can write either. Indian digits (`५`) count as the same number.
- **Use `must_not_include` for yes-or-no questions.** In P05 the refund is full, so an answer with `50` in it is suspicious.
- **A check can be wrong in both directions.** An answer can have the word and still be wrong, or be right and use another word.

Then copy your app's own instructions (its "system prompt") into a text file called `my_system_prompt.txt`.

> **Save both files as UTF-8.** In Excel, choose **File > Save As** and pick **CSV UTF-8 (Comma delimited)**. A plain "CSV" loses Hindi and other Indian scripts. Notepad and VS Code use UTF-8 by default. **In TextEdit (Mac), first choose Format > Make Plain Text.**

#### Check your files for free

**Windows:**

```powershell
python dry_run.py compare_answers.py --no-llm --prompts my_prompts.csv --system my_system_prompt.txt --out out/test_my
```

**Mac:**

```bash
python3 dry_run.py compare_answers.py --no-llm --prompts my_prompts.csv --system my_system_prompt.txt --out out/test_my
```

**You should see** `sample_evon_answers.json has no saved answer for 1, 2. Your files passed every other check: a real run (without --no-llm) sends 2 Evon request(s).` It starts with `Error:`, but here it is good news: your files are fine.

#### Run your questions

**Windows:**

```powershell
python compare_answers.py --prompts my_prompts.csv --system my_system_prompt.txt --out out/my_test
```

**Mac:**

```bash
python3 compare_answers.py --prompts my_prompts.csv --system my_system_prompt.txt --out out/my_test
```

If you also have your app's answers, add `--old my_old_answers.csv`.

### Tips for moving to Evon

- **Name the language when you know it.** "Always reply in Kannada, in Kannada script" is safer than "answer in the language of the question", and it is what the [Gnani docs](https://docs.gnani.ai/api/LLM/indian-languages) recommend.
- **Set a length limit.** `max_completion_tokens` stops a runaway answer from using up the day's tokens.
- **Keep both for a while.** Put the address, key and model in your app's settings, so you can switch back without changing code.
- **Do sums and dates in code**, not in the prompt ([Step 8](#step-8-optional-reword-the-instructions)).

## If something goes wrong

The program checks your files before it sends anything, so most mistakes cost nothing. Find the message you see:

| You see | What it means | How to fix it |
|---|---|---|
| `running scripts is disabled on this system` (Windows) | Windows blocks the activate command by default. | Run `Set-ExecutionPolicy -Scope Process Bypass`, answer `Y`, then run `.venv\Scripts\activate` again. This only affects the window you have open. |
| `python is not recognized` or the Microsoft Store opens (Windows) | Python isn't installed, or "Add python.exe to PATH" wasn't ticked. | Run the Python installer again, choose **Modify**, and tick **Add Python to environment variables**. Then close and reopen the terminal. |
| `command not found: python` (Mac) | A Mac calls it `python3`. | Use the **Mac** boxes in this guide, which all say `python3`. |
| `No module named 'dotenv'` or `No module named 'openai'` | The add-ons aren't installed, or `(.venv)` isn't active. | Run [Step 1b](#step-1-make-a-private-python-space), then [Step 2](#step-2-install-the-add-ons) again. |
| `Error: Set GNANI_API_KEY in your environment or in a .env file.` | The program can't find your key. | Check there is a file named exactly `.env` (not `.env.txt`) in this folder, with your key in it. See [Step 3](#step-3-add-your-api-key). |
| `Error: Set GNANI_API_KEY in your .env file.` | You ran `app_after.py` and it can't find your key. | The same fix as the line above. |
| `Error: GNANI_API_KEY should start with vach_ ...` | The key was pasted with extra characters. | Open `.env` and make sure the line is `GNANI_API_KEY=vach_...` with no quotes or spaces. |
| `Error: Set OPENAI_API_KEY in your .env file.` | You ran `app_before.py`, which asks OpenAI. | Put your own OpenAI key in `.env`, or skip this app. You don't need it for the comparison. |
| `Error: --openai needs OPENAI_API_KEY and OPENAI_MODEL in your .env file. ...` | You used `--openai` without filling in one or both. | Fill them in, or leave out `--openai`. |
| `Error: OPENAI_API_KEY holds a Gnani key. ...` | The Gnani key is on the wrong line. | Move it to `GNANI_API_KEY`. |
| `Error: Evon returned 401. The key is wrong or no longer active. ...` (or `403`, or `OpenAI returned 401`) | The key is wrong or has expired. | Copy a fresh key from [app.gnani.ai](https://app.gnani.ai) (or from OpenAI). |
| `Error: Evon returned 403. Your key can't use this model.` | Your Gnani key doesn't have LLM access yet. | Ask Gnani to turn on LLM access for your key at [app.gnani.ai](https://app.gnani.ai). |
| `Error: OpenAI returned 404. ...` | OpenAI doesn't know the model name. | Check `OPENAI_MODEL` in `.env`. |
| `Error: Evon returned 400. ...` or `OpenAI returned 400. ...` | The request was refused. The rest of the line says why. | Fix what it names. If it names `temperature`, add `--temperature off`. |
| `Error: Error code: 401 ...` (or another number) | You ran one of the two small apps and the request was refused. | See the lines above for the same number. |
| `Retrying (1 of 3): Evon is busy (...). Trying again in 5s.` | The service was busy or slow. | Nothing. The program tries again by itself. |
| `Error: Evon is busy (...) on all 4 tries. ...` | It stayed busy, or your internet is off. | Check your connection, wait a minute and run the same command. Finished answers are not paid for again. |
| `Error: Evon says your quota is used up. ...` (or `OpenAI says`) | Evon: the day's 100,000 tokens are gone. OpenAI: your account has no credit left. | Evon: run the same command after midnight, Indian time. OpenAI: check your billing page. |
| `CUT SHORT OR EMPTY` next to an answer | It reached the length limit. | Add `--max-tokens 600`. In your own app, check that `reasoning_effort="none"` is there. |
| `Error: add --no-llm to a free test. ...` | You ran `dry_run.py` without `--no-llm`. | Add `--no-llm`, as in [Step 4](#step-4-test-it-for-free). |
| `Error: sample_evon_answers.json has no saved answer for ...` | You used `--no-llm` with new or changed questions, instructions or settings. Everything else passed. | For a real run, leave out `--no-llm`. |
| `Error: --no-llm sends nothing, so it can't be used with --openai. ...` | The two options contradict each other. | Use `--old` with saved answers, or leave out `--no-llm`. |
| `Error: Use --old or --openai, not both: ...` | There is only one column for your current app. | Pick one. |
| `Error: Put one question in double quotes: ...` | A small app got no question, or one without quotes. | Copy the command from [Step 5](#step-5-run-it-for-real). |
| `Error: File not found: ...` | The file name is misspelled, or the file is in another folder. | Check the name. Windows can hide the ending, so `my_prompts.csv` may really be `my_prompts.csv.csv`. |
| `Error: my_prompts.csv is not saved as UTF-8. ...` | Excel saved a plain "CSV". | Save it again as **CSV UTF-8**. See [Write your own questions](#write-your-own-questions). |
| `Error: my_prompts.csv needs a column called 'language'. ...` | The first line with the column names is missing or misspelled. | Copy the first line from [prompts.csv](prompts.csv) or [old_answers_template.csv](old_answers_template.csv). |
| `Error: my_prompts.csv, line 5: too many columns. ...` | A text has a comma in it and no double quotes around it. | Put double quotes around the text. Excel does this by itself. |
| `Error: my_prompts.csv, line 5: the id is missing.` (or `the prompt is empty`) | A needed column is empty. | Fill it in, or delete the line. |
| `Error: my_prompts.csv, line 5: the id 12 is used twice.` | Two lines have the same `id`. | Change one of them. |
| `Error: my_prompts.csv has no questions.` | The file has only column names. | Add at least one question. |
| `Error: my_old_answers.csv has an answer for P13, but there is no such id in your questions file.` | The ids in the two files don't match. | Use the ids from your questions file. |
| `Error: --max-tokens must be between 1 and 16000.` | The number is too small or too big. | Leave it out, or use a number in that range. |
| `Error: --temperature must be a number from 0 to 2, or the word off.` | The value isn't allowed. | Leave it out, or use something like `0.2`. |
| `Error: Expecting ',' delimiter: line 6 column 5 ...` | A saved `.json` answers file was changed by hand. | Delete that file from your `out` folder and run again. If it is [sample_evon_answers.json](sample_evon_answers.json), download it again. |
| `.env.txt` instead of `.env` (Windows) | Notepad added `.txt` when saving. | Run `ren .env.txt .env` in the terminal. |

## How it works, in one picture

```mermaid
flowchart LR
  A[prompts.csv and<br/>system_prompt.txt] --> B[Check the files]
  B --> C[Ask Evon<br/>one question at a time]
  B --> D[Your saved answers,<br/>or OpenAI with your key,<br/>or not run]
  C --> E[Check script, words<br/>and length]
  D --> E
  E --> F[comparison.md<br/>comparison.csv]
  F --> G[A person decides]
```

Reading it left to right:

1. **prompts.csv and system_prompt.txt** are your questions and your app's instructions.
2. **Check the files** stops on any mistake before anything is sent.
3. **Ask Evon one question at a time**, about one a second, which is what the key allows.
4. **Your saved answers, or OpenAI with your key, or not run** fills the other column. The program never invents an answer.
5. **Check script, words and length** treats both columns the same way.
6. **comparison.md and comparison.csv** show the answers side by side.
7. **A person decides** which answers are better.

## For developers: how the code works

The comparison is one file, [compare_answers.py](compare_answers.py). The two apps are separate and don't depend on it.

| Part of the file | What it does |
|---|---|
| `load_prompts()`, `load_old_answers()` | Read and check the CSV files. Every error names the file and line. |
| `evon_side()`, `openai_side()` | The address, key, model and extra settings for each service. |
| `ask()` | One request to either service, with pacing, a time limit and retries. |
| `ask_all()`, `load_saved()` | Save each answer as it arrives, and reuse it if nothing changed. |
| `right_script()`, `has_words()`, `check()` | The checks. `has_words()` does both the expected and the wrong words. |
| `report_markdown()`, `save_csv()` | The outputs. |
| [dry_run.py](dry_run.py) (separate file) | Blocks all sockets, then runs the script unchanged. Evon is not faked, so it insists on `--no-llm`. |

### One function for both services

```python
reply = side["client"].chat.completions.create(
    model=side["model"], **settings, **side["extra"],
    messages=[{"role": "system", "content": system}, {"role": "user", "content": question}])
```

`ask()` sends the same messages and settings to both. The only difference is `side["extra"]`, which holds `reasoning_effort="none"` for Evon and is empty for OpenAI. Each side has its own key and address, so neither key is ever sent to the other company.

### Save your app's answers with code

If your app has a function that takes a question and returns an answer, this fills `my_old_answers.csv`:

```python
import csv
from app_before import answer  # change this to your own app's function

with open("prompts.csv", encoding="utf-8-sig") as questions, \
        open("my_old_answers.csv", "w", encoding="utf-8", newline="") as saved:
    writer = csv.writer(saved)
    writer.writerow(["id", "answer"])
    for row in csv.DictReader(questions):
        writer.writerow([row["id"], answer(row["prompt"])])
```

### The checks

`right_script()` looks up each letter's Unicode name (`DEVANAGARI LETTER KA`) and asks whether more than half belong to the expected script, so "आपका refund 5 दिन में" still counts as Hindi. Vowel signs are counted too. `has_words()` turns Indian digits into 0-9 first, and a number has to stand alone: `5` doesn't match `15` or `50`.

### Never pay twice

Each answer is saved with a hash of the instructions, the question and the settings, after every request. A second run sends only what changed. `--fresh` ignores the saved answers. `--no-llm` reads the same format from `--replay`, so `out/evon_answers.json` from your own run can be replayed too.

### Command-line options

| Option | Default | Meaning |
|---|---|---|
| `--prompts` | `prompts.csv` | The questions |
| `--system` | `system_prompt.txt` | The instructions sent with every question |
| `--old` | none | A CSV with your current app's answers |
| `--openai` | off | Ask OpenAI with `OPENAI_API_KEY` and `OPENAI_MODEL` |
| `--max-tokens` | `300` | The longest answer, for both sides |
| `--temperature` | `0.2` | 0 to 2, for both sides. `off` leaves it out |
| `--out` | `out` | Where results are saved |
| `--fresh` | off | Ask again, even for questions already answered in `--out` |
| `--no-llm` | off | Replay saved Evon answers instead of asking (free) |
| `--replay` | `sample_evon_answers.json` | The saved answers for `--no-llm` |

The input defaults are found next to the script, so it runs from any folder.

## Privacy

Your questions and instructions are sent to Gnani, and with `--openai` to OpenAI as well. **Remove names, phone numbers and ticket numbers from real customer questions first.** The files in `out/` hold the full text: keep them on your own systems and delete them when you're done. Naya Safar, its rules and its helpline number are made up.

## Cost

You pay Gnani for one thing: Evon's **tokens**, the small pieces of text an AI model is billed by. The 12 sample questions used 12 requests, 4,161 input tokens and 590 output tokens.

| Service | What it does here | Price |
|---|---|---|
| Evon (`evon-v3.5`) | Answering the questions | Per 1 million tokens: ₹14 input, ₹55 output, ₹4 cached input |

At these rates the sample is about ₹0.09: ₹0.06 input and ₹0.03 output. That is about ₹7.60 per 1,000 questions of this size. The instructions are sent with every question, so shorter instructions cost less. If you use `--openai`, OpenAI bills you separately at its own prices.

**Watch the daily limit.** Free and Pay-as-you-go keys get 100,000 Evon tokens a day, which is about 250 questions of this size. See [LLM limits](https://docs.gnani.ai/api/LLM/limits).

Rates are from [app.gnani.ai](https://app.gnani.ai) as of 25 Nov 2026 and can change, so check there before you plan a budget.

> **Last tested:** 22 Dec 2026 with `evon-v3.5`, `openai` 3.45.0 and Python 3.14. OpenAI was not run: `app_before.py` and `--openai` were tried only against a stand-in server on the same computer, not with a real OpenAI key.

## Next steps

Other Gnani cookbooks that build on this one:

- **Support ticket router for Indian languages**, to get answers as JSON with fixed labels and measure accuracy on your own labelled messages
- **Clinic appointment booking by phone**, to see Evon call functions in a conversation
- **Realtime voice agent with interruption handling**, to put speech in front of the app

<details>
<summary><strong>Full script</strong> (the whole of compare_answers.py, for reading on the web)</summary>

```python compare_answers.py
"""Ask Evon the questions your OpenAI app gets, and put its answers next to your app's answers.

Ask Evon only (the other column says "not run"):
    python3 compare_answers.py
Add answers you saved from your own app:
    python3 compare_answers.py --old my_old_answers.csv
Or ask OpenAI now, with your own OpenAI key:
    python3 compare_answers.py --openai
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
from collections import Counter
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
EVON_URL, EVON_MODEL = "https://api.vachana.ai/v1", "evon-v3.5"
TRIES = 4
LAST_CALL = [0.0]  # when the last request went out
NOT_RUN = "not run"

# The first word of each letter's Unicode name says which script it belongs to.
SCRIPTS = {"hindi": "DEVANAGARI", "marathi": "DEVANAGARI", "bengali": "BENGALI", "gujarati": "GUJARATI",
           "kannada": "KANNADA", "malayalam": "MALAYALAM", "odia": "ORIYA", "punjabi": "GURMUKHI",
           "tamil": "TAMIL", "telugu": "TELUGU", "english": "LATIN", "hinglish": "LATIN"}


def run(main) -> None:
    """Run a script's main(). A failure prints one clear line instead of a traceback."""
    try:
        main()
    except (ValueError, OSError, KeyError) as err:
        if isinstance(err, KeyError):
            message = f"Missing field {err} in an input file. Check that file for a missing or misspelled name."
        elif isinstance(err, FileNotFoundError) and err.filename:
            message = f"File not found: {err.filename}"
        else:
            message = str(err)
        sys.exit(f"Error: {message}")
    except KeyboardInterrupt:
        sys.exit("Stopped.")


# ---------------------------------------------------------------------------
# Input: the instructions, the questions and your saved answers
# ---------------------------------------------------------------------------

def read_text(path: Path) -> str:
    try:
        return path.read_text(encoding="utf-8-sig")  # Excel puts an invisible mark (BOM) at the start
    except UnicodeDecodeError:
        raise ValueError(f"{path.name} is not saved as UTF-8. In Excel, use Save As and choose "
                         "'CSV UTF-8 (Comma delimited)'.") from None


def read_rows(path: Path, needed: tuple[str, ...]) -> list[dict]:
    """The rows of a CSV, with every mistake named by file and line."""
    reader = csv.DictReader(io.StringIO(read_text(path)))
    missing = [c for c in needed if c not in (reader.fieldnames or [])]
    if missing:
        raise ValueError(f"{path.name} needs a column called '{missing[0]}'. The first line must hold the column names.")
    rows, seen = [], set()
    for row in reader:
        where = f"{path.name}, line {reader.line_num}"
        if None in row:
            raise ValueError(f"{where}: too many columns. Put double quotes around text that has a comma in it.")
        row = {k: (v or "").strip() for k, v in row.items()}
        if not any(row.values()):
            continue  # a blank line at the end of the file
        if not row["id"]:
            raise ValueError(f"{where}: the id is missing.")
        if row["id"] in seen:
            raise ValueError(f"{where}: the id {row['id']} is used twice.")
        seen.add(row["id"])
        rows.append({**row, "where": where})
    return rows


def load_prompts(path: Path) -> list[dict]:
    prompts = read_rows(path, ("id", "language", "prompt"))
    if not prompts:
        raise ValueError(f"{path.name} has no questions.")
    for p in prompts:
        if not p["prompt"]:
            raise ValueError(f"{p['where']}: the prompt is empty.")
    return prompts


def load_old_answers(path: Path, prompts: list[dict]) -> dict:
    """Answers you saved from your own app. An empty answer means that question was not run."""
    rows = read_rows(path, ("id", "answer"))
    unknown = [r["id"] for r in rows if r["id"] not in {p["id"] for p in prompts}]
    if unknown:
        raise ValueError(f"{path.name} has an answer for {unknown[0]}, but there is no such id in your questions file.")
    return {r["id"]: {"answer": r["answer"]} for r in rows if r["answer"]}


# ---------------------------------------------------------------------------
# Ask: the same function for Evon and for OpenAI
# ---------------------------------------------------------------------------

def evon_side() -> dict:
    key = os.getenv("GNANI_API_KEY", "").strip()
    if not key:
        raise ValueError("Set GNANI_API_KEY in your environment or in a .env file.")
    if not key.startswith("vach_") or any(c.isspace() for c in key):
        raise ValueError("GNANI_API_KEY should start with vach_ and have no spaces or extra characters.")
    # Evon thinks before it answers unless told not to. Thinking is billed and counts towards the answer's limit.
    return {"name": "Evon", "model": EVON_MODEL, "key": key, "base_url": EVON_URL,
            "extra": {"reasoning_effort": "none"}}


def openai_side() -> dict:
    missing = [k for k in ("OPENAI_API_KEY", "OPENAI_MODEL") if not os.getenv(k, "").strip()]
    if missing:
        raise ValueError(f"--openai needs {' and '.join(missing)} in your .env file. "
                         "Without an OpenAI key, leave out --openai.")
    key = os.environ["OPENAI_API_KEY"].strip()
    if key.startswith("vach_"):
        raise ValueError("OPENAI_API_KEY holds a Gnani key. Put your OpenAI key there, or leave it empty.")
    return {"name": "OpenAI", "model": os.environ["OPENAI_MODEL"].strip(), "key": key,
            "base_url": os.getenv("OPENAI_BASE_URL", "").strip() or "https://api.openai.com/v1", "extra": {}}


def ask(side: dict, system: str, question: str, settings: dict) -> dict:
    """One question, sent again when the service is busy. Returns the answer and the facts about it."""
    import openai

    name = side["name"]
    if "client" not in side:
        # The library waits up to 10 minutes by default. A short answer takes seconds, so give up after 30.
        side["client"] = openai.OpenAI(base_url=side["base_url"], api_key=side["key"], max_retries=0, timeout=30)
    for attempt in range(1, TRIES + 1):
        wait = LAST_CALL[0] + 1.1 - time.monotonic()  # Evon allows about 1 request per second per key
        if wait > 0:
            time.sleep(wait)
        LAST_CALL[0] = started = time.monotonic()
        try:
            reply = side["client"].chat.completions.create(
                model=side["model"], **settings, **side["extra"],
                messages=[{"role": "system", "content": system}, {"role": "user", "content": question}])
            break
        except (openai.RateLimitError, openai.InternalServerError, openai.APIConnectionError) as err:
            # The code is in the error's body: the openai library doesn't always put it in the message.
            if "quota" in f"{err} {getattr(err, 'body', '')}".lower():  # waiting a few seconds doesn't help
                raise ValueError(f"{name} says your quota is used up. Finished answers are saved, so run the same "
                                 "command again when you have quota. Evon's daily limit resets at midnight, "
                                 "Indian time.") from None
            if attempt == TRIES:
                raise ValueError(f"{name} is busy ({err.__class__.__name__}) on all {TRIES} tries. Finished answers "
                                 "are saved, so run the same command again in a minute.") from None
            print(f"  Retrying ({attempt} of {TRIES - 1}): {name} is busy ({err.__class__.__name__}). "
                  f"Trying again in {5 * attempt}s.", file=sys.stderr)
            time.sleep(5 * attempt)
        except openai.APIStatusError as err:
            hint = (" " + str(err)[:200] if err.status_code not in (401, 403)
                    else " Your key can't use this model." if err.status_code == 403 and "scope" in str(err).lower()
                    else " The key is wrong or no longer active. Copy a fresh one into .env.")
            raise ValueError(f"{name} returned {err.status_code}.{hint}") from None
    choice, usage = reply.choices[0], reply.usage
    return {"answer": (choice.message.content or "").strip(), "model": side["model"],
            "seconds": round(time.monotonic() - started, 1), "input_tokens": usage.prompt_tokens if usage else 0,
            "output_tokens": usage.completion_tokens if usage else 0, "cut_short": choice.finish_reason == "length"}


def ask_all(side: dict | None, path: Path, saved: dict, system: str, prompts: list[dict], settings: dict) -> Counter:
    """Fill `saved` with an answer for every question, and keep it on disk after each one."""
    usage = Counter()
    for p in prompts:
        if p["id"] in saved:
            continue
        saved[p["id"]] = {"key": p["key"], **ask(side, system, p["prompt"], settings)}
        usage.update(calls=1, input=saved[p["id"]]["input_tokens"], output=saved[p["id"]]["output_tokens"])
        write_json(path, saved)  # so a stopped run doesn't pay twice
    write_json(path, {p["id"]: saved[p["id"]] for p in prompts})
    return usage


# ---------------------------------------------------------------------------
# Check: things a program can see. Whether an answer is good is for a person to say
# ---------------------------------------------------------------------------

def plain(text: str) -> str:
    """Lower case, with Indian digits as 0-9 and no commas in numbers, so ৫০ and 1,000 match 50 and 1000."""
    text = "".join(str(unicodedata.digit(c)) if c.isdecimal() else c for c in unicodedata.normalize("NFC", text))
    return re.sub(r"(?<=\d),(?=\d)", "", text).casefold()


def right_script(text: str, language: str) -> bool | None:
    """Are most letters in this language's script? None when the language is not in the list."""
    script = SCRIPTS.get(language.lower())
    # Vowel signs (category M) count too, or one English word could outweigh a short Hindi answer.
    letters = [c for c in text if c.isalpha() or unicodedata.category(c)[0] == "M"]
    if not script or not letters:
        return None
    return sum(unicodedata.name(c, "").startswith(script) for c in letters) > len(letters) / 2


def has_words(text: str, words: str) -> bool | None:
    """Is one of the 'a|b|c' choices in the answer? None when the question lists none."""
    choices = [plain(c.strip()) for c in words.split("|") if c.strip()]
    if not choices:
        return None
    # A number has to stand alone: 5 must not match 15 or 50.
    return any(re.search(rf"(?<!\d){re.escape(c)}(?!\d)" if c[0].isdigit() else re.escape(c), plain(text))
               for c in choices)


def check(answer: dict | None, prompt: dict) -> dict | None:
    if answer is None:
        return None
    wrong = has_words(answer["answer"], prompt.get("must_not_include", ""))
    return {"script": right_script(answer["answer"], prompt["language"]),
            "words": has_words(answer["answer"], prompt.get("must_include", "")),
            "clean": None if wrong is None else not wrong,
            "whole": bool(answer["answer"]) and not answer.get("cut_short", False)}


def describe(answer: dict | None, checks: dict | None) -> str:
    """The checks for one answer, as a short line."""
    if checks is None:
        return NOT_RUN
    parts = {"script": ("right script", "WRONG SCRIPT"), "words": ("expected words found", "EXPECTED WORDS MISSING"),
             "clean": ("", "WRONG WORDS FOUND"),
             "whole": ("", "CUT SHORT OR EMPTY")}
    found = [parts[k][0] if v else parts[k][1] for k, v in checks.items() if v is not None]
    if "seconds" in answer:
        found.append(f"{answer['seconds']} s")
    return ", ".join(f for f in found if f)


# ---------------------------------------------------------------------------
# Output: the side-by-side report and the spreadsheet
# ---------------------------------------------------------------------------

def tally(rows: list[dict], side: str, name: str) -> str:
    marks = [r[side + "_checks"][name] for r in rows if r[side + "_checks"] and r[side + "_checks"][name] is not None]
    return f"{sum(marks)} of {len(marks)}" if marks else (NOT_RUN if not any(r[side] for r in rows) else "-")


def cell(text: str) -> str:
    return " ".join(text.split()).replace("|", "\\|")  # a line break or | would break the table


def report_markdown(rows: list[dict], old_name: str) -> str:
    lines = ["# Side by side", "", f"| | Evon (`{EVON_MODEL}`) | {old_name} |", "|---|---|---|"]
    answered = {s: sum(1 for r in rows if r[s]) for s in ("evon", "old")}
    lines.append(f"| Questions answered | {answered['evon']} of {len(rows)} | "
                 + (f"{answered['old']} of {len(rows)} |" if answered["old"] else f"**{NOT_RUN}** |"))
    for name, label in (("script", "In the right script"), ("words", "Has the expected words"),
                        ("clean", "Has no wrong words"),
                        ("whole", "Not empty or cut short")):
        lines.append(f"| {label} | {tally(rows, 'evon', name)} | {tally(rows, 'old', name)} |")
    lines += ["", "These are simple checks, not a verdict. Ask someone who speaks the language which answer is better."]
    for r in rows:
        old = cell(r["old"]["answer"]) if r["old"] else f"*{NOT_RUN}*"
        lines += ["", f"## {r['id']} {r['language']}", "", f"**Question:** {cell(r['prompt'])}", "",
                  f"| Evon | {old_name} |", "|---|---|", f"| {cell(r['evon']['answer']) or '(empty)'} | {old} |",
                  f"| {describe(r['evon'], r['evon_checks'])} | {describe(r['old'], r['old_checks'])} |"]
    return "\n".join(lines) + "\n"


def safe_cell(text: str) -> str:
    """A leading = + - or @ would make Excel run the text as a formula."""
    return "'" + text if text[:1] in tuple("=+-@") else text


def save_csv(path: Path, rows: list[dict]) -> None:
    with path.open("w", encoding="utf-8-sig", newline="") as f:  # -sig: Excel shows Indian scripts correctly
        writer = csv.writer(f)
        writer.writerow(["id", "language", "question", "evon_answer", "old_answer", "evon_checks", "old_checks",
                         "better", "notes"])  # the last two are for a person to fill in
        for r in rows:
            writer.writerow([safe_cell(v) for v in (
                r["id"], r["language"], r["prompt"], r["evon"]["answer"], r["old"]["answer"] if r["old"] else NOT_RUN,
                describe(r["evon"], r["evon_checks"]), describe(r["old"], r["old_checks"]), "", "")])


def write_json(path: Path, data) -> None:
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def load_saved(path: Path, model: str, prompts: list[dict]) -> dict:
    """Answers from an earlier run that still match the question, the instructions, the settings and the model."""
    if not path.exists():
        return {}
    saved = json.loads(read_text(path))
    return {p["id"]: saved[p["id"]] for p in prompts
            if saved.get(p["id"], {}).get("key") == p["key"] and saved[p["id"]]["model"] == model}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--prompts", type=Path, default=HERE / "prompts.csv")
    parser.add_argument("--system", type=Path, default=HERE / "system_prompt.txt")
    parser.add_argument("--old", type=Path, help="CSV with the answers your own app gave (columns: id, answer)")
    parser.add_argument("--openai", action="store_true", help="ask OpenAI now, with your own OPENAI_API_KEY")
    parser.add_argument("--max-tokens", type=int, default=300, help="longest answer, in tokens (default 300)")
    parser.add_argument("--temperature", default="0.2",
                        help="0 to 2, lower is steadier (default 0.2); 'off' leaves it out, for models that refuse it")
    parser.add_argument("--out", type=Path, default=HERE / "out")
    parser.add_argument("--fresh", action="store_true", help="ask again, even for questions already answered in --out")
    parser.add_argument("--llm", action=argparse.BooleanOptionalAction, default=True,
                        help="--no-llm uses the Evon answers saved in --replay instead of asking Evon (free)")
    parser.add_argument("--replay", type=Path, default=HERE / "sample_evon_answers.json")
    args = parser.parse_args()
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")  # so an old Windows terminal can't stop on Hindi
    if args.old and args.openai:
        raise ValueError("Use --old or --openai, not both: there is one column for your current app.")
    if args.openai and not args.llm:
        raise ValueError("--no-llm sends nothing, so it can't be used with --openai. Use --old for saved answers.")
    if not 1 <= args.max_tokens <= 16000:
        raise ValueError("--max-tokens must be between 1 and 16000.")
    settings = {"max_completion_tokens": args.max_tokens}  # the same for both sides, or the comparison isn't fair
    if args.temperature != "off":
        if not re.fullmatch(r"[012](\.\d+)?", args.temperature) or float(args.temperature) > 2:
            raise ValueError("--temperature must be a number from 0 to 2, or the word off.")
        settings["temperature"] = float(args.temperature)

    system = read_text(args.system).strip()
    prompts = load_prompts(args.prompts)
    old = load_old_answers(args.old, prompts) if args.old else {}
    old_name = f"Your saved answers ({args.old.name})" if args.old else "OpenAI"
    # The key changes with the question, the instructions or the settings, so a stale answer is never reused.
    for p in prompts:
        p["key"] = hashlib.sha256(f"{system}\n{p['prompt']}\n{settings}".encode()).hexdigest()[:12]

    evon_path, openai_path = args.out / "evon_answers.json", args.out / "openai_answers.json"
    source = args.replay if not args.llm else evon_path
    if not args.llm and not source.exists():
        raise ValueError(f"File not found: {source}")
    evon = {} if args.llm and args.fresh else load_saved(source, EVON_MODEL, prompts)
    todo = [p["id"] for p in prompts if p["id"] not in evon]
    if todo and not args.llm:
        ids = ", ".join(todo[:5]) + (" and more" if len(todo) > 5 else "")
        raise ValueError(f"{args.replay.name} has no saved answer for {ids}. Your files passed every other check: "
                         f"a real run (without --no-llm) sends {len(todo)} Evon request(s).")
    # Check both keys before the first paid request.
    evon_to = evon_side() if todo else None
    openai_to = openai_side() if args.openai else None
    if openai_to:
        old_name = f"OpenAI (`{openai_to['model']}`)"
        old = {} if args.fresh else load_saved(openai_path, openai_to["model"], prompts)

    args.out.mkdir(parents=True, exist_ok=True)
    print(f"{len(prompts)} questions. "
          + (f"Asking Evon {len(todo)}." if todo else "Evon's answers are already saved."))
    evon_usage = ask_all(evon_to, evon_path, evon, system, prompts, settings)
    openai_usage = ask_all(openai_to, openai_path, old, system, prompts, settings) if openai_to else None

    rows = []
    for p in prompts:
        r = {**p, "evon": evon[p["id"]], "old": old.get(p["id"])}
        r.update(evon_checks=check(r["evon"], p), old_checks=check(r["old"], p))
        rows.append(r)
        print(f"  {r['id']:<4} {r['language']:<10} Evon: {describe(r['evon'], r['evon_checks'])}"
              f"  |  {'OpenAI' if not args.old else 'Saved'}: {describe(r['old'], r['old_checks'])}")
    (args.out / "comparison.md").write_text(report_markdown(rows, old_name), encoding="utf-8")
    save_csv(args.out / "comparison.csv", rows)

    if not old:
        print("The OpenAI column says 'not run'. Add your app's answers with --old, or ask OpenAI with --openai.")
    print(f"Saved comparison.md and comparison.csv to {args.out}. Evon: {evon_usage['calls']} call(s), "
          f"{evon_usage['input']} input + {evon_usage['output']} output tokens.")
    if openai_usage is not None:
        print(f"OpenAI: {openai_usage['calls']} call(s), {openai_usage['input']} input + "
              f"{openai_usage['output']} output tokens.")


if __name__ == "__main__":
    run(main)
```

</details>
