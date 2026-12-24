# Python SDK in 30 seconds

> **Reading this in VS Code, Notepad or TextEdit?** You're looking at the raw text, full of symbols like `#`, `**`, `|` and `` ``` ``. In **VS Code**, press **Ctrl + Shift + V** (Mac: **Cmd + Shift + V**) to see the formatted page, with real headings, bold text, tables and clickable links. On GitHub the page is formatted automatically.

Hindi speech to text in Python, plus a chat answer and a spoken reply, in one short script that uses Gnani's official SDK, `gnani-vachana`. Every step also comes as a cURL command.

> **Hear the result first:** open [sample.mp3](sample.mp3). It is 9 seconds: a woman asks in Hindi how much water to use for one cup of rice, then a man's voice gives the answer the script wrote. Both are Timbre 3 voices, not real people.

| | |
|---|---|
| **Time needed** | **The script runs in 5 to 9 seconds.** Setting up the first time is separate: allow about 10 minutes for Python, a key and the add-ons. Making the Python space and installing the add-ons took a minute and a half of that on the test computer |
| **Cost** | About ₹0.11 a run (4.7 seconds of audio, 87 Evon tokens and 47 characters). The test in [Step 4](#step-4-test-it-for-free) is free. |
| **Difficulty** | Beginner. You copy and paste commands |
| **Language of the sample** | Hindi. See [Which languages does this work with?](#which-languages-does-this-work-with) |
| **What else you need** | Nothing extra. cURL is already on Windows 10 and 11 and on a Mac |

## Contents

1. [What this does, in plain words](#what-this-does-in-plain-words)
2. [Which languages does this work with?](#which-languages-does-this-work-with)
3. [What's in this folder](#whats-in-this-folder)
4. [Before you start (one time only)](#before-you-start-one-time-only)
5. [How to copy the commands in this guide](#how-to-copy-the-commands-in-this-guide)
6. [Run it, step by step](#run-it-step-by-step)
7. [Copy only the piece you need](#copy-only-the-piece-you-need)
8. [Make it your own](#make-it-your-own)
9. [If something goes wrong](#if-something-goes-wrong)
10. [How it works, in one picture](#how-it-works-in-one-picture)
11. [For developers: how the code works](#for-developers-how-the-code-works)
12. [Privacy](#privacy)
13. [Cost](#cost)
14. [Next steps](#next-steps)

## What this does, in plain words

An **SDK** is a ready-made add-on that lets your own program use a service in a few lines. This cookbook is the smallest useful program you can write with Gnani's Python SDK. It plays out one small story:

| Step | What happens | Which Gnani service does it |
|---|---|---|
| 1. Transcribe | The recording [question.wav](question.wav) becomes text: `नमस्ते, एक कप चावल पकाने के लिए कितना पानी डालना चाहिए?` ("Hello, how much water should I add to cook one cup of rice?") | **Prisma**, speech-to-text |
| 2. Chat | The text is answered: "two cups of water" | **Evon**, the AI writing model |
| 3. Speak | The answer is saved as a voice in `out/answer.mp3` | **Timbre 3**, text-to-speech |

**cURL** is a small tool that sends one request to a web service from the terminal. The cURL commands in [Step 7](#step-7-optional-send-the-same-three-requests-with-curl) send the same three requests without Python, so you can see exactly what the SDK does, or call Gnani from another language.

## Which languages does this work with?

| Setting | What to expect |
|---|---|
| Hindi (`hi-IN`) | **Recommended.** This is what the sample uses and what was tested. |
| Another Indian language | **Not tested here.** Change `hi-IN` in both places in [quickstart.py](quickstart.py), and "Hindi" in the instruction to Evon. See the lists for [speech-to-text](https://docs.gnani.ai/api/STT/languages) and [text-to-speech](https://docs.gnani.ai/python-sdk/text-to-speech). |

**Always pass the language.** If you leave it out, the SDK tells Prisma the recording is in Indian English (`en-IN`).

## What's in this folder

| File | What it is | Do you need to change it? |
|---|---|---|
| [quickstart.py](quickstart.py) | **The program itself.** You run this, or copy it into your own project. | No |
| [dry_run.py](dry_run.py) | **The free tester.** Runs the program against a pretend Gnani service, so nothing is charged ([Step 4](#step-4-test-it-for-free)). | No |
| [test_quickstart.py](test_quickstart.py) | Free checks of the key handling, for anyone who changes the program. | No |
| [question.wav](question.wav) | **The recorded question,** 4.7 seconds. The speaker is Kalpana, a Timbre 3 voice, not a real person. | No. You can use your own ([how](#use-your-own-recording)) |
| [chat.json](chat.json), [speak.json](speak.json) | **What the cURL commands send** for the chat and the voice. | No |
| [sample_run.json](sample_run.json) | The question and answer from a real run, replayed by the free tester. | No |
| [.env.example](.env.example) | **A template for your private API key.** You copy it to a file called `.env`. | **Yes, once** ([Step 3](#step-3-add-your-api-key)) |
| [requirements.txt](requirements.txt) | The list of Python add-ons this program needs. | No |
| [sample.mp3](sample.mp3) | The question and the answer, so you know what to expect. | No |
| `out/` | Appears after your first run. The spoken answer is saved here. | No |
| `.venv/` | Appears after [Step 1](#step-1-make-a-private-python-space). Python's private copy of the add-ons. | No |

**Everything you need is in this folder.** You don't need any other folder or download besides Python, the add-ons from [Step 2](#step-2-install-the-add-ons) and your API key.

## Before you start (one time only)

You need three things. If you have already done this for another cookbook, skip to [How to copy the commands](#how-to-copy-the-commands-in-this-guide).

### 1. Python 3.10 or newer

Python is the language this program is written in. The sample was run on Python 3.14. The SDK itself says it needs 3.9 or newer.

- **Windows:** download it from [python.org/downloads](https://www.python.org/downloads/). When the installer opens, **tick "Add python.exe to PATH"** at the bottom before you click **Install**.
- **Mac:** download it from [python.org/downloads](https://www.python.org/downloads/) and run the installer.

### 2. A Gnani API key, with LLM access

This is a password that lets the program use Gnani's services and bills your account. Sign up at [app.gnani.ai](https://app.gnani.ai) and copy your key. It starts with `vach_`.

Your key needs **LLM access**, so it can use Evon. If you're not sure, the program tells you on the first real run (see [If something goes wrong](#if-something-goes-wrong)). The free test in [Step 4](#step-4-test-it-for-free) doesn't need it.

### 3. A terminal open in this folder

A **terminal** is a window where you type commands.

- **Windows:** open this folder (`71-python-sdk-quickstart`) in File Explorer. Click the address bar at the top, type `powershell` and press **Enter**. A blue or black window opens, already inside this folder.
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

This reads [requirements.txt](requirements.txt) and downloads what's listed. The main one is `gnani-vachana[llm]`, Gnani's official Python SDK with its chat part. This takes one to two minutes.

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

This runs the whole program against a pretend version of Gnani's services. **Nothing is sent and nothing is charged.** You don't need a key for this step.

**Windows:**

```powershell
python dry_run.py quickstart.py
```

**Mac:**

```bash
python3 dry_run.py quickstart.py
```

**You should see:**

```text
Question: नमस्ते, एक कप चावल पकाने के लिए कितना पानी डालना चाहिए?
Answer:   एक कप चावल पकाने के लिए दो कप पानी डालना चाहिए।
Saved ...\71-python-sdk-quickstart\out\answer.mp3
[dry run] 3 pretend requests, 47 billable characters. Nothing sent, nothing charged.
```

(On a Mac the folders are separated by `/`.) The question and answer are saved ones from a real run. The pretend voice is a copy of [sample.mp3](sample.mp3), so open `out/answer.mp3` to check that your computer plays it. The next step replaces that file.

### Step 5: Run it for real

**Where to type this:** in the same terminal window as Steps 1 to 4. Check the line still starts with `(.venv)`. If you closed the window, open a new terminal in this folder ([how](#3-a-terminal-open-in-this-folder)) and run [Step 1b](#step-1-make-a-private-python-space) first.

**Windows:**

```powershell
python quickstart.py
```

**Mac:**

```bash
python3 quickstart.py
```

This takes 5 to 9 seconds and costs about ₹0.11. **You should see:**

```text
Question: नमस्ते, एक कप चावल पकाने के लिए कितना पानी डालना चाहिए?
Answer:   एक कप चावल पकाने के लिए दो कप पानी डालना चाहिए।
Saved ...\71-python-sdk-quickstart\out\answer.mp3
```

In English: "Hello, how much water should I add to cook one cup of rice?" and "You should add two cups of water to cook one cup of rice." **Evon can word the answer a little differently each time.**

### Step 6: Listen to your result

Open the `out` folder inside this folder and double-click `answer.mp3`.

**That's the whole SDK in one run.** You can stop here, or see the same thing without Python in Step 7.

### Step 7 (optional): Send the same three requests with cURL

Run these in the same terminal, in this folder. The three together cost about ₹0.11, like one run of the script.

**7a. Load your key from `.env` into this terminal window.** The commands below read it from there, so your key is never typed into a command. It is forgotten when you close the window.

**Windows:**

```powershell
$env:GNANI_API_KEY = (Select-String '^GNANI_API_KEY\s*=[\s"'']*([^\s"'']+)' .env).Matches.Groups[1].Value
```

**Mac:**

```bash
export GNANI_API_KEY="$(grep '^GNANI_API_KEY' .env | cut -d= -f2- | tr -d "\"' \t\r")"
```

**You should see** nothing. That means it worked. Spaces or quotes around the key are left out. If your key is in the main folder's `.env`, write `../.env` in the command instead of `.env`.

> **Windows: type `curl.exe`, not `curl`.** In the PowerShell that comes with Windows, `curl` is a nickname for a different command that doesn't understand these options.

**7b. Transcribe the recording:**

**Windows:**

```powershell
curl.exe "https://api.vachana.ai/stt/v3" -H "X-API-Key-ID: $env:GNANI_API_KEY" -F "audio_file=@question.wav" -F "model=prisma-v3.0" -F "language_code=hi-IN"
```

**Mac:**

```bash
curl "https://api.vachana.ai/stt/v3" -H "X-API-Key-ID: $GNANI_API_KEY" -F "audio_file=@question.wav" -F "model=prisma-v3.0" -F "language_code=hi-IN"
```

**You should see** the same question as in Step 5, after `"transcript"`:

```text
{"success":true,"request_id":"...","transcript":"नमस्ते, एक कप चावल पकाने के लिए कितना पानी डालना चाहिए?","model":"prisma-v3.0",...,"detected_language_code":"hi-IN"}
```

**7c. Get an answer.** [chat.json](chat.json) holds the question and the instruction to Evon:

**Windows:**

```powershell
curl.exe "https://api.vachana.ai/v1/chat/completions" -H "X-API-Key-ID: $env:GNANI_API_KEY" -H "Content-Type: application/json" -d "@chat.json"
```

**Mac:**

```bash
curl "https://api.vachana.ai/v1/chat/completions" -H "X-API-Key-ID: $GNANI_API_KEY" -H "Content-Type: application/json" -d "@chat.json"
```

**You should see** the answer after `"content"`, and the tokens you pay for after `"usage"`:

```text
{"id":"chatcmpl-...","choices":[{"index":0,"finish_reason":"stop","message":{"role":"assistant","content":"एक कप चावल पकाने के लिए दो कप पानी डालना चाहिए।"}}],...,"usage":{"prompt_tokens":70,"completion_tokens":17,"total_tokens":87}}
```

**7d. Speak the answer and save it.** [speak.json](speak.json) holds the text and the voice. `-o` gives the file to save the audio in:

**Windows:**

```powershell
curl.exe -sSf "https://api.vachana.ai/api/v1/tts/inference" -H "X-API-Key-ID: $env:GNANI_API_KEY" -H "Content-Type: application/json" -d "@speak.json" --create-dirs -o out/answer_curl.mp3
```

**Mac:**

```bash
curl -sSf "https://api.vachana.ai/api/v1/tts/inference" -H "X-API-Key-ID: $GNANI_API_KEY" -H "Content-Type: application/json" -d "@speak.json" --create-dirs -o out/answer_curl.mp3
```

In the command, `-sS` hides the progress meter and `-f` prints an error instead of saving it as if it were audio. **You should see** nothing if it worked, and a new file, `out/answer_curl.mp3`. It is the same sentence in the same voice as `answer.mp3`. Two recordings of one sentence are never exactly alike, so the length can differ by a fraction of a second.

> If the Hindi shows as boxes or question marks, the terminal's font has no Hindi letters. The result itself is fine.

## Copy only the piece you need

Each block works on its own, once the SDK is installed and `GNANI_API_KEY` is set in the terminal ([Step 7a](#step-7-optional-send-the-same-three-requests-with-curl)).

**Hindi speech to text:**

```python
from gnani.stt import GnaniSTTClient

result = GnaniSTTClient().transcribe("question.wav", "hi-IN", model="prisma-v3.0")
print(result["transcript"])
```

**Chat:**

```python
from gnani.llm import GnaniLLMClient

chat = GnaniLLMClient().chat.completions.create(
    model="evon-v3.5",
    messages=[{"role": "user", "content": "एक वाक्य में बताइए: चाय में अदरक कब डालें?"}],
    reasoning_effort="none", max_tokens=200)
print(chat.choices[0].message.content)
```

**Text to speech, saved to a file:**

```python
from gnani.tts import AudioConfig, GnaniTTSClient

audio = GnaniTTSClient().synthesize("नमस्ते!", "Avinash", model="timbre-v3.0", language="hi-IN",
                                    audio_config=AudioConfig(container="mp3"), output_file="hello.mp3")
```

`output_file` saves the audio. The same audio also comes back as `audio`, in case you want to send it somewhere instead.

## Make it your own

### Use your own recording

Record a short question on your phone, copy the file into this folder, and put its name after the command:

**Windows:**

```powershell
python quickstart.py my_question.m4a
```

**Mac:**

```bash
python3 quickstart.py my_question.m4a
```

| Rule | Detail |
|---|---|
| Length | Up to **30 seconds** |
| File type | `.wav`, `.mp3`, `.m4a`, `.aac`, `.ogg` or `.flac`. The sample was tested as `.wav` and `.m4a`. |
| Language | Hindi, unless you change `hi-IN` in the program |

For longer recordings, use the SDK's [batch client](https://docs.gnani.ai/python-sdk/speech-to-text-batch).

### Change the voice

Replace `Avinash` in [quickstart.py](quickstart.py) with another Timbre 3 voice, for example `Shivani` or `Kalpana`, with a capital first letter. You can listen to them on the [voices page](https://docs.gnani.ai/api/TTS/available-voices). If the name is wrong, the program stops and lists the right ones. By then Prisma and Evon have already run, which costs about ₹0.03.

### Change how it answers

Edit the sentence that starts `Answer in one short, simple Hindi sentence` in [quickstart.py](quickstart.py). Keep "Write numbers as words" if the answer will be spoken.

> **A recording with only a greeting can get its answer in the wrong language.** "नमस्कार" on its own can be answered in Marathi, which uses the same greeting. Ask a full question.

> **Evon can be wrong.** Don't use its answers for health, money or legal questions without a person checking them.

## If something goes wrong

Once the program is running, a problem prints one line that starts with `Error:`. Find the message you see:

| You see | What it means | How to fix it |
|---|---|---|
| `running scripts is disabled on this system` (Windows) | Windows blocks the activate command by default. | Run `Set-ExecutionPolicy -Scope Process Bypass`, answer `Y`, then run `.venv\Scripts\activate` again. This only affects the window you have open. |
| `python is not recognized` or the Microsoft Store opens (Windows) | Python isn't installed, or "Add python.exe to PATH" wasn't ticked. | Run the Python installer again, choose **Modify**, and tick **Add Python to environment variables**. Then close and reopen the terminal. |
| `command not found: python` (Mac) | A Mac calls it `python3`. | Use the **Mac** boxes in this guide, which all say `python3`. |
| `No module named 'gnani'` or `No module named 'dotenv'` | The add-ons aren't installed, or `(.venv)` isn't active. | Run [Step 1b](#step-1-make-a-private-python-space), then [Step 2](#step-2-install-the-add-ons) again. |
| `gnani.llm needs the 'openai' package` | The SDK was installed without its chat part. | Run [Step 2](#step-2-install-the-add-ons), which installs `gnani-vachana[llm]`. |
| `can't open file ... quickstart.py` | The terminal is in another folder. | Open the terminal in this folder ([how](#3-a-terminal-open-in-this-folder)). |
| `Error: Audio file not found: ...` | The name of your recording is misspelled, or it is in another folder. | Check the name. Windows can hide the ending, so `my_question` may really be `my_question.m4a`. |
| `Error: ... could not be read. It is damaged, or not really a sound file.` | Prisma could not open the recording. Renaming a file to `.wav` doesn't turn it into one. | Play it to check, then record or export it again. |
| `Error: HTTP 400: ... EMPTY_AUDIO` | The file has nothing in it. | Copy it from your phone again. |
| `Error: Set GNANI_API_KEY in your environment or in a .env file.` | The program can't find your key. | Check there is a file named exactly `.env` (not `.env.txt`) in this folder, with your key in it. See [Step 3](#step-3-add-your-api-key). |
| `Error: GNANI_API_KEY should start with vach_ ...` | The key was pasted with something extra in it. The program doesn't show the key. | Copy it again from [app.gnani.ai](https://app.gnani.ai) into `.env`, with nothing else on the line. |
| `Error: HTTP 401: ... INVALID_API_KEY` | The key is mistyped or no longer active. | Copy it again from [app.gnani.ai](https://app.gnani.ai) into `.env`. If you did [Step 7a](#step-7-optional-send-the-same-three-requests-with-curl) earlier, run it again too: a key set in the terminal is used before the one in `.env`. |
| `403` and `SCOPE_NOT_ALLOWED` | Your key can't use Evon. | Ask Gnani to turn on LLM access for your key at [app.gnani.ai](https://app.gnani.ai). |
| `Error: Unsupported audio format ...` | The recording is a type the SDK doesn't take. | Save it as one of the types the message lists. |
| `Error: HTTP 400: ... MAX_AUDIO_DURATION_EXCEEDED` | The recording is longer than 30 seconds. | Use a shorter one, or the [batch client](https://docs.gnani.ai/python-sdk/speech-to-text-batch). |
| `Error: no speech was heard in ...` | The recording is silent or too quiet. | Play it to check, then record again closer to the microphone. |
| `Error: Unsupported voice ...` | The voice name is misspelled. | Copy a name from the list in the message. |
| `Error: HTTP 429: ...` | Too many requests in a short time, or the day's Evon tokens are used up. | Wait a minute. If the message mentions a daily quota, try after midnight, Indian time. |
| `Error: HTTPSConnectionPool(...)` or `Error: Connection error.` | The program can't reach Gnani. | Check your internet connection, VPN or office firewall. |
| `Error: 'charmap' codec can't encode characters ...` (Windows) | You sent the output to a file or another program, and Windows used an old text format. | Run `$env:PYTHONUTF8 = "1"`, then the same command again. |
| `Cannot bind parameter 'Headers'` (Windows) | You typed `curl` instead of `curl.exe`. | Use `curl.exe`, as in the **Windows** boxes. |
| `curl: (22) The requested URL returned error: 401` | The key in this terminal is missing or wrong. | Run [Step 7a](#step-7-optional-send-the-same-three-requests-with-curl) again. |
| `curl: (22) The requested URL returned error: 429` | Too many requests in a short time. No file was saved. | Wait a minute and run it again. |
| `curl: (26) Failed to open/read local data ...` | cURL can't find `question.wav`. | Run it from inside this folder. |
| `.env.txt` instead of `.env` (Windows) | Notepad added `.txt` when saving. | Run `ren .env.txt .env` in the terminal. |

## How it works, in one picture

```mermaid
flowchart LR
  A[question.wav] --> B[Prisma<br/>speech to text]
  B --> C[Evon<br/>writes an answer]
  C --> D[Timbre 3<br/>text to speech]
  D --> E[out/answer.mp3]
```

Reading it left to right:

1. **question.wav** is the recorded question.
2. **Prisma** turns it into Hindi text.
3. **Evon** answers in one sentence.
4. **Timbre 3** reads the answer aloud.
5. **out/answer.mp3** is the file you play.

## For developers: how the code works

Everything is in one file, [quickstart.py](quickstart.py), about 60 lines long. The three SDK calls start at `# 1. Transcribe`. Above them it finds the key and sets up error messages. It doesn't include the shared client that other cookbooks carry, because the SDK does that job.

### Which SDK class does what

The package is `gnani-vachana` on PyPI, but you import it as `gnani`. [docs.gnani.ai](https://docs.gnani.ai/python-sdk/introduction) names it as the official client.

| Step | SDK call | Request it sends | Retries | Timeout |
|---|---|---|---|---|
| Transcribe | `GnaniSTTClient().transcribe()` | `POST /stt/v3` | None | 60 s |
| Chat | `GnaniLLMClient().chat.completions.create()` | `POST /v1/chat/completions` | 2 | 120 s |
| Speak | `GnaniTTSClient().synthesize()` | `POST /api/v1/tts/inference` | None | 60 s |

This is from version 0.13.1. `GnaniLLMClient` is a subclass of `openai.OpenAI`, so all the `openai` options work. **Before you use the speech calls in production, add your own retries** for 429 and 5xx answers.

### Five things to know

- **Name the model.** Without `model`, speech-to-text uses the older Prisma v2.5, and `synthesize()` uses Timbre v2.5, which has different voices.
- **Turn Evon's thinking off** with `reasoning_effort="none"`. Otherwise it thinks first, which counts towards `max_tokens` and can leave the answer empty.
- **The SDK logs to the terminal** at `INFO` level. The `logging.getLogger("gnani")` line hides that. Delete it to see a request id for each speech call, which Gnani support can trace.
- **The key is cleaned and checked before use.** Python's `requests` rejects a header with a stray space and repeats the whole value in its error, which would print the key. `show_error()` also removes the key from any message.
- **`sys.excepthook = show_error` prints one line instead of a traceback.** Delete that line while you develop, but then a traceback can show more than you want to share.

### Why the cURL bodies are in files

Windows PowerShell 5.1 strips the double quotes from JSON typed into a command, and PowerShell and bash quote differently. `-d "@chat.json"` avoids both problems and keeps the Hindi in UTF-8. The quotes around `"@chat.json"` matter in PowerShell, where a bare `@` has its own meaning. [chat.json](chat.json) and [speak.json](speak.json) match what the script sends, except that the SDK also spells out the default audio settings.

### Versions

| Package | Tested version | Licence |
|---|---|---|
| `gnani-vachana` | 0.13.1 | MIT |
| `openai` (added by `[llm]`) | 3.45.0 | Apache-2.0 |
| `requests`, `websockets` (added by the SDK) | 2.34.2, 17.4 | Apache-2.0, BSD-3-Clause |
| `python-dotenv` | 1.2.4 | BSD-3-Clause |

The SDK asks for Python 3.9 or newer and lists 3.9 to 3.13. This cookbook was run on 3.14.

### Command-line options

| Option | Default | Meaning |
|---|---|---|
| first argument | `question.wav` | The recording to transcribe |

The program can be run from any folder. The sample recording and `out/` are found next to it, and the recording you name is found from the folder your terminal is in.

The key comes from the terminal, else this folder's `.env`, else the `.env` in the folder above. `python test_quickstart.py` checks this for free.

## Privacy

A recording of a person's voice is personal data, and the program sends it to Gnani. Ask before you record someone, and delete recordings you no longer need. Keep `.env` private and never commit it.

## Cost

You pay for three things in each run:

- **Prisma: the recording.** The sample is 4.72 seconds.
- **Evon: the answer.** 70 input and 17 output tokens (tokens are the small pieces of text an AI model is billed by).
- **Timbre 3: the spoken answer.** 47 characters.

| Service | What it does here | Price | This run |
|---|---|---|---|
| Prisma (`prisma-v3.0`, REST) | Hears the question | ₹20 per hour of audio | ₹0.026 |
| Evon (`evon-v3.5`) | Writes the answer | Per 1 million tokens: ₹14 input, ₹55 output, ₹4 cached input | ₹0.002 |
| Timbre 3 (`timbre-v3.0`) | Speaks the answer | ₹18 per 10,000 characters | ₹0.085 |

That is about ₹0.11 in total, and the three cURL commands cost about the same again. Free and Pay-as-you-go keys also have a limit of [100,000 Evon tokens a day](https://docs.gnani.ai/api/LLM/limits).

Rates are from [app.gnani.ai](https://app.gnani.ai) as of 25 Nov 2026, without GST, and can change, so check there before you plan a budget.

> **Last tested:** 24 Dec 2026 with `prisma-v3.0`, `evon-v3.5` and `timbre-v3.0`, `gnani-vachana` 0.13.1, Python 3.14, on Windows 11 with PowerShell 5.1. The Mac commands were run in bash on Windows, not on a Mac or on Linux. No native speaker has checked the Hindi yet.

## Next steps

Other Gnani cookbooks that build on this one:

- **Swap OpenAI for Gnani Evon**, if you already have code written for OpenAI
- **Few-minute recordings transcribed in seconds**, for recordings longer than 30 seconds
- **Live translator in your own voice**, for speech that is handled while someone is still talking

<details>
<summary><strong>Full script</strong> (the whole of quickstart.py, for reading on the web)</summary>

```python quickstart.py
"""Hindi speech to text, chat and text to speech with the Gnani Python SDK.

    python quickstart.py                   # uses question.wav
    python quickstart.py my_question.wav   # uses your own recording, up to 30 seconds
"""
import logging
import os
import sys
from pathlib import Path

from dotenv import dotenv_values
from gnani.llm import GnaniLLMClient
from gnani.stt import GnaniSTTClient
from gnani.tts import AudioConfig, GnaniTTSClient

HERE = Path(__file__).resolve().parent
recording = sys.argv[1] if len(sys.argv) > 1 else HERE / "question.wav"

# Your key: from this terminal, else the .env file in this folder, else the one in the main folder
places = [os.environ, dotenv_values(HERE / ".env"), dotenv_values(HERE.parent / ".env")]
keys = [(place.get("GNANI_API_KEY") or "").strip("\"' \t\r\n") for place in places]
key = next(filter(None, keys), "")
if not key:
    sys.exit("Error: Set GNANI_API_KEY in your environment or in a .env file.")
if not (key.startswith("vach_") and key.isascii() and key.isprintable() and " " not in key):
    sys.exit("Error: GNANI_API_KEY should start with vach_ and have no spaces or extra characters.")
os.environ["GNANI_API_KEY"] = key  # where the SDK looks for it


def show_error(kind, err, trace):
    """Print one line instead of a traceback, and never the key."""
    message = str(err).replace(key, "[your key]")
    if "AUDIO_CONVERSION_ERROR" in message:  # Prisma adds about 40 lines of converter output to this one
        message = f"{recording} could not be read. It is damaged, or not really a sound file."
    print("Error:", message, file=sys.stderr)


sys.excepthook = show_error
logging.getLogger("gnani").setLevel("CRITICAL")  # hides the SDK's own progress lines

# 1. Transcribe: speech to text with Prisma
question = GnaniSTTClient().transcribe(recording, "hi-IN", model="prisma-v3.0")["transcript"]
if not question:
    sys.exit(f"Error: no speech was heard in {recording}")
print("Question:", question)

# 2. Chat: an answer from Evon
chat = GnaniLLMClient().chat.completions.create(
    model="evon-v3.5",
    messages=[{"role": "system", "content": "Answer in one short, simple Hindi sentence. Write numbers as words."},
              {"role": "user", "content": question}],
    reasoning_effort="none", temperature=0, max_tokens=200)
answer = chat.choices[0].message.content
print("Answer:  ", answer)

# 3. Speak: text to speech with Timbre 3
saved = HERE / "out" / "answer.mp3"
GnaniTTSClient().synthesize(answer, "Avinash", model="timbre-v3.0", language="hi-IN",
                            audio_config=AudioConfig(container="mp3"), output_file=saved)
print("Saved", saved)
```

</details>
