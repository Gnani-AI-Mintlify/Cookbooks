# Live translator in your own voice

> **Reading this in VS Code, Notepad or TextEdit?** You're looking at the raw text, full of symbols like `#`, `**`, `|` and `` ``` ``. In **VS Code**, press **Ctrl + Shift + V** (Mac: **Cmd + Shift + V**) to see the formatted page, with real headings, bold text, tables and clickable links. On GitHub the page is formatted automatically.

A real-time voice translator for Hindi and other Indian languages: you speak Tamil, and the other person hears each sentence in Hindi, about two seconds later in a ready-made voice or about three in a copy of your own.

> **Hear the result first:** open [sample.mp3](sample.mp3). It is 48 seconds. Karthik from Madurai asks for a hotel room in Jaipur in Tamil, five sentences, and after each one you hear the Hindi at the moment it really came, in the stock voice Shubham. When Karthik starts again quickly, the two overlap for a moment. The last 3 seconds are his taxi sentence in Hindi again, this time in his cloned voice.

| | |
|---|---|
| **Time needed** | About 25 minutes the first time |
| **Cost** | About ₹0.80 to run the sample (43.6 seconds of audio, 285 characters and 1,466 Evon tokens). The test in [Step 4](#step-4-test-it-for-free) is free. |
| **Difficulty** | Advanced. No coding, but it uses live connections, a web page and, if you want it, voice cloning. |
| **Language of the sample** | Tamil in, Hindi out. See [Which languages does this work with?](#which-languages-does-this-work-with) |
| **What else you need** | Nothing for the first run. Later: a web browser, a microphone, and headphones if you have them. |

## Contents

1. [What this does, in plain words](#what-this-does-in-plain-words)
2. [Which languages does this work with?](#which-languages-does-this-work-with)
3. [What's in this folder](#whats-in-this-folder)
4. [Before you start (one time only)](#before-you-start-one-time-only)
5. [How to copy the commands in this guide](#how-to-copy-the-commands-in-this-guide)
6. [Run it, step by step](#run-it-step-by-step)
7. [Make it your own](#make-it-your-own)
8. [Tips for a real conversation](#tips-for-a-real-conversation)
9. [If something goes wrong](#if-something-goes-wrong)
10. [How it works, in one picture](#how-it-works-in-one-picture)
11. [For developers: how the code works](#for-developers-how-the-code-works)
12. [Consent, safety and privacy](#consent-safety-and-privacy)
13. [Cost](#cost)
14. [Next steps](#next-steps)

## What this does, in plain words

It is an interpreter that sits between two people who don't share a language. In the sample, **Karthik** has come from Madurai to Jaipur with his mother. He speaks Tamil. The person at the hotel desk understands Hindi. Karthik says one sentence and pauses, and the desk hears it in Hindi.

**You give it two things:**

| What | What's in it | Example |
|---|---|---|
| **Your voice** | Speech in your language, from a recording or a microphone. | `ஒரு அறைக்கு இரண்டாயிரத்து நானூறு ரூபாய் என்று இணையதளத்தில் பார்த்தேன், சரியா?` |
| **A settings file** ([translator.json](translator.json)) | Which language you speak, which one the other person hears, the voice, and how to spell names. | `"speak": "ta-IN", "hear": "hi-IN"` |

**Then, for every sentence:**

| Step | What happens | Which Gnani service does it |
|---|---|---|
| 1. Hear | Your speech is written down as soon as you pause. | **Prisma**, Gnani's speech-to-text service (it turns speech into written text) |
| 2. Translate | The sentence is turned into Hindi, and checked. | **Evon**, Gnani's AI writing model |
| 3. Speak | The Hindi is spoken, and starts playing before the whole sentence is ready. | **Timbre 3**, Gnani's text-to-speech service (it turns written text into speech), or **voice cloning**, which does the same in a copy of your voice |

**A wrong translation is held back.** The program compares the numbers you said with the numbers in the translation, checks that questions stay questions and statements stay statements, that nothing big is missing, and that the alphabet is right. If a check fails twice, the other person hears nothing for that sentence, and the page asks you to say it again. A wrong price is worse than a short silence.

**You start with a ready-made voice.** Your own voice is an extra step, and only works with a recording in which you say that you allow it.

**You get:**

| You get | What it is |
|---|---|
| The live translation | Played in the web page while you talk |
| `conversation.wav` | The speaker and the translation together, with the real delays (recordings only) |
| `translation.wav` | Only the translated speech |
| `sentences.md` | Every sentence in both languages, and how many seconds each one took |

The delay is measured for every sentence and split into its parts, so you can see what to change when it feels slow.

## Which languages does this work with?

You choose the two languages in [translator.json](translator.json). The words come from what you say, and Evon writes the translation.

| Set `speak` to | Set `hear` to | What to expect |
|---|---|---|
| `ta-IN` (Tamil) | `hi-IN` (Hindi) | **Recommended.** This is what the sample uses and what was tested, in the stock voice and in the cloned voice. |
| `hi-IN` | `ta-IN` | **Tested briefly:** three short sentences in the stock voice Chetana, on the page from [Step 8](#step-8-speak-into-it-yourself). This is the way back, for the other person's answers. Not tested in a cloned voice. |
| Any two of `hi-IN`, `ta-IN`, `te-IN` (Telugu), `kn-IN` (Kannada), `ml-IN` (Malayalam), `mr-IN` (Marathi), `bn-IN` (Bengali), `gu-IN` (Gujarati), `pa-IN` (Punjabi), `en-IN` (Indian English) | | **Not tested.** The program knows their alphabets and accepts them. Try a few sentences with someone who speaks both. |

**It translates one way at a time.** For the answers, stop, swap `speak` and `hear`, and start again, or run it on a second laptop with the languages swapped.

**Why Tamil to Hindi?** The two languages are far apart in words, grammar and alphabet, so it's a hard, honest test. It's also a common need for families travelling from Tamil Nadu to the north.

**Why does it ask if the speaker is a man or a woman?** In Tamil, "I am speaking" is the same for everyone. In Hindi it is `बोल रहा हूँ` for a man and `बोल रही हूँ` for a woman. Set `speaker_is` so the Hindi is right.

## What's in this folder

| File | What it is | Do you need to change it? |
|---|---|---|
| [translate_live.py](translate_live.py) | **The program itself.** You run this. | No |
| [translator.html](translator.html) | **The web page** with the microphone button. You open it at `http://127.0.0.1:8765` in [Step 8](#step-8-speak-into-it-yourself). | No |
| [translator.json](translator.json) | **The settings:** languages, voice and names. | **Yes**, for your own conversation ([how](#change-the-languages-voice-and-names)) |
| [consent.json](consent.json) | **The consent record** for the sample's cloned voice. | Only to clone your own voice ([how](#use-your-own-voice)) |
| [dry_run.py](dry_run.py) | **The free tester.** Runs the program against a pretend Gnani service, so nothing is charged ([Step 4](#step-4-test-it-for-free)). | No |
| `sample_speaker/` | **Karthik's recordings:** [speech.wav](sample_speaker/speech.wav) (his five sentences) and [consent.wav](sample_speaker/consent.wav) (he allows the copy of his voice). Karthik is the Timbre 3 voice Prakash, not a real person. | No |
| [sample_speaker.json](sample_speaker.json) | The words Karthik says, used to make those recordings. | No, unless you want a different sample ([how](#change-the-sample-speaker)) |
| [sample_translations.json](sample_translations.json) | Evon's translations from a real run, saved so you can replay them for free. | No |
| [.env.example](.env.example) | **A template for your private API key** and the Evon settings. You copy it to a file called `.env`. | **Yes, once** ([Step 3](#step-3-add-your-api-key)) |
| [requirements.txt](requirements.txt) | The list of Python add-ons this program needs. | No |
| [sample.mp3](sample.mp3) | What the result sounds like, so you know what to expect. | No |
| `out/` | Appears after your first run. Your results are saved here. | No |
| `.venv/` | Appears after [Step 1](#step-1-make-a-private-python-space). Python's private copy of the add-ons. | No |

**Everything you need is in this folder.** You don't need any other folder or download besides Python, the add-ons from [Step 2](#step-2-install-the-add-ons) and your API key.

## Before you start (one time only)

You need three things. If you have already done this for another cookbook, skip to [How to copy the commands](#how-to-copy-the-commands-in-this-guide).

### 1. Python 3.11 or newer

Python is the language this program is written in.

- **Windows:** download it from [python.org/downloads](https://www.python.org/downloads/). When the installer opens, **tick "Add python.exe to PATH"** at the bottom before you click **Install**.
- **Mac:** download it from [python.org/downloads](https://www.python.org/downloads/) and run the installer.

### 2. A Gnani API key, with LLM access

This is a password that lets the program use Gnani's services and bills your account. Sign up at [app.gnani.ai](https://app.gnani.ai) and copy your key. It starts with `vach_`.

Your key needs **LLM access**, so it can use Evon. If you're not sure, the program tells you on the first real run (see [If something goes wrong](#if-something-goes-wrong)). The free test in [Step 4](#step-4-test-it-for-free) doesn't need it.

### 3. A terminal open in this folder

A **terminal** is a window where you type commands.

- **Windows:** open this folder (`65-live-voice-translator`) in File Explorer. Click the address bar at the top, type `powershell` and press **Enter**. A blue or black window opens, already inside this folder.
- **Mac:** in Finder, right-click this folder and choose **Services > New Terminal at Folder**. (If you don't see it, open the **Terminal** app, type `cd ` with a space after it, drag this folder into the window, and press **Enter**.)

**Keep this window open.** Every command in this guide is typed into it.

> **Mac only:** keep this folder somewhere like a `Projects` folder in your home folder, not in Downloads, Desktop or Documents. macOS can block Python from reading files in those three.

### 4. Later: a microphone and a web browser

Step 8 uses the microphone built into your laptop, or a headset, in Chrome, Edge, Firefox or Safari. Headphones help, because then the microphone can't hear the translation. **You don't need any of this for the first run.**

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

This runs the whole program against a pretend version of Gnani's services. **Nothing is sent and nothing is charged.** It tells you how many characters and seconds a real run would bill. It takes about 50 seconds, because the recording is played at the speed it was spoken.

**Windows:**

```powershell
python dry_run.py translate_live.py translate --no-llm --out out/test
```

**Mac:**

```bash
python3 dry_run.py translate_live.py translate --no-llm --out out/test
```

**You should see** five sentences, then a summary:

```text
speech.wav: 42.6 s of Tamil, streamed at real speed. The listener hears Hindi in the stock voice Shubham.
  1  यह ड्राई रन का नमूना ट्रांसक्रिप्ट है।
     नमस्ते, मैं मदुरै से कार्तिक बोल रहा हूँ।
     heard 0.7s after the speaker stopped: words 0.6 + translation 0.0 + first sound 0.0 + queue 0.1
  2  यह ड्राई रन का नमूना ट्रांसक्रिप्ट है।
     आज रात ठहरने के लिए हमें दो कमरे चाहिए।
     heard 0.7s after the speaker stopped: words 0.6 + translation 0.0 + first sound 0.0 + queue 0.1
  ...
5 of 5 sentences spoken. Delay: median 0.7 s, longest 0.7 s.
Saved conversation.wav, translation.wav, sentences.md and translations.json to out\test. Billable characters: 285. Prisma audio: 43.6 s. Evon: 0 call(s), 0 tokens
[dry run] 6 request(s), 285 billable characters, 43.6 s of audio streamed to Prisma
```

(On a Mac the folder is shown as `out/test`.)

The recordings it saves have beeps instead of Hindi speech. The pretend Prisma can't understand words, so it writes the same Hindi placeholder sentence for everything (`यह ड्राई रन का नमूना ट्रांसक्रिप्ट है।`, "this is a dry run sample transcript"). The delays are much shorter than real ones, because nothing travels over the internet. **That's expected.**

> **Always keep `--no-llm` in a test run.** Without it, the test asks the real Evon, and Evon is billed.

### Step 5: Run it for real

**Where to type this:** in the same terminal window as Steps 1 to 4. Check the line still starts with `(.venv)`. If you closed the window, open a new terminal in this folder ([how](#3-a-terminal-open-in-this-folder)) and run [Step 1b](#step-1-make-a-private-python-space) first.

**Windows:**

```powershell
python translate_live.py translate
```

**Mac:**

```bash
python3 translate_live.py translate
```

This takes about 50 seconds and costs about ₹0.80. **You should see** each sentence appear shortly after it is spoken:

```text
speech.wav: 42.6 s of Tamil, streamed at real speed. The listener hears Hindi in the stock voice Shubham.
  1  வணக்கம், நான் மதுரையிலிருந்து கார்த்திக் பேசுகிறேன்.
     नमस्ते, मैं मदुरै से कार्तिक बोल रहा हूँ।
     heard 2.0s after the speaker stopped: words 1.0 + translation 0.6 + first sound 0.3 + queue 0.1
  2  இன்று இரவு தங்குவதற்கு எங்களுக்கு இரண்டு அறைகள் வேண்டும்.
     आज रात ठहरने के लिए हमें दो कमरे चाहिए।
     heard 1.5s after the speaker stopped: words 1.0 + translation 0.3 + first sound 0.1 + queue 0.1
  ...
5 of 5 sentences spoken. Delay: median 1.8 s, longest 2.0 s.
Saved conversation.wav, translation.wav, sentences.md and translations.json to ...\out. Billable characters: 285. Prisma audio: 43.6 s. Evon: 5 call(s), 1466 tokens
```

**How to read the timing line:**

| Part | What it means |
|---|---|
| `heard 2.0s after the speaker stopped` | What the other person feels: from the end of the Tamil to the start of the Hindi. |
| `words` | Waiting 0.6 s to be sure the sentence is over, then Prisma writing it down. |
| `translation` | Evon translating it, and the checks. |
| `first sound` | Until the first piece of Hindi speech arrives. |
| `queue` | Waiting for the sentence before to finish playing, plus 0.1 s that the player keeps in hand. |

**How good is the Hindi?** On this run it is clear and polite, all five sentences keep their meaning, and every number is right. Three things to know before you depend on it:

- **Some sentences are refused.** Now and then Evon sends back only the number ("850" for "the taxi fare is 850 rupees"), writes a time in words, or repeats the original. The program asks once more, which adds about a second. If the second try is also wrong, **the other person hears nothing**, the terminal shows `NOT SPOKEN:` and the page shows "Not spoken: ... Please say it again." Short sentences with a price, time or room number are the most likely to be refused.
- **A wrong or missing word can get through.** The checks look at numbers, questions, length and alphabet, not at meaning. "It will be 850 rupees", without "the taxi fare", is just long enough to pass. In the Hindi to Tamil test, "breakfast" came out as `சாப்பாடு` ("meal"), and the Tamil word `கூட்டம்` can mean "meeting" or "crowd".
- **Evon's wording varies between runs.** Have someone who speaks both languages check a few of your own sentences.

### Step 6: Listen to your result

Open the `out` folder inside this folder. You'll find:

| File | What it is | How to open it |
|---|---|---|
| `conversation.wav` | Karthik and the Hindi together, as someone in the room would hear them. | Double-click to play. |
| `translation.wav` | Only the Hindi, one sentence after another. | Double-click to play. |
| `sentences.md` | Both languages side by side, with the delays. | Any text editor. It looks best in VS Code (press **Ctrl + Shift + V**, or **Cmd + Shift + V** on a Mac, to see it formatted). |
| `translations.json` | Evon's translations, so a run can be repeated without Evon. | Any text editor |

The start of `sentences.md`, with three columns left out:

```text
5 of 5 sentences spoken. Delay: median 1.8 s, longest 2.0 s.

| | Tamil (what Prisma heard) | Hindi (what was spoken) | Delay | ...
| 1 | வணக்கம், நான் மதுரையிலிருந்து கார்த்திக் பேசுகிறேன். | नमस्ते, मैं मदुरै से कार्तिक बोल रहा हूँ। | 2.0 s | ...
| 2 | இன்று இரவு தங்குவதற்கு எங்களுக்கு இரண்டு அறைகள் வேண்டும். | आज रात ठहरने के लिए हमें दो कमरे चाहिए। | 1.5 s | ...
```

> If the Tamil or Hindi text looks like strange symbols in Notepad, open the file in VS Code instead. The file itself is fine.

### Step 7: Hear it in the speaker's own voice

**Voice cloning** makes a computer voice that sounds like one person, from a short recording of them. This step clones the sample speaker. He is a computer voice himself, so you can try it without anyone's permission.

**7a. Clone the voice.** The program first checks [consent.json](consent.json), then listens to [consent.wav](sample_speaker/consent.wav) for the words that give permission. **If they aren't there, it stops and nothing is cloned.**

**Windows:**

```powershell
python translate_live.py clone
```

**Mac:**

```bash
python3 translate_live.py clone
```

**You should see:**

```text
  consent    heard in consent.wav (15.5 s): என் பெயர் கார்த்திக். இந்த மொழிபெயர்ப்பு கருவி என் குரலை நகலெடுத்து நா...
  voice      saved to ...\out\my_voice.json. Keep this file private: anyone who has it can speak in this voice.
  test clip  ...\out\my_voice_test.wav, voice match 0.81 of 1 (sounds like the recording)
Cloned. Billable characters: 53. Prisma audio: 15.5 s
```

Play `my_voice_test.wav` in the `out` folder. **Voice match** compares the test clip with the recording: near 1 is the same voice, and below 0.70 the program tells you to record again.

**7b. Run the sample again in that voice.** `--no-llm` replays the translations that come with this cookbook, so only the voice changes:

**Windows:**

```powershell
python translate_live.py translate --my-voice out/my_voice.json --no-llm --out out/cloned
```

**Mac:**

```bash
python3 translate_live.py translate --my-voice out/my_voice.json --no-llm --out out/cloned
```

**You should see** the same kind of lines, with a longer delay:

```text
speech.wav: 42.6 s of Tamil, streamed at real speed. The listener hears Hindi in the speaker's cloned voice.
  1  வணக்கம், நான் மதுரையிலிருந்து கார்த்திக் பேசுகிறேன்.
     नमस्ते, मैं मदुरै से कार्तिक बोल रहा हूँ।
     heard 2.4s after the speaker stopped: words 1.0 + translation 0.0 + first sound 1.3 + queue 0.1
  2  இன்று இரவு தங்குவதற்கு எங்களுக்கு இரண்டு அறைகள் வேண்டும்.
     आज रात ठहरने के लिए हमें दो कमरे चाहिए।
     heard 2.4s after the speaker stopped: words 1.1 + translation 0.0 + first sound 1.3 + queue 0.1
  ...
5 of 5 sentences spoken. Delay: median 2.8 s, longest 3.6 s.
Saved conversation.wav, translation.wav, sentences.md and translations.json to out\cloned. Billable characters: 285. Prisma audio: 43.6 s. Evon: 0 call(s), 0 tokens
```

**The cloned voice is slower to start.** On this run its first sound took 1.3 to 2.5 seconds, against 0.1 to 0.3 for the stock voice. So the Hindi came 2.8 seconds after the speaker stopped, even with no translation to wait for. With Evon it takes about half a second more. For a quick back-and-forth, use the stock voice.

### Step 8: Speak into it yourself

This opens the same translator as a web page on your own computer.

**Windows:**

```powershell
python translate_live.py serve
```

**Mac:**

```bash
python3 translate_live.py serve
```

**You should see:**

```text
Open http://127.0.0.1:8765 in your browser. The voice is the stock voice Shubham. Press Ctrl+C here to stop.
```

1. Open [http://127.0.0.1:8765](http://127.0.0.1:8765) in your browser.
2. Press **Play the sample** first. You hear only the Hindi, a couple of seconds behind each Tamil sentence that appears on the page.
3. Press **Use my microphone** and allow the microphone when the browser asks. **From here on, you pay for every second until you press Stop.**
4. Say one sentence in Tamil, then pause. The Hindi plays from your speakers, and both languages appear on the page.
5. Tick **I'm wearing headphones** only if you are. Without headphones, the microphone is switched off while the Hindi plays. Otherwise the translator would hear its own voice.
6. Press **Stop** when you finish. In the terminal, press **Ctrl + C** to close the program.

To use a cloned voice here, add `--my-voice out/my_voice.json` to the command. A microphone session stops by itself after 14 minutes; press the button again to go on. Your microphone's sound is not saved.

> **To try the page for free,** put `dry_run.py` in front and add `--no-llm`: `python dry_run.py translate_live.py serve --no-llm` (on a Mac, `python3`). You hear beeps.

### Step 9 (optional): Run it without Evon

`--no-llm` replays the translations saved in [sample_translations.json](sample_translations.json), in order. It works only with the sample recording, and costs about ₹0.75: Prisma and the voice.

**Windows:**

```powershell
python translate_live.py translate --no-llm
```

**Mac:**

```bash
python3 translate_live.py translate --no-llm
```

### Step 10 (optional): Make the sample recordings again

You only need this if you change [sample_speaker.json](sample_speaker.json). It costs about ₹1.05 (584 characters). It goes to a new folder, because the program won't replace the sample that comes with this cookbook unless you add `--force`.

**Windows:**

```powershell
python translate_live.py make-sample --out out/my_speaker
```

**Mac:**

```bash
python3 translate_live.py make-sample --out out/my_speaker
```

## Make it your own

### Change the languages, voice and names

Open [translator.json](translator.json) in any text editor (Notepad, TextEdit, VS Code), change it and save.

> **Save it as plain text, UTF-8.** Notepad and VS Code do this by default. **In TextEdit (Mac), first choose Format > Make Plain Text**, or the program can't read the file.

| Setting | What it means | Example from the sample |
|---|---|---|
| `speak` | **Needed.** The language you speak. | `"ta-IN"` |
| `hear` | **Needed.** The language the other person hears. | `"hi-IN"` |
| `speaker_is` | **Needed.** `"man"` or `"woman"`, for the right Hindi verb endings. | `"man"` |
| `stock_voice` | **Needed.** One of [the 13 voices](#the-13-voices). | `"Shubham"` |
| `topic` | Optional. What the conversation is about, in English letters. It helps Prisma choose between words that sound alike. | `"A guest from Madurai checking in at a hotel in Jaipur"` |
| `names` | Optional. Names you will say, and how to write each in the other language. Prisma listens for the left side, and Evon writes the right side. | `"மதுரை": "मदुरै"` |

#### Example: what each line does

The left side is exactly what's in [translator.json](translator.json). The right side (after `->`) is an explanation and is **not** part of the file.

```text
{
  "speak": "ta-IN",               -> you talk in Tamil
  "hear": "hi-IN",                -> they hear Hindi
  "speaker_is": "man",            -> बोल रहा हूँ, not बोल रही हूँ
  "stock_voice": "Shubham",       -> used until you add your own voice
  "topic": "A guest from ...",    -> a hint for Prisma
  "names": {
    "கார்த்திக்": "कार्तिक",          -> comma, because another name follows
    "மதுரை": "मदुरै"               -> no comma after the last one
  }
}
```

#### A blank template to start from

```json
{
  "speak": "ta-IN",
  "hear": "hi-IN",
  "speaker_is": "woman",
  "stock_voice": "Chetana",
  "topic": "WHAT YOU WILL TALK ABOUT, IN ENGLISH",
  "names": {
    "YOUR NAME IN TAMIL": "YOUR NAME IN HINDI"
  }
}
```

**A missing comma is the most common mistake.** Every line needs one except the last line inside each `{ }`.

#### Check your settings for free

Save your file as `my_translator.json`, then:

**Windows:**

```powershell
python dry_run.py translate_live.py translate --settings my_translator.json --no-llm --out out/test
```

**Mac:**

```bash
python3 dry_run.py translate_live.py translate --settings my_translator.json --no-llm --out out/test
```

Then use it with `serve`, the same way: `--settings my_translator.json`.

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

You can listen to the voices in the Gnani docs at [docs.gnani.ai](https://docs.gnani.ai). Pick one that suits the speaker, so the other person can tell who is talking.

### Use your own voice

**Only ever clone your own voice, or the voice of someone who has agreed and records the statement themselves.** The recording is both the permission and the voice sample.

1. **Record the statement.** In a quiet room, read this aloud at your normal pace, with your own name. It must last **5 to 30 seconds**; about 15 is good.

   > **Tamil:** என் பெயர் [பெயர்]. இந்த மொழிபெயர்ப்புக் கருவி என் குரலை நகலெடுத்து, நான் பேசும் வார்த்தைகளை இந்தியில் பேசுவதற்கு நான் அனுமதி தருகிறேன். வேறு எந்தப் பயன்பாட்டுக்கும் என் குரலைப் பயன்படுத்தக் கூடாது.
   >
   > **English meaning:** My name is [name]. I allow this translation tool to copy my voice and speak my words in Hindi. My voice must not be used for anything else.

2. **Save it as a WAV file** in this folder, for example `my_consent.wav`. A phone recording can be converted with ffmpeg (free), the same command on Windows and Mac:

   ```text
   ffmpeg -i my_consent.m4a -ac 1 -ar 44100 my_consent.wav
   ```

3. **Copy [consent.json](consent.json)** to `my_consent.json` and fill it in:

   | Field | What it means | Checked by the program? |
   |---|---|---|
   | `speaker` | Your full name. | Shown in messages |
   | `recorded_on`, `allowed_use` | For your records. | No |
   | `reference_file` | The recording's name, in the same folder. | **Yes**, must be 5 to 30 s |
   | `allowed_languages` | The languages your voice may speak. | **Yes**, on every run |
   | `expires_on` | The last day the permission holds, year-month-day. A few months is sensible. The sample's date is far away only because its speaker isn't real. | **Yes**, on every run |
   | `statement_language` | The language you read the statement in. | Used by Prisma |
   | `statement_must_include` | Words Prisma must hear: your name and "permission" (`அனுமதி`), as you say them. | **Yes**, or nothing is cloned |

4. **Clone it, and listen to the test clip:**

   **Windows:**

   ```powershell
   python translate_live.py clone --consent my_consent.json --out out/my_voice.json
   ```

   **Mac:**

   ```bash
   python3 translate_live.py clone --consent my_consent.json --out out/my_voice.json
   ```

5. **Use it:**

   **Windows:**

   ```powershell
   python translate_live.py serve --my-voice out/my_voice.json
   ```

   **Mac:**

   ```bash
   python3 translate_live.py serve --my-voice out/my_voice.json
   ```

**To stop using your voice,** delete `my_voice.json` and the recording. The program keeps the voice only in that file.

### Translate your own recording

Give `translate` any 16-bit WAV at 8,000, 16,000, 44,100 or 48,000 Hz. To convert one, the same command on Windows and Mac:

```text
ffmpeg -i my_speech.m4a -ac 1 -ar 16000 my_speech.wav
```

**Windows:**

```powershell
python translate_live.py translate --audio my_speech.wav --out out/my_speech
```

**Mac:**

```bash
python3 translate_live.py translate --audio my_speech.wav --out out/my_speech
```

### Change the sample speaker

Edit the sentences in [sample_speaker.json](sample_speaker.json), then run [Step 10](#step-10-optional-make-the-sample-recordings-again).

| Field | What it means |
|---|---|
| `voice`, `language` | Who plays the speaker, and in which language. |
| `gap_s` | How many seconds the speaker waits after each sentence. |
| `lines` | The sentences. Numbers are written as words, the way people say them. |
| `consent` | The permission statement, saved as `consent.wav`. |

You can put these 13 audio tags in the lines, for example `<excited>` before a sentence. They aren't used in the sample, and are **not tested** here. Any other tag stops the program before anything is charged.

`<giggle>` `<laugh>` `<sigh>` `<exhales>` `<sniffles>` `<yawns>` `<coughs>` `<clears throat>` `<whispers>` `<shouting>` `<excited>` `<slow>` `<pauses>`

### Use another AI model instead of Evon

Any AI service with an "OpenAI-compatible" connection works without changing code. In `.env`, set `LLM_BASE_URL` and `LLM_MODEL` to that service's address and model, and put its key in `LLM_API_KEY`. If the model rejects the thinking setting, add an empty `LLM_REASONING_EFFORT=` line. Your Gnani key is never sent to another provider. Other models are **not tested** with this cookbook.

## Tips for a real conversation

- **One sentence, then pause.** The pause tells the translator you have finished. Someone who talks without stopping is translated in pieces of about 12 seconds, which can cut a sentence in half.
- **Wait for the translation to finish.** With the sample's 4.5-second gaps, some Hindi sentences run into the next Tamil one.
- **If it cuts your sentences in two, add `--silence-ms 900`.** The normal value is 600, in thousandths of a second. A higher number adds the same amount to every delay. A lower one is faster and cuts more often.
- **Put names in `names`.** Prisma and Evon both do better with the exact spelling.
- **Say prices and times clearly.** Prisma writes most numbers as digits (`2,400`), which is what makes the number check possible. When it writes them as words (`ஆறு மணி முப்பது நிமிடம்`), the check can't see them, so look at the page.
- **For a video call,** the sound has to reach the meeting. Share your computer's sound in the meeting app, or use a virtual audio cable. This is **not tested**.

## If something goes wrong

The program checks your files before it sends anything, so most mistakes cost nothing. Find the message you see:

| You see | What it means | How to fix it |
|---|---|---|
| `running scripts is disabled on this system` (Windows) | Windows blocks the activate command by default. | Run `Set-ExecutionPolicy -Scope Process Bypass`, answer `Y`, then run `.venv\Scripts\activate` again. This only affects the window you have open. |
| `python is not recognized` or the Microsoft Store opens (Windows) | Python isn't installed, or "Add python.exe to PATH" wasn't ticked. | Run the Python installer again, choose **Modify**, and tick **Add Python to environment variables**. Then close and reopen the terminal. |
| `command not found: python` (Mac) | A Mac calls it `python3`. | Use the **Mac** boxes in this guide, which all say `python3`. |
| `No module named 'dotenv'` (or `'requests'`, `'openai'`, `'websockets'`, `'aiohttp'`) | The add-ons aren't installed, or `(.venv)` isn't active. | Run [Step 1b](#step-1-make-a-private-python-space), then [Step 2](#step-2-install-the-add-ons) again. |
| `Error: Set GNANI_API_KEY in your environment or in a .env file.` | The program can't find your key. | Check there is a file named exactly `.env` (not `.env.txt`) in this folder, with your key in it. See [Step 3](#step-3-add-your-api-key). |
| `Error: GNANI_API_KEY should start with vach_...` | The key was pasted with extra characters. | Open `.env` and make sure the line is `GNANI_API_KEY=vach_...` with no quotes or spaces. |
| `Timbre API returned 401` or `403` | The key is wrong or has expired. | Copy a fresh key from [app.gnani.ai](https://app.gnani.ai). |
| `Error: Prisma returned 401: ...` or `Error: Prisma refused the connection with HTTP 401. Check GNANI_API_KEY.` (or `403`) | Prisma did not accept the key. | Copy a fresh key from [app.gnani.ai](https://app.gnani.ai). |
| `Error: Could not open the Timbre connection: ...` | The live connection for speaking failed. | Check your internet connection and your key, then run it again. |
| `Error: Could not open the Prisma connection: ...` or `Error: The Prisma connection closed early: ...` | The live connection for hearing failed or dropped, or nobody spoke for 5 minutes. | Check your internet connection and run it again. |
| `Error: Prisma did not accept the settings: ...` or `Prisma said: ...` | Prisma refused a setting. The rest of the line says why. | Look at `speak`, `topic` and `names` in your settings file. |
| `Error: Set LLM_BASE_URL, LLM_MODEL in your .env file, or pass --no-llm.` | The two Evon lines are missing from `.env`. | Copy them from [.env.example](.env.example) into `.env`. |
| `Error: Evon returned 403. Your key needs LLM access.` | Your Gnani key can't use Evon yet. | Ask Gnani to turn on LLM access for your key, or use `--no-llm` with the sample ([Step 9](#step-9-optional-run-it-without-evon)). |
| `Error: Evon returned 403. The key is wrong or no longer active. ...` (or `401`) | The key was mistyped, deleted or switched off. | Copy a fresh key from [app.gnani.ai](https://app.gnani.ai) into `.env`. |
| `Error: Set LLM_API_KEY in your .env file to your key for ...` | `LLM_BASE_URL` points at another AI provider, and your Gnani key is never sent there. | Put that provider's key in `LLM_API_KEY`, or set `LLM_BASE_URL` back to `https://api.vachana.ai/v1`. |
| `Error from the LLM (Evon or the model in LLM_BASE_URL): ...` | The AI service refused the request. The rest of the line says why. | Check `LLM_API_KEY` and `LLM_BASE_URL` in `.env`. |
| `NOT SPOKEN: Evon is busy (RateLimitError)` | Evon didn't answer in time, or your key's daily limit is used up. The program carries on with the next sentence. | Say it again. If it happens for every sentence, wait until midnight IST, when the daily limit starts again. |
| `NOT SPOKEN: the numbers don't match what was said`, `a question was not translated as a question`, `it is not all in Hindi script`, `it is much longer than what was said`, `it is much shorter than what was said`, `a statement was turned into a question`, `it has 1 part(s) instead of 2` or `the translation is empty` | The translation failed a check twice, so the other person heard nothing. | Say it again in simpler words, or as a longer sentence if it was very short. |
| `NOT SPOKEN: no saved translation for this sentence` | You used `--no-llm`, and there are more sentences than saved translations. | Leave out `--no-llm` for anything but the sample. |
| `Error: Missing field 'X' in an input file. ...` | A name is missing or misspelled in [translator.json](translator.json), [consent.json](consent.json) or [sample_speaker.json](sample_speaker.json). | Compare it with the [blank template](#a-blank-template-to-start-from) or the [consent fields](#use-your-own-voice). |
| `Error: Expecting ',' delimiter: line 4 column 3 ...` (or another `Expecting ...` message) | A comma or quote is missing or extra near that line. | Compare that line with the [blank template](#a-blank-template-to-start-from). |
| `Error: 'utf-8' codec can't decode byte ...` | The file wasn't saved as UTF-8 plain text. | Save it again as UTF-8 ([how](#change-the-languages-voice-and-names)). |
| `Error: 'Shubam' (stock_voice in translator.json) is not a voice this cookbook uses. ...` | The voice name is misspelled. | Use a name from [the 13 voices](#the-13-voices), exactly as written. |
| `Error: 'hi' (hear in translator.json) is not a language this program knows. ...` | The language code is wrong. | Use one from the list in the message, such as `hi-IN`. |
| `Error: speak and hear in translator.json are both ta-IN. ...` | Both languages are the same. | Give two different ones. |
| `Error: speaker_is in translator.json must be "man" or "woman".` | Another word is there. | Use one of the two. |
| `Error: topic in translator.json is sent as a connection header, so write it in English letters.` | `topic` has Tamil or Hindi letters. | Write it in English. |
| `Error: names in translator.json must be a list of pairs in { } ...` | `names` has the wrong brackets. | Compare it with the [blank template](#a-blank-template-to-start-from). |
| `Error: --silence-ms must be between 200 and 2000.` | The number is out of range. | Try 600 or 900. |
| `Error: File not found: ...` | A file name in your command or in `reference_file` is misspelled. | Check the spelling, and that the file is in this folder. |
| `Error: speech.wav must be a 16-bit WAV at one of ...` or `Error: ... is not a WAV file this program can read. ...` | The recording has the wrong format, or is an MP3 or M4A renamed to `.wav`. | Convert it with ffmpeg ([how](#translate-your-own-recording)). |
| `Error: Prisma heard no speech in ...` | The recording is silent or too quiet, or `speak` is the wrong language. | Play the file, and check `speak`. |
| `Error: The recording does not contain the consent statement (missing: ...). ... No voice was cloned.` | Prisma didn't hear the words in `statement_must_include`. | Read what Prisma heard at the end of the message. Record again, or correct the spelling of your name in `statement_must_include`. |
| `Error: statement_must_include and allowed_languages in ... need at least one entry each.` | One of the two lists is empty. | Fill it in ([how](#use-your-own-voice)). |
| `Error: my_consent.wav is 3.2 s. Voice cloning needs 5 to 30 s ...` | The recording is too short or too long. | Record the whole statement, about 15 seconds. |
| `Error: The consent from ... expired on ...` | The end date has passed. | Ask the speaker again and record a new statement. |
| `Error: The speaker's consent covers hi-IN, not bn-IN. ...` | You asked the cloned voice for a language its owner didn't allow. | Use the stock voice, or get a new statement. |
| `Error: out/my_voice.json does not exist. Run the clone command first ...` | There is no cloned voice yet. | Run [Step 7a](#step-7-hear-it-in-the-speakers-own-voice), or leave out `--my-voice`. |
| `Error: Voice Clone Embeddings returned ...` | Gnani refused the recording or your key. | Read the rest of the line. Try a cleaner recording. |
| `Error: Unknown audio tag(s) [...]` | A tag in [sample_speaker.json](sample_speaker.json) is misspelled. | Use only the [13 tags](#change-the-sample-speaker). |
| `Error: sample_speaker is the sample that comes with this cookbook, so it was not replaced. ...` | You ran `make-sample` without `--out`. Nothing was charged. | Add `--out out/my_speaker` ([Step 10](#step-10-optional-make-the-sample-recordings-again)). |
| `Error: Timbre sent no sound on all 4 tries ...`, `Error: Timbre said: ...` or `Error: The Timbre connection dropped in the middle of a sentence: ...` | A problem at Gnani's end or with your connection. | Wait a minute and run it again. |
| `Retrying (1 of 3): ...` | A temporary hiccup at Gnani's end. | Nothing. The program tries again by itself. |
| `Error: [Errno 10048] ...` or `Address already in use` | Another program, or an earlier run, is using port 8765. | Press **Ctrl + C** in the other terminal, or add `--port 8766` and open that address. |
| The page says "The browser was not allowed to use the microphone" | You pressed Block, or the computer blocks it. | Click the icon beside the address and allow the microphone. On a Mac, also check **System Settings > Privacy & Security > Microphone**. |
| The page says the microphone's Hz can't be used | Your sound device runs at an unusual rate. | Set it to 48000 Hz in your computer's sound settings. |
| The page says "The translator is already running in another tab." | Only one conversation can run at a time. | Press **Stop** in the other tab. |
| Strange sentences appear that nobody said | The microphone is hearing the translation or the room. | Untick **I'm wearing headphones**, or wear them. |
| `.env.txt` instead of `.env` (Windows) | Notepad added `.txt` when saving. | Run `ren .env.txt .env` in the terminal. |

## How it works, in one picture

```mermaid
flowchart LR
  A[Your voice<br/>microphone or recording] --> B[Prisma realtime<br/>writes it down at each pause]
  B --> C[Evon<br/>translates one sentence]
  C --> D{Checks<br/>numbers, questions, length, alphabet}
  D -->|fails twice| E[Not spoken<br/>please say it again]
  D -->|passes| F[Timbre 3 or your cloned voice<br/>speaks in small pieces]
  F --> G[The other person hears it]
  H[Spoken consent] --> I[Voice clone]
  I -.-> F
```

Reading it left to right:

1. **Your voice** goes to Prisma in tiny pieces, many each second, while you are still talking.
2. **Prisma realtime** notices a pause of 0.6 seconds and sends back the sentence as text.
3. **Evon** translates that one sentence. A sentence with commas goes in numbered parts, so no part gets lost. It also sees the sentence before, to know who "she" is.
4. **Checks** compare the translation with what was said.
5. **Not spoken** is what happens when a translation fails twice.
6. **Timbre 3 or your cloned voice** sends the speech back in small pieces, and the first piece plays at once.
7. **The other person hears it.** Meanwhile Prisma is already listening to your next sentence.
8. **Spoken consent** has to be heard before a **voice clone** is made. The clone replaces only the voice; everything else stays the same.

## For developers: how the code works

Everything is in one file, [translate_live.py](translate_live.py), plus the page, [translator.html](translator.html). The main pieces:

| Part of the file | What it does |
|---|---|
| `timbre-client` block (top) | A small client for the Timbre 3 REST API, shared by every cookbook. It retries empty audio and fixes the WAV header. The same block is used in the other Timbre cookbooks, so if you change it, change it there too. Here only `make-sample` uses it. |
| [dry_run.py](dry_run.py) (separate file) | Swaps `requests.post` and both WebSocket connections for fakes. Runs `translate_live.py` unchanged, logs every request to `out/dry_run_requests.json` and prints the billable characters and streamed seconds. Evon is not faked, so use `--no-llm`. |
| `load_settings()`, `check_voice()`, `check_tags()`, `read_mono()` | Everything checked before the first paid request. |
| `check_consent()`, `clone()`, `load_my_voice()` | Consent, the embedding, the test clip, and the consent check on every later run. |
| `Interpreter`, `parts_of()`, `join_parts()`, `translation_problem()` | The Evon call, the numbered parts, one retry with the reason, and the checks. |
| `Speaker`, `speakable()` | One Timbre WebSocket for every sentence, with a stock voice or an embedding. |
| `LiveTranslator` | The pipeline: four tasks joined by two queues, and the timing. |
| `play_at_real_speed()`, `microphone()` | Two sources of 1,024-byte frames: a paced file, or the browser. |
| `save()`, `print_item()` | The files and the console lines. |
| `serve()` | The local web server: one page and one WebSocket. |

### Three services at once

```python
tasks = [asyncio.create_task(job) for job in (
    self._send(ws, frames, rate), self._hear(ws, heard), self._translate(heard, translated), self._speak(translated))]
```

Sentence 2 is transcribed while sentence 1 is being spoken. Each stage handles one sentence at a time, so the order never changes, and Evon and Timbre never get two requests at once. The Timbre client is synchronous and runs in a thread, and hands each chunk back with `call_soon_threadsafe`.

### Measuring the delay

`_speech_end()` finds the last loud frame before the pause that made Prisma send `processing`. `_sound()` works out when the listener hears the first chunk: after the sentence before it has finished playing.

```python
start = max(at + PLAYER_LEAD_S, self.play_end)
item["plays_at_s"] = self.play_end = start
```

So the total includes the end-of-sentence silence and the playback queue, not only the API times. Of the 1.8 s median on the sample, 0.6 s is `x-min-silence-ms`.

### Keeping the AI from joining the conversation

Sent as plain chat turns, a question reads like one for the model. Evon then answers "is the room 2,400 rupees?" with "yes, the room is 2,400 rupees", which is fluent, in the right language, and wrong. Three things prevent it: a labelled form that ends where the translation goes, no chat history (the previous sentence is quoted as context), and a check that a question still has a question mark.

```python
if len(parts) > 1:
    numbered = "\n".join(f"{n}. {part}" for n, part in enumerate(parts, 1))
    ask = f"{self.speak}:\n{numbered}\n\n{self.hear}:"
else:
    ask = f"{self.speak}: {source}\n{self.hear}:"
```

`parts_of()` cuts the sentence at its commas. In one piece, "my mother can't climb stairs, is there a room on the ground floor?" can come back as two questions, or with a detail missing. As numbered parts, each one has to come back on its own line, and `join_parts()` refuses a missing part or a statement that became a question. A sentence with no comma gets no number, because Evon can answer "1. Your room is 204" with just "204". A reply less than half as long as the original is refused too.

`format: transcribe` makes Prisma write numbers as digits, and the prompt asks Evon to keep them, so `numbers(source) == numbers(text)` can compare them in any script. A sentence whose numbers come through as words isn't covered.

### The cloned voice

- `POST /api/v1/tts/voice-clone/embeddings` returns a `[1, 768]` embedding. Send it unchanged as `speaker_embedding` with model `vachana-vc-v1`, without `voice` or `language`, to the same WebSocket as Timbre 3.
- The API takes the embedding with each request, so the voice lives in `my_voice.json`, with its consent record.
- It accepts 8,000 to 44,100 Hz. The program asks for 24,000 Hz raw PCM in both voices.
- It reads `6:30` aloud in English, as "six hours thirty minutes". `speakable()` sends `6 30 बजे` instead, which both voices read as "छह तीस बजे".

### The page

The browser sends 16-bit PCM at its own sample rate (`context.sampleRate`, usually 48,000), which Prisma accepts directly. The API key stays in the Python program. The server listens on `127.0.0.1` only and refuses a WebSocket from any other page, so another website can't spend your credits. Without headphones the page sends silence while the translation plays, which keeps the stream at real speed and keeps the translation out of the microphone.

### Commands and options

`translate` and `serve`:

| Option | Default | Meaning |
|---|---|---|
| `--audio` | `sample_speaker/speech.wav` | The recording to translate (in `serve`, what **Play the sample** uses) |
| `--settings` | `translator.json` | Languages, voice and names |
| `--my-voice` | none | A cloned voice made by `clone`, instead of the stock voice |
| `--silence-ms` | `600` | How long a pause ends a sentence, 200 to 2000 |
| `--llm` / `--no-llm` | `--llm` | Ask Evon, or replay `--replay` in order |
| `--replay` | `sample_translations.json` | Saved translations for `--no-llm` |
| `--out` | `out` | Where to save the results. `serve` saves everything except `conversation.wav`, and each session replaces the last. |
| `--port` | `8765` | `serve` only: the page's port |

`clone`:

| Option | Default | Meaning |
|---|---|---|
| `--consent` | `consent.json` | The consent record, which names the recording |
| `--out` | `out/my_voice.json` | Where to save the voice. The test clip goes beside it. |

`make-sample`:

| Option | Default | Meaning |
|---|---|---|
| `--sample` | `sample_speaker.json` | The words and voice |
| `--out` | `sample_speaker` | Where to save the two recordings |
| `--force` | off | Replace the sample that comes with this cookbook |

Defaults are found next to the script, so it runs from any folder.

## Consent, safety and privacy

- **Clone a voice only with its owner's clear permission.** The program checks for a spoken statement, but it can't tell who is speaking or whether they were pressured. That part is up to you.
- **Tell the other person** that they are hearing a computer translation, and that the voice is a copy, if it is.
- **Treat `my_voice.json` like a password.** Anyone who has it and a Gnani key can make that voice say anything. Never share it or put it on GitHub.
- **Don't rely on it where a mistake could hurt someone:** medical, legal, police or safety matters need a human interpreter. For prices, times and addresses, look at the page, or repeat them back.
- **What is kept:** your microphone's sound is not saved. The sentences and the translated speech are saved in `out/`, so delete them when you're done. The audio and text are sent to Gnani to be processed, so tell the people you're talking to.
- The sample voices are Timbre 3 voices, not real people.

## Cost

You pay for three things in each conversation:

- **Prisma: the time the translator is listening,** pauses included. The sample sent 43.6 seconds.
- **Evon: each sentence.** 5 requests and 1,466 tokens (tokens are the small pieces of text an AI model is billed by), about 290 a sentence. On the Free and Pay-as-you-go plans a key gets 100,000 tokens a day, or roughly 340 sentences.
- **The voice: the translated text.** 285 billable characters.

| Service | What it does here | Price |
|---|---|---|
| Prisma (`prisma-v3.0`, realtime) | Writes down what you say | ₹20 per hour of audio (about ₹0.33 a minute) |
| Evon (`evon-v3.5`) | Translates | Per 1 million tokens: ₹14 input, ₹55 output, ₹4 cached input |
| Timbre 3 (`timbre-v3.0`) | Speaks in a stock voice | ₹18 per 10,000 characters (₹1.80 per 1,000) |
| Voice cloning (`vachana-vc-v1`) | Speaks in your voice | ₹18 per 10,000 characters. The price of making the clone itself is not published yet, so ask Gnani. |

At these rates the sample is about ₹0.80: ₹0.51 for the voice, ₹0.24 for Prisma and under ₹0.09 for Evon. The cloned run in Step 7b costs about ₹0.75, because it doesn't use Evon. Cloning adds about ₹0.18 for listening to the statement and speaking the test clip, plus the clone itself. A 10-minute conversation at the sample's pace is about ₹11.

[Step 4](#step-4-test-it-for-free) tells you the characters and seconds before you spend anything. Without `--no-llm`, a test run calls Evon for real, and Evon is billed.

Rates are from [app.gnani.ai](https://app.gnani.ai) and [docs.gnani.ai](https://docs.gnani.ai) as of 22 Dec 2026 and can change, so check there before you plan a budget.

> **Last tested:** 22 Dec 2026 with `prisma-v3.0` (realtime), `evon-v3.5`, `timbre-v3.0` and `vachana-vc-v1`, Python 3.14. Tested with Timbre 3 voices played at real speed, not with a real person. The page was tested live in both directions with those recordings in place of a microphone, not with a real microphone.

## Next steps

Other Gnani cookbooks that build on this one:

- **Cross-language dubbing**, to translate a finished video or recording, with each line fitted to its original time
- **Brand voice with voice cloning**, for a fuller consent record and a log of every use of a cloned voice
- **Realtime voice agent with interruption handling**, for a computer that answers instead of translating

<details>
<summary><strong>Full script</strong> (the whole of translate_live.py, for reading on the web)</summary>

```python translate_live.py
"""Live voice translator: you speak one Indian language, the other person hears another, in a stock voice or your own cloned voice.

Make the sample speaker once (a Timbre 3 voice reads the Tamil lines and the consent statement):
    python3 translate_live.py make-sample

Translate the sample, streamed at the speed it was spoken:
    python3 translate_live.py translate --audio sample_speaker/speech.wav --out out

Clone your voice, with your spoken consent, and translate in it:
    python3 translate_live.py clone --consent consent.json --out out/my_voice.json
    python3 translate_live.py translate --my-voice out/my_voice.json --out out/cloned

Use your own microphone, in a web page (http://127.0.0.1:8765):
    python3 translate_live.py serve
"""

from __future__ import annotations

import argparse
import asyncio
import base64
import datetime as dt
import io
import json
import math
import os
import re
import statistics
import struct
import time
import unicodedata
import wave
from array import array
from contextlib import ExitStack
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

LANGUAGES = {  # code: (name, the script its letters belong to)
    "hi-IN": ("Hindi", "DEVANAGARI"), "ta-IN": ("Tamil", "TAMIL"), "te-IN": ("Telugu", "TELUGU"),
    "kn-IN": ("Kannada", "KANNADA"), "ml-IN": ("Malayalam", "MALAYALAM"), "mr-IN": ("Marathi", "DEVANAGARI"),
    "bn-IN": ("Bengali", "BENGALI"), "gu-IN": ("Gujarati", "GUJARATI"), "pa-IN": ("Punjabi", "GURMUKHI"),
    "en-IN": ("English", "LATIN"),
}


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


def check_language(code: str, where: str) -> None:
    if code not in LANGUAGES:
        raise ValueError(f"'{code}' ({where}) is not a language this program knows. Choose one of: {', '.join(LANGUAGES)}.")


def load_settings(path: Path) -> dict:
    """translator.json, checked before anything is sent."""
    s = json.loads(path.read_text(encoding="utf-8"))
    check_language(s["speak"], f"speak in {path.name}")
    check_language(s["hear"], f"hear in {path.name}")
    if s["speak"] == s["hear"]:
        raise ValueError(f"speak and hear in {path.name} are both {s['speak']}. Give two different languages.")
    if s["speaker_is"] not in ("man", "woman"):
        raise ValueError(f"speaker_is in {path.name} must be \"man\" or \"woman\".")
    check_voice(s["stock_voice"], f"stock_voice in {path.name}")
    if not str(s.get("topic", "")).isascii():
        raise ValueError(f"topic in {path.name} is sent as a connection header, so write it in English letters.")
    if not isinstance(s.get("names", {}), dict):
        raise ValueError(f"names in {path.name} must be a list of pairs in {{ }}, like \"கார்த்திக்\": \"कार्तिक\".")
    return s


def open_wav(path: Path):
    try:
        return wave.open(str(path))
    except (EOFError, wave.Error):
        raise ValueError(f"{path.name} is not a WAV file this program can read. Convert it to a 16-bit WAV.") from None


def read_mono(path: Path) -> tuple[int, bytes]:
    """A recording as one mono PCM stream (stereo is mixed down)."""
    with open_wav(path) as w:
        rate, channels, width = w.getframerate(), w.getnchannels(), w.getsampwidth()
        data = w.readframes(w.getnframes())
    if width != 2 or rate not in STREAM_RATES:
        raise ValueError(f"{path.name} must be a 16-bit WAV at one of {STREAM_RATES} Hz (it is {8 * width}-bit, {rate} Hz).")
    samples = array("h", data)
    if channels > 1:
        samples = array("h", (sum(samples[i:i + channels]) // channels for i in range(0, len(samples), channels)))
    return rate, samples.tobytes()


def write_wav(path: Path, pcm: bytes, rate: int) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(path), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(rate)
        w.writeframes(pcm)


# ---------------------------------------------------------------------------
# make-sample: Timbre 3 plays the speaker, so no real person's voice is needed
# ---------------------------------------------------------------------------

MIC = AudioConfig(sample_rate=16000)  # what a laptop or headset microphone is usually streamed at
REFERENCE = AudioConfig(sample_rate=44100)  # the highest rate voice cloning accepts: more of the voice to learn from


def make_sample(sample_path: Path, out: Path) -> None:
    sample = json.loads(sample_path.read_text(encoding="utf-8"))
    voice, language, lines, consent = sample["voice"], sample["language"], sample["lines"], sample["consent"]
    check_voice(voice, f"voice in {sample_path.name}")
    check_language(language, f"language in {sample_path.name}")
    for text in [*lines, consent]:
        check_tags(text)

    client, rate = TimbreClient(), MIC["sample_rate"]
    track, billable = array("h", bytes(rate)), 0  # half a second before Karthik starts
    for text in lines:
        audio = client.synthesize(text, voice=voice, language=language, audio_config=MIC)
        with wave.open(io.BytesIO(audio)) as w:
            clip = array("h", w.readframes(w.getnframes()))
        print(f"  {len(track) / rate:5.1f}s  {len(clip) / rate:4.1f}s  {text}")
        track.extend(clip)
        track.extend(array("h", bytes(2 * int(sample["gap_s"] * rate))))  # he waits for the translation
        billable += len(text)
    write_wav(out / "speech.wav", track.tobytes(), rate)
    client.synthesize(consent, voice=voice, language=language, audio_config=REFERENCE, output_file=out / "consent.wav")
    billable += len(consent)
    with wave.open(str(out / "consent.wav")) as w:
        length = w.getnframes() / w.getframerate()
    print(f"  consent statement  {length:.1f}s")
    print(f"Saved speech.wav ({len(track) / rate:.1f} s) and consent.wav to {out}. Billable characters: {billable}")


# ---------------------------------------------------------------------------
# clone: spoken consent first, then a voice fingerprint in a file on this computer
# ---------------------------------------------------------------------------

CLONE_MODEL = "vachana-vc-v1"  # takes a speaker_embedding instead of a voice name and a language
EMBED_URL = "https://api.vachana.ai/api/v1/tts/voice-clone/embeddings"
STT_URL = "https://api.vachana.ai/stt/v3"
STT_MODEL = "prisma-v3.0"
VOICE_MATCH_MIN = 0.70  # cosine similarity between the recording and the test clip
TEST_LINES = {  # one short line, so you can hear your cloned voice before you use it on anyone
    "hi-IN": "नमस्ते, यह मेरी आवाज़ है, और अब यह हिंदी भी बोलती है।",
    "en-IN": "Hello, this is my voice, and now it speaks English too.",
}


def post(send, what: str):
    """Send a request, retrying 429 and 5xx answers like the Timbre client does."""
    import requests

    for attempt in range(1, TRIES + 1):
        try:
            response = send()
        except requests.RequestException as err:
            raise TimbreError(f"Could not reach the API for {what}: {err}") from None
        if response.status_code == 200:
            return response
        if response.status_code != 429 and response.status_code < 500:
            hint = " Check GNANI_API_KEY." if response.status_code in (401, 403) else ""
            raise TimbreError(f"{what} returned {response.status_code}: {response.text[:200].strip()}{hint}")
        if attempt == TRIES:
            raise TimbreError(f"{what} returned {response.status_code} on all {TRIES} tries. Try again in a minute.")
        print(f"  Retrying ({attempt} of {TRIES - 1}): {what} returned {response.status_code}.")
        time.sleep(2 * attempt)


def check_consent(consent: dict, language: str | None) -> None:
    """Stop unless the speaker's consent is still valid and, if a language is given, covers it."""
    if dt.date.today() > dt.date.fromisoformat(consent["expires_on"]):
        raise ValueError(f"The consent from {consent['speaker']} expired on {consent['expires_on']}. "
                         "Ask the speaker again, record a new statement and run clone again.")
    if language and language not in consent["allowed_languages"]:
        raise ValueError(f"The speaker's consent covers {', '.join(consent['allowed_languages'])}, not {language}. "
                         "Use the stock voice, or ask the speaker and record a new statement.")


def embed(key: str, name: str, audio: bytes) -> dict:
    """Voice Clone Embeddings: a recording in, a voice fingerprint out."""
    import requests

    response = post(lambda: requests.post(EMBED_URL, headers={"X-API-Key-ID": key},
                                          files={"audio_file": (name, audio, "audio/wav")}, timeout=60),
                    "Voice Clone Embeddings")
    return response.json()["data"]["voice_clone_embedding"]


def voice_match(a: dict, b: dict) -> float:
    """Cosine similarity of two embeddings: near 1 is the same voice."""
    def vector(e: dict) -> list[float]:
        raw, size = base64.b64decode(e["embedding"]), math.prod(e["shape"])
        if len(raw) == size * 4:  # float32; otherwise raw bfloat16, the top half of a float32
            return list(struct.unpack(f"<{size}f", raw))
        return [struct.unpack("<f", b"\x00\x00" + raw[i:i + 2])[0] for i in range(0, len(raw), 2)]

    x, y = vector(a), vector(b)
    return sum(p * q for p, q in zip(x, y)) / (math.sqrt(sum(p * p for p in x) * sum(q * q for q in y)) or 1.0)


def clone(consent_path: Path, out: Path) -> None:
    import requests

    consent = json.loads(consent_path.read_text(encoding="utf-8"))
    check_consent(consent, None)
    phrases = consent["statement_must_include"]
    if not phrases or not consent["allowed_languages"]:
        raise ValueError(f"statement_must_include and allowed_languages in {consent_path.name} need at least one entry each.")
    for language in consent["allowed_languages"]:
        check_language(language, f"allowed_languages in {consent_path.name}")
    reference = consent_path.parent / consent["reference_file"]
    with open_wav(reference) as w:
        length = w.getnframes() / w.getframerate()
    if not 5 <= length <= 30:
        raise ValueError(f"{reference.name} is {length:.1f} s. Voice cloning needs 5 to 30 s of one person speaking clearly.")

    key, audio = TimbreClient().api_key, reference.read_bytes()
    # The recording is the consent: the speaker has to say it in the voice that gets cloned.
    heard = post(lambda: requests.post(
        STT_URL, headers={"X-API-Key-ID": key}, files={"audio_file": (reference.name, audio, "audio/wav")},
        data={"model": STT_MODEL, "language_code": consent["statement_language"], "format": "verbatim"},
        timeout=60), "Prisma").json().get("transcript", "")
    if os.getenv("TIMBRE_DRY_RUN"):
        print("  consent    not checked (the pretend Prisma can't understand words)")
    else:
        missing = [p for p in phrases if p not in heard]
        if missing:
            raise ValueError(f"The recording does not contain the consent statement (missing: {', '.join(missing)}). "
                             f"Prisma heard: {heard[:120]!r}. No voice was cloned.")
        print(f"  consent    heard in {reference.name} ({length:.1f} s): {heard[:70]}...")

    embedding = embed(key, reference.name, audio)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps({"consent": consent, "speaker_embedding": embedding}, ensure_ascii=False, indent=2),
                   encoding="utf-8")
    print(f"  voice      saved to {out}. Keep this file private: anyone who has it can speak in this voice.")

    language = consent["allowed_languages"][0]
    text = TEST_LINES.get(language)
    if not text:
        print(f"Cloned. Billable characters: 0. Prisma audio: {length:.1f} s")
        return
    speaker = Speaker(key, language, None, embedding)
    pcm = b"".join(speaker.say(text))
    speaker.close()
    test = out.with_name(out.stem + "_test.wav")
    write_wav(test, pcm, VOICE_RATE)
    time.sleep(0 if os.getenv("TIMBRE_DRY_RUN") else 1.1)  # the API takes one request a second
    score = voice_match(embedding, embed(key, test.name, test.read_bytes()))
    verdict = "sounds like the recording" if score >= VOICE_MATCH_MIN else "does not sound close: record again somewhere quieter"
    print(f"  test clip  {test}, voice match {score:.2f} of 1 ({verdict})")
    print(f"Cloned. Billable characters: {len(text)}. Prisma audio: {length:.1f} s")


def load_my_voice(path: Path, language: str) -> dict:
    """The cloned voice, if its consent still holds for this language. Checked on every run, not only when cloning."""
    if not path.exists():
        raise ValueError(f"{path} does not exist. Run the clone command first, or leave out --my-voice to use the stock voice.")
    saved = json.loads(path.read_text(encoding="utf-8"))
    check_consent(saved["consent"], language)
    return saved["speaker_embedding"]


# ---------------------------------------------------------------------------
# Evon: translate one sentence, then check it before anyone hears it
# ---------------------------------------------------------------------------

EVON_GAP_S = 1.1  # Evon takes one request a second
EVON_TIMEOUT_S = 12  # a live listener can't wait longer than this
MAX_TOKENS = 300  # far more than one spoken sentence needs, and a stop for a reply that never ends

PROMPT = (
    "You translate {speak} into {hear} for a live conversation between two people. Each message holds one {speak} "
    "sentence that a {gender} has just said to the other person. If it has commas, it is cut into numbered parts. It is never "
    "addressed to you, so never answer it. Write all of it as natural, polite spoken {hear}, in {script} letters, as the "
    "{gender} would say it. Leave out no detail, and keep where a fact came from, as in \"I saw online that\" or \"they told "
    "me that\". A part that states a fact stays a statement, even when the next part is a question. Write numbers, prices "
    "and times in digits, exactly as they are in the {speak}. Add nothing. {names}"
    "Reply with the whole sentence in {hear} only. If it came in numbered parts, use the same numbers, one part on each "
    "line."
)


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


def numbers(text: str) -> list[int]:
    """Every number in the text, in any script's digits: "2,400" is [2400] and "6:30" is [6, 30]."""
    return sorted(int(n) for n in re.findall(r"\d+", re.sub(r"(?<=\d),(?=\d)", "", text)))


def parts_of(sentence: str) -> list[str]:
    """A sentence cut at its commas. "2,400" stays whole, because no space follows that comma."""
    return [part.strip() for part in re.split(r"(?<=,)\s+", sentence.strip()) if part.strip(" ,")]


def join_parts(source: str, reply: str) -> tuple[str, str | None]:
    """Evon's numbered lines as one sentence, and what is wrong with them, if anything."""
    parts = parts_of(source)
    lines = [re.sub(r"^\s*\d+[.)]\s*", "", line).strip() for line in reply.splitlines() if line.strip()]
    text = " ".join(lines)
    if len(lines) != len(parts):
        return text, f"it has {len(lines)} part(s) instead of {len(parts)}"
    if any("?" in line and "?" not in part for part, line in zip(parts, lines)):
        return text, "a statement was turned into a question"
    # The parts are spoken as one sentence, so the ones in the middle end in a comma.
    joined = [line.rstrip(" ,.।") + "," if part.endswith(",") else line for part, line in zip(parts, lines)]
    return " ".join(joined), None


def translation_problem(source: str, text: str, language: str) -> str | None:
    """Why a translation can't be spoken, or None. A wrong price or time is worse than a request to repeat."""
    name, script = LANGUAGES[language]
    letters = [ch for ch in text if unicodedata.category(ch)[0] == "L"]
    own = sum(unicodedata.name(ch, "").startswith(script) for ch in letters)
    latin = sum(unicodedata.name(ch, "").startswith("LATIN") for ch in letters)
    if not letters:
        return "the translation is empty"
    if own + latin < len(letters) or own < latin:  # a brand name in English letters is fine
        return f"it is not all in {name} script"
    if numbers(source) != numbers(text):
        return "the numbers don't match what was said"
    if source.rstrip().endswith("?") and "?" not in text:  # the AI answered it for the other person
        return "a question was not translated as a question"
    if len(source) > 20 and len(text) < 0.5 * len(source):  # "850 rupees" for "the taxi fare is 850 rupees"
        return "it is much shorter than what was said"
    if len(text) > 3 * len(source) + 40:
        return "it is much longer than what was said"
    return None


class Interpreter:
    """Translates with Evon, or replays saved translations in order (--no-llm)."""

    def __init__(self, settings: dict, replay: Path | None):
        self.language, self.tokens, self.calls, self.last_call = settings["hear"], 0, 0, 0.0
        self.speak, self.hear = LANGUAGES[settings["speak"]][0], LANGUAGES[settings["hear"]][0]
        self.script = LANGUAGES[settings["hear"]][1].capitalize()
        self.before = ""  # the last sentence, for context
        self.saved = json.loads(replay.read_text(encoding="utf-8"))["lines"] if replay else None
        names = settings.get("names") or {}
        self.system = PROMPT.format(
            speak=self.speak, hear=self.hear, script=self.script, gender=settings["speaker_is"],
            names=f"Write these names like this: {', '.join(f'{a} = {b}' for a, b in names.items())}. " if names else "")
        self.llm = None
        if replay:
            return
        missing = [k for k in ("LLM_BASE_URL", "LLM_MODEL") if not os.getenv(k, "").strip()]
        if missing:
            raise ValueError(f"Set {', '.join(missing)} in your .env file, or pass --no-llm.")
        import logging

        from openai import AsyncOpenAI

        logging.getLogger("httpx").setLevel(logging.WARNING)  # keep request URLs out of the output
        self.llm = AsyncOpenAI(base_url=os.environ["LLM_BASE_URL"], api_key=llm_api_key(), max_retries=0,
                               timeout=EVON_TIMEOUT_S)

    async def ask(self, source: str, fix: str | None) -> str:
        import openai

        # A labelled form, ending where the translation goes. Sent as plain chat turns, a question reads like one for
        # the AI, which then answers it instead of translating it.
        # Numbered parts, because in one piece "my son has a fever, is there a doctor?" can come back as two questions,
        # or with a detail missing. One part gets no number: "1. Your room is 204" can come back as just "204".
        parts = parts_of(source)
        if len(parts) > 1:
            numbered = "\n".join(f"{n}. {part}" for n, part in enumerate(parts, 1))
            ask = f"{self.speak}:\n{numbered}\n\n{self.hear}:"
        else:
            ask = f"{self.speak}: {source}\n{self.hear}:"
        if self.before:  # enough to know who "she" is
            ask = f"(Said just before, for context only: {self.before})\n\n{ask}"
        if fix:
            ask = f"Your last translation was refused: {fix}. Write it in {self.hear}, in {self.script} letters.\n\n{ask}"
        messages = [{"role": "system", "content": self.system}, {"role": "user", "content": ask}]
        for attempt in (1, 2):  # a live listener is waiting, so one retry and no long pauses
            await asyncio.sleep(max(0.0, self.last_call + EVON_GAP_S - time.monotonic()))
            self.last_call = time.monotonic()
            try:
                reply = await self.llm.chat.completions.create(
                    model=os.environ["LLM_MODEL"], messages=messages, temperature=0.6 if fix else 0.2, max_tokens=MAX_TOKENS,
                    **thinking_off())
                break
            except (openai.RateLimitError, openai.InternalServerError, openai.APIConnectionError) as err:
                if attempt == 2:
                    raise TimeoutError(f"Evon is busy ({err.__class__.__name__})") from None
            except openai.APIStatusError as err:
                hint = ("" if err.status_code not in (401, 403)
                        else " Your key needs LLM access." if "scope" in str(err).lower()
                        else " The key is wrong or no longer active. Copy a fresh one from https://app.gnani.ai into .env.")
                raise ValueError(f"Evon returned {err.status_code}.{hint}") from None
        self.calls += 1
        self.tokens += getattr(reply.usage, "total_tokens", 0) or 0
        text = (reply.choices[0].message.content or "") if reply.choices else ""
        return re.sub(r"[<>*_`#\"“”]", "", text)  # tags and markdown would be spoken

    async def translate(self, number: int, source: str) -> tuple[str, str | None]:
        """(translation, None), or (translation, why it must not be spoken)."""
        if self.saved is not None:
            line = self.saved[number - 1]["translation"] if number <= len(self.saved) else ""
            return line, None if line else "no saved translation for this sentence"
        problem = None
        for _ in range(2):
            try:
                text, problem = join_parts(source, await self.ask(source, problem))
            except TimeoutError as err:
                return "", str(err)
            problem = problem or translation_problem(source, text, self.language)
            if problem is None:
                break
        self.before = source
        return text, problem


# ---------------------------------------------------------------------------
# Timbre realtime: one connection, one sentence at a time, sound as soon as it exists
# ---------------------------------------------------------------------------

SPEAK_URL = "wss://api.vachana.ai/api/v1/tts"
VOICE_RATE = 24000
# Raw PCM has no header, so each piece can be played the moment it arrives.
VOICE = AudioConfig(sample_rate=VOICE_RATE, container="raw")


def speakable(text: str) -> str:
    """Clock times the way people say them: "6:30" becomes "6 30", and "6:00" becomes "6".

    The cloned voice reads "6:30" out in English, as "six hours thirty minutes"."""
    return re.sub(r"\b(\d{1,2}):(\d{2})\b", lambda t: t[1] if int(t[2]) == 0 else f"{t[1]} {t[2]}", text)


class Speaker:
    """Speaks in a stock Timbre 3 voice, or in a cloned voice when an embedding is given."""

    def __init__(self, key: str, language: str, voice: str | None, embedding: dict | None):
        self.key, self.ws, self.stack, self.billable = key, None, ExitStack(), 0
        self.body = ({"model": CLONE_MODEL, "speaker_embedding": embedding} if embedding else
                     {"model": MODEL, "voice": voice, "language": language})

    def open(self) -> None:
        from websockets.sync import client

        self.close()
        try:
            self.ws = self.stack.enter_context(client.connect(
                SPEAK_URL, additional_headers={"X-API-Key-ID": self.key}, open_timeout=15, max_size=None))
        except Exception as err:  # bad key, no network, gateway refusal
            hint = " Check GNANI_API_KEY." if re.search(r"\b40[13]\b", str(err)) else ""
            raise TimbreError(f"Could not open the Timbre connection: {err}.{hint}") from None

    def close(self) -> None:
        self.stack.close()
        self.ws = None

    def say(self, text: str):
        """Yield 16-bit PCM as it arrives."""
        from websockets.exceptions import WebSocketException

        self.billable += len(text)
        for attempt in range(1, TRIES + 1):
            got, odd = False, b""
            try:
                if self.ws is None:
                    self.open()
                for chunk in self._request(text):
                    chunk = odd + chunk  # a piece can end halfway through a 16-bit sample
                    cut = len(chunk) - len(chunk) % 2
                    chunk, odd = chunk[:cut], chunk[cut:]
                    if chunk:
                        got = True
                        yield chunk
            except (WebSocketException, TimeoutError) as err:  # the connection can drop while nobody speaks
                self.close()
                if got:
                    raise TimbreError(f"The Timbre connection dropped in the middle of a sentence: {err}") from None
            if got:
                return
        raise TimbreError(f"Timbre sent no sound on all {TRIES} tries for: {text[:40]!r}. Try again in a minute.")

    def _request(self, text: str):
        self.ws.send(json.dumps({"text": text, "audio_config": VOICE, **self.body}))
        started = False
        while True:
            message = json.loads(self.ws.recv(timeout=15))
            kind, data = message.get("type"), message.get("data") or {}
            if kind == "error":
                raise TimbreError(f"Timbre said: {message.get('message', message)}")
            if kind == "start":
                started = True
            elif started and data.get("audio"):
                yield base64.b64decode(data["audio"])
            elif started and kind == "complete":  # one that comes before "start" belongs to the sentence before
                return


# ---------------------------------------------------------------------------
# The live pipeline: Prisma hears, Evon translates, Timbre speaks, all at once
# ---------------------------------------------------------------------------

LISTEN_URL = "wss://api.vachana.ai/stt/v3/stream"
STREAM_RATES = (8000, 16000, 44100, 48000)
FRAME_BYTES = 1024  # Prisma takes 1,024-byte frames: 512 samples of 16-bit mono
MAX_SPEECH_S = 12.0  # someone who never pauses is still translated this often
TAIL_S = 2.5  # after the last frame, how long to wait for the last words
PLAYER_LEAD_S = 0.1  # the player holds back this much, so a late piece doesn't cause a gap
SESSION_S = 14 * 60  # Prisma ends a session at 15 minutes


class LiveTranslator:
    """Three queues in a row, so sentence 2 is being heard while sentence 1 is being spoken."""

    def __init__(self, settings: dict, interpreter: Interpreter, speaker: Speaker, silence_ms: int, emit):
        self.settings, self.interpreter, self.speaker, self.silence_ms = settings, interpreter, speaker, silence_ms
        self.emit = emit  # emit(kind, data): "heard", "refused", "sound" and "spoken"
        self.items: list[dict] = []
        self.sound: list[tuple[float, bytes]] = []  # (when the listener hears it, PCM)
        self.streamed_s = 0.0
        self.t0 = time.monotonic()
        self.levels: list[tuple[float, float]] = []  # (time, loudness) of the frames sent
        self.closed_at = 0.0
        self.play_end = 0.0

    def now(self) -> float:
        return time.monotonic() - self.t0

    def headers(self, rate: int) -> dict:
        headers = {
            "x-api-key-id": self.speaker.key,
            "model": STT_MODEL,
            "language_code": self.settings["speak"],
            "format": "transcribe",  # numbers as digits, so they can be compared after translation
            "x-sample-rate": str(rate),
            "x-min-silence-ms": str(self.silence_ms),  # a pause this long ends the sentence
            "x-max-speech-s": str(MAX_SPEECH_S),
            "x-idle-timeout-sec": "300",  # the other person may talk for a while
        }
        if self.settings.get("topic"):
            headers["topic"] = self.settings["topic"]
        if self.settings.get("names"):
            headers["keyterms"] = json.dumps(list(self.settings["names"]))  # non-ASCII is escaped, as headers need
        return headers

    async def run(self, frames, rate: int) -> None:
        import websockets.exceptions

        try:
            ws = await websockets.connect(LISTEN_URL, additional_headers=self.headers(rate), open_timeout=15)
            hello = json.loads(await ws.recv())
        except websockets.exceptions.InvalidStatus as err:
            code = err.response.status_code
            raise ValueError(f"Prisma refused the connection with HTTP {code}."
                             + (" Check GNANI_API_KEY." if code in (401, 403) else "")) from None
        except (websockets.exceptions.WebSocketException, TimeoutError, OSError) as err:
            raise ValueError(f"Could not open the Prisma connection: {err}") from None
        if hello.get("type") != "connected":
            raise ValueError(f"Prisma did not accept the settings: {hello.get('message', hello)}")
        await asyncio.to_thread(self.speaker.open)  # both connections are ready before the first word

        heard, translated = asyncio.Queue(), asyncio.Queue()
        self.t0 = time.monotonic()
        tasks = [asyncio.create_task(job) for job in (
            self._send(ws, frames, rate), self._hear(ws, heard), self._translate(heard, translated), self._speak(translated))]
        try:
            await asyncio.gather(*tasks)
        except websockets.exceptions.ConnectionClosed as err:
            raise ValueError(f"The Prisma connection closed early: {err}") from None
        finally:
            for task in tasks:
                task.cancel()
            await asyncio.gather(*tasks, return_exceptions=True)
            await ws.close()
            await asyncio.to_thread(self.speaker.close)

    async def _send(self, ws, frames, rate: int) -> None:
        async for frame in frames:
            await ws.send(frame)
            samples = array("h", frame)
            self.levels.append((self.now(), math.sqrt(sum(s * s for s in samples) / len(samples))))
            del self.levels[:-3000]
            self.streamed_s += len(samples) / rate
        await ws.send(json.dumps({"type": "commit"}))  # close the sentence it may still be holding
        await asyncio.sleep(TAIL_S)
        await ws.close()

    def _speech_end(self, closed_at: float, seconds: float) -> float:
        """When the speaker really stopped: the last loud frame before the pause that ended the sentence."""
        if seconds >= MAX_SPEECH_S - 0.2:
            return closed_at  # cut while still talking
        floor = sorted(level for _, level in self.levels)[len(self.levels) // 10] if self.levels else 0
        limit = closed_at - self.silence_ms / 1000 + 0.15
        loud = [at for at, level in self.levels if level > max(4 * floor, 300) and at <= limit]
        return loud[-1] if loud else limit

    async def _hear(self, ws, heard: asyncio.Queue) -> None:
        async for raw in ws:
            message = json.loads(raw) if isinstance(raw, str) else {}
            if message.get("type") == "processing":
                self.closed_at = self.now()
            elif message.get("type") == "error":
                print(f"  Prisma said: {message.get('message')}")
            elif message.get("type") == "transcript" and message.get("text", "").strip():
                item = {"n": len(self.items) + 1, "heard": message["text"].strip(), "translation": "", "problem": None,
                        "speech_end_s": self._speech_end(self.closed_at or self.now(),
                                                         (message.get("audio_duration_ms") or 0) / 1000),
                        "heard_at_s": self.now()}
                self.items.append(item)
                self.emit("heard", item)
                await heard.put(item)
        await heard.put(None)

    async def _translate(self, heard: asyncio.Queue, translated: asyncio.Queue) -> None:
        while (item := await heard.get()) is not None:
            item["translation"], item["problem"] = await self.interpreter.translate(item["n"], item["heard"])
            item["translated_at_s"] = self.now()
            if item["problem"]:
                self.emit("refused", item)
            else:
                await translated.put(item)
        await translated.put(None)

    async def _speak(self, translated: asyncio.Queue) -> None:
        loop = asyncio.get_running_loop()
        while (item := await translated.get()) is not None:
            def work() -> None:
                for pcm in self.speaker.say(speakable(item["translation"])):
                    loop.call_soon_threadsafe(self._sound, item, pcm, self.now())
            await asyncio.to_thread(work)
            self.emit("spoken", item)

    def _sound(self, item: dict, pcm: bytes, at: float) -> None:
        """One piece of speech arrived. Work out when the listener hears it: after the sentence before it."""
        if "first_sound_at_s" not in item:
            item["first_sound_at_s"] = at
            start = max(at + PLAYER_LEAD_S, self.play_end)
            item["plays_at_s"] = self.play_end = start
            item["delay"] = {
                "words": item["heard_at_s"] - item["speech_end_s"],
                "translation": item["translated_at_s"] - item["heard_at_s"],
                "first_sound": at - item["translated_at_s"],
                "queue": start - at,  # waiting for the sentence before to finish, plus the player's head start
                "total": start - item["speech_end_s"],
            }
        start = max(self.play_end, at)
        self.sound.append((start, pcm))
        self.play_end = start + len(pcm) / 2 / VOICE_RATE
        self.emit("sound", pcm)


async def play_at_real_speed(pcm: bytes, rate: int):
    """Send a recording the way a microphone would: one frame at a time, at the speed it was spoken."""
    pcm += bytes(2 * rate)  # a second of quiet, so the last sentence is closed
    pcm += bytes(-len(pcm) % FRAME_BYTES)
    start, frame_s = time.monotonic(), FRAME_BYTES / 2 / rate
    for i in range(0, len(pcm), FRAME_BYTES):
        wait = start + i / FRAME_BYTES * frame_s - time.monotonic()
        if wait > 0:
            await asyncio.sleep(wait)
        yield pcm[i:i + FRAME_BYTES]


# ---------------------------------------------------------------------------
# What gets saved and printed
# ---------------------------------------------------------------------------

def print_item(kind: str, item) -> None:
    if kind == "heard":
        print(f"  {item['n']}  {item['heard']}")
    elif kind == "refused":
        print(f"     NOT SPOKEN: {item['problem']}. {item['translation']}")
    elif kind == "spoken":
        d = item["delay"]
        print(f"     {item['translation']}")
        print(f"     heard {d['total']:.1f}s after the speaker stopped: words {d['words']:.1f} + translation "
              f"{d['translation']:.1f} + first sound {d['first_sound']:.1f} + queue {d['queue']:.1f}")


def summary(live: LiveTranslator) -> str:
    delays = [item["delay"]["total"] for item in live.items if "delay" in item]
    spoken = f"{len(delays)} of {len(live.items)} sentences spoken"
    return spoken + (f". Delay: median {statistics.median(delays):.1f} s, longest {max(delays):.1f} s" if delays else "")


def usage(live: LiveTranslator) -> str:
    return (f"Billable characters: {live.speaker.billable}. Prisma audio: {live.streamed_s:.1f} s. "
            f"Evon: {live.interpreter.calls} call(s), {live.interpreter.tokens} tokens")


def save(live: LiveTranslator, out: Path, settings: dict, speech: tuple[int, bytes] | None) -> None:
    """The sound, the sentences side by side, and Evon's translations for --no-llm. A microphone recording is never saved."""
    out.mkdir(parents=True, exist_ok=True)
    write_wav(out / "translation.wav", b"".join(pcm for _, pcm in live.sound), VOICE_RATE)
    if speech:  # what someone in the room would hear: the speaker, then each translation when it really came
        rate, pcm = speech
        original = array("h", pcm)
        track = array("h", (original[int(i * rate / VOICE_RATE)] for i in range(int(len(original) * VOICE_RATE / rate))))
        track.extend(array("h", bytes(2 * max(0, int((live.play_end + 0.5) * VOICE_RATE) - len(track)))))
        for at, piece in live.sound:
            for i, s in enumerate(array("h", piece), int(at * VOICE_RATE)):
                track[i] = max(-32768, min(32767, track[i] + s))
        write_wav(out / "conversation.wav", track.tobytes(), VOICE_RATE)
    speak, hear = LANGUAGES[settings["speak"]][0], LANGUAGES[settings["hear"]][0]
    rows = [f"# {speak} to {hear}", "", f"{summary(live)}.", "",
            f"| | {speak} (what Prisma heard) | {hear} (what was spoken) | Delay | Words | Translation | First sound | Queue |",
            "|---|---|---|---|---|---|---|---|"]
    for item in live.items:
        if d := item.get("delay"):
            times = " | ".join(f"{d[k]:.1f} s" for k in ("total", "words", "translation", "first_sound", "queue"))
            rows.append(f"| {item['n']} | {item['heard']} | {item['translation']} | {times} |")
        else:
            rows.append(f"| {item['n']} | {item['heard']} | **Not spoken:** {item['problem']} | | | | | |")
    (out / "sentences.md").write_text("\n".join(rows) + "\n", encoding="utf-8")
    lines = [{"heard": item["heard"], "translation": "" if item["problem"] else item["translation"]} for item in live.items]
    (out / "translations.json").write_text(json.dumps({"lines": lines}, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def build(args, emit) -> LiveTranslator:
    """Check every file and setting, then put the pipeline together. Nothing is sent yet."""
    settings = load_settings(args.settings)
    if not 200 <= args.silence_ms <= 2000:
        raise ValueError("--silence-ms must be between 200 and 2000.")
    embedding = load_my_voice(args.my_voice, settings["hear"]) if args.my_voice else None
    interpreter = Interpreter(settings, None if args.llm else args.replay)
    speaker = Speaker(TimbreClient().api_key, settings["hear"], settings["stock_voice"], embedding)
    return LiveTranslator(settings, interpreter, speaker, args.silence_ms, emit)


def voice_name(args, settings: dict) -> str:
    return "the speaker's cloned voice" if args.my_voice else f"the stock voice {settings['stock_voice']}"


def translate(args) -> None:
    speech = read_mono(args.audio)
    live = build(args, print_item)
    s, (rate, pcm) = live.settings, speech
    print(f"{args.audio.name}: {len(pcm) / 2 / rate:.1f} s of {LANGUAGES[s['speak']][0]}, streamed at real speed. "
          f"The listener hears {LANGUAGES[s['hear']][0]} in {voice_name(args, s)}.")
    asyncio.run(live.run(play_at_real_speed(pcm, rate), rate))
    if not live.items:
        raise ValueError(f"Prisma heard no speech in {args.audio.name}. Check that it has a voice in it, in {LANGUAGES[s['speak']][0]}.")
    save(live, args.out, s, speech)
    print(f"{summary(live)}.")
    print(f"Saved conversation.wav, translation.wav, sentences.md and translations.json to {args.out}. {usage(live)}")


# ---------------------------------------------------------------------------
# serve: the same pipeline with your microphone, in a web page
# ---------------------------------------------------------------------------

async def microphone(chunks: asyncio.Queue):
    """Frames of exactly 1,024 bytes from whatever sizes the browser sends, until it stops or the session is full."""
    buffer, start = b"", time.monotonic()
    while time.monotonic() - start < SESSION_S and (chunk := await chunks.get()) is not None:
        buffer += chunk
        while len(buffer) >= FRAME_BYTES:
            yield buffer[:FRAME_BYTES]
            buffer = buffer[FRAME_BYTES:]


def serve(args) -> None:
    from aiohttp import WSMsgType, web

    settings = build(args, None).settings  # find mistakes in the files now, not when someone presses Start
    sample = read_mono(args.audio)
    busy = asyncio.Lock()

    async def page(_request):
        return web.FileResponse(HERE / "translator.html")

    async def websocket(request):
        # Any web page can try to open a connection to this computer. Only our own page may spend your credits.
        if request.headers.get("Origin") not in (f"http://127.0.0.1:{args.port}", f"http://localhost:{args.port}"):
            raise web.HTTPForbidden(text="Open the page from this program.")
        socket = web.WebSocketResponse(max_msg_size=2**20)
        await socket.prepare(request)
        await socket.send_json({"event": "config", "data": {
            "speak": LANGUAGES[settings["speak"]][0], "hear": LANGUAGES[settings["hear"]][0],
            "speak_code": settings["speak"], "hear_code": settings["hear"],
            "voice": voice_name(args, settings), "rate": VOICE_RATE}})
        first = await socket.receive()  # {"source": "sample"} or {"source": "mic", "rate": 48000}
        if first.type != WSMsgType.TEXT:
            return socket
        start = json.loads(first.data)
        if busy.locked():
            await socket.send_json({"event": "error", "data": "The translator is already running in another tab."})
            return socket
        if start.get("source") == "mic" and start.get("rate") not in STREAM_RATES:
            await socket.send_json({"event": "error", "data": f"This microphone runs at {start.get('rate')} Hz, which Prisma can't "
                                                              "take. Set it to 48000 Hz in your computer's sound settings."})
            return socket
        async with busy:
            events, chunks = asyncio.Queue(), asyncio.Queue()

            def emit(kind, data) -> None:
                print_item(kind, data)
                events.put_nowait((kind, data if kind == "sound" else dict(data)))

            async def listen() -> None:  # microphone sound from the page, until Stop or the tab closes
                async for message in socket:
                    if message.type == WSMsgType.BINARY:
                        chunks.put_nowait(message.data)
                    elif message.type == WSMsgType.TEXT:
                        break
                chunks.put_nowait(None)

            async def send() -> None:
                while (event := await events.get()) is not None:
                    kind, data = event
                    try:
                        await (socket.send_bytes(data) if kind == "sound" else socket.send_json({"event": kind, "data": data}))
                    except ConnectionError:
                        return  # the tab was closed

            live = build(args, emit)
            rate, frames = (start["rate"], microphone(chunks)) if start["source"] == "mic" else (
                sample[0], play_at_real_speed(sample[1], sample[0]))
            print(f"Started: {start['source']}.", flush=True)
            listener, sender = asyncio.create_task(listen()), asyncio.create_task(send())
            job = asyncio.create_task(live.run(frames, rate))
            if start["source"] != "mic":  # Stop ends the sample at once; a microphone run finishes its last sentence
                listener.add_done_callback(lambda _: job.cancel())
            try:
                await job
                events.put_nowait(("done", {"summary": summary(live)}))
            except asyncio.CancelledError:
                events.put_nowait(("done", {"summary": "Stopped"}))
            except (TimbreError, ValueError, OSError) as err:
                print(f"  Error: {err}", flush=True)
                events.put_nowait(("error", {"message": str(err)}))
            events.put_nowait(None)
            await sender
            listener.cancel()
            if live.items:
                save(live, args.out, settings, None)
            print(f"{summary(live)}. {usage(live)}", flush=True)
        await socket.close()
        return socket

    app = web.Application()
    app.add_routes([web.get("/", page), web.get("/ws", websocket)])
    print(f"Open http://127.0.0.1:{args.port} in your browser. The voice is {voice_name(args, settings)}. "
          "Press Ctrl+C here to stop.", flush=True)
    web.run_app(app, host="127.0.0.1", port=args.port, access_log=None, print=None)
    print("Stopped.")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = parser.add_subparsers(dest="command", required=True)
    m = sub.add_parser("make-sample", help="voice the sample speaker with Timbre 3")
    m.add_argument("--sample", type=Path, default=HERE / "sample_speaker.json")
    m.add_argument("--out", type=Path, default=HERE / "sample_speaker")
    m.add_argument("--force", action="store_true", help="replace the sample that comes with this cookbook")
    c = sub.add_parser("clone", help="clone a voice from a recording of its owner giving consent")
    c.add_argument("--consent", type=Path, default=HERE / "consent.json")
    c.add_argument("--out", type=Path, default=HERE / "out/my_voice.json")
    t = sub.add_parser("translate", help="translate a recording as if it were being spoken now")
    s = sub.add_parser("serve", help="translate your microphone in a web page")
    for p in (t, s):
        p.add_argument("--audio", type=Path, default=HERE / "sample_speaker/speech.wav", help="16-bit WAV")
        p.add_argument("--settings", type=Path, default=HERE / "translator.json")
        p.add_argument("--my-voice", type=Path, help="speak in the cloned voice in this file, made by clone")
        p.add_argument("--silence-ms", type=int, default=600, help="how long a pause ends a sentence (default 600)")
        p.add_argument("--llm", action=argparse.BooleanOptionalAction, default=True,
                       help="--no-llm replays --replay instead of asking Evon (free)")
        p.add_argument("--replay", type=Path, default=HERE / "sample_translations.json")
        p.add_argument("--out", type=Path, default=HERE / "out")
    s.add_argument("--port", type=int, default=8765)
    args = parser.parse_args()

    if args.command == "make-sample":
        keep_sample(args.out, HERE / "sample_speaker", args.force)
        make_sample(args.sample, args.out)
    elif args.command == "clone":
        clone(args.consent, args.out)
    elif args.command == "translate":
        translate(args)
    else:
        serve(args)


if __name__ == "__main__":
    run(main)
```

</details>
