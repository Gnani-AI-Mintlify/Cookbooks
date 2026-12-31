# Make an interactive audio story with your own branching script

> **Reading this in VS Code, Notepad or TextEdit?** You're looking at the raw text, full of symbols like `#`, `**`, `|` and `` ``` ``. In **VS Code**, press **Ctrl + Shift + V** (Mac: **Cmd + Shift + V**) to see the formatted page, with real headings, bold text, tables and clickable links. On GitHub the page is formatted automatically.

Make an interactive audio story in Hindi or English: listeners hear a scene, choose what happens next, and reach one of several endings. Gnani's Timbre 3 text-to-speech voices every scene, and you get one web page to share. No coding needed.

> **Hear the result first:** open [sample.mp3](sample.mp3). It is 45 seconds, in Hindi. You hear the temple scene, the narrator reading the two choices, and the ending you reach by pressing 2. The words are in [story.txt](story.txt).

![Two phone screens in Hindi: two large numbered buttons for the choice, and a scene playing with its words shown](player.png)

| | |
|---|---|
| **Time needed** | About 15 minutes the first time |
| **Difficulty** | Beginner, no coding needed. You write the story in a plain text file. |
| **Language of the sample** | Hindi. English is also ready to use. See [Which languages does this work with?](#which-languages-does-this-work-with) |
| **What else you need** | A web browser. No microphone. |

## Contents

1. [What this does, in plain words](#what-this-does-in-plain-words)
2. [How does the listener choose?](#how-does-the-listener-choose)
3. [Which languages does this work with?](#which-languages-does-this-work-with)
4. [What's in this folder](#whats-in-this-folder)
5. [Before you start (one time only)](#before-you-start-one-time-only)
6. [How to copy the commands in this guide](#how-to-copy-the-commands-in-this-guide)
7. [Run it, step by step](#run-it-step-by-step)
8. [Make it your own](#make-it-your-own)
9. [Share your story](#share-your-story)
10. [If something goes wrong](#if-something-goes-wrong)
11. [How it works, in one picture](#how-it-works-in-one-picture)
12. [For developers: how the code works](#for-developers-how-the-code-works)
13. [Before you publish](#before-you-publish)
14. [Next steps](#next-steps)
15. [Common questions](#common-questions)

## What this does, in plain words

An **interactive audio story** is a branching story, like a simple audio game. A scene plays, the narrator asks what to do, and your choice decides the next scene.

The sample is *Aakhiri Daak* (आख़िरी डाक, "The Last Post"), written for this cookbook. You are a postman in Devgarh, a made-up hill town, on your last day at work. A letter falls out from behind a cupboard. It is thirty years late. It has 13 scenes and 5 endings.

**You give it one text file:**

| File | What's in it | Example from the sample |
|---|---|---|
| [story.txt](story.txt) | The voices, the scenes and the choices | `CHOICE: पुल पार करने के लिए -> yellow house` ("To cross the bridge") |

**You get** one file, `index.html`. It is a web page with the player and all the sound inside.

The page never contacts Gnani and needs no key, because every line is voiced beforehand. You write every scene and every path. No AI adds to the story.

## How does the listener choose?

**With large buttons on a phone, or number keys on a keyboard.** The narrator reads every choice aloud, so it can be done with eyes closed.

| Way to choose | Used here? | Why |
|---|---|---|
| Large buttons and number keys | **Yes** | They work with no microphone, no internet and no waiting |
| Speaking the choice | No | It needs a microphone, a running server to protect your key, and a speech request for every choice |
| Phone keypad, on a call | No | It needs a phone number and a telephone company. For real calls, see cookbook 68, **Pharmacy refill reminder calls with Twilio**. |

Four things make it work without looking:

- **The action comes before the number:** "To cross the bridge, press one." [Guidelines for phone menus](https://oa.mo.gov/sites/default/files/CC-Access-InteractiveVoiceRecognition-IVR-Guidelines112806.pdf) advise this, because the listener doesn't have to hold a number in mind.
- **The buttons fill the screen in order.** With two choices, the top half is 1 and the bottom half is 2.
- **The choices are read again** after 10 seconds of silence, up to two times. After that the page waits quietly.
- **Endings speak too.** The narrator says how to start again, and how to go back to the last choice.

| Key | What it does |
|---|---|
| **1** to **4** | Choose. This works as soon as the narrator starts reading the choices. |
| **0** | Hear this scene again |
| **9** | Go back to the last choice |
| **Space** | Pause or play. If you moved to a button with **Tab**, it presses that button. |
| **Right arrow** | Skip to the choice |

Someone who can't hear the voices can press the button that shows the words. A screen reader may use the number keys for itself. In that case, move to a choice with **Tab** and press **Enter**.

## Which languages does this work with?

This Timbre 3 audio story maker is tested in Hindi, and English is included. You write the story. Nothing is translated for you.

| `LANGUAGE:` in your file | Write the story in | What to expect |
|---|---|---|
| `hi-IN` | Hindi, in Hindi script | **Recommended.** This is what the sample uses and what was tested. |
| `en-IN` | English | The buttons and the narrator's ready-made sentences are included. **The voices were not tested in English**, only the test run. |
| Another language | That language, in its own script | **Not tested.** First add its words to [words.json](words.json) ([how](#add-a-language)). |

**Why Hindi script and not English letters?** The voice reads exactly what you write. The same word typed in English letters can be read in more than one way. **Hindi typed in English letters is not recommended, and not tested.**

> **Tip: typing in Hindi script without a Hindi keyboard.** Use [Google Input Tools](https://www.google.com/inputtools/try/) or the Hindi keyboard built into Windows, Mac or your phone. You type `chitthi` in English letters and it turns into `चिट्ठी` as you go. Paste the result into your file.

## What's in this folder

| File | What it is | Do you need to change it? |
|---|---|---|
| [make_story.py](make_story.py) | **The program itself.** You run this. | No |
| [dry_run.py](dry_run.py) | **The tester.** Runs the program against a pretend Gnani service, so nothing is sent to Gnani ([Step 4](#step-4-do-a-test-run)). | No |
| [story.txt](story.txt) | **The story:** voices, scenes and choices. | **Yes**, to use your own ([how](#write-your-own-story)) |
| [words.json](words.json) | The narrator's ready-made sentences and the button names, in Hindi and English. | Only to reword them or add a language |
| [player_template.html](player_template.html) | The empty player page that the program fills in. | Only to change colours |
| [.env.example](.env.example) | **A template for your private API key.** You copy it to a file called `.env`. | **Yes, once** ([Step 3](#step-3-add-your-api-key)) |
| [requirements.txt](requirements.txt) | The list of Python add-ons this program needs. | No |
| [sample.mp3](sample.mp3), [player.png](player.png) | What the result sounds and looks like. | No |
| `out/` | Appears after your first run. Your story is saved here. | No |
| `.venv/` | Appears after [Step 1](#step-1-make-a-private-python-space). Python's private copy of the add-ons. | No |

**Everything you need is in this folder.** You don't need any other folder or download besides Python, the add-ons from [Step 2](#step-2-install-the-add-ons) and your API key.

## Before you start (one time only)

You need Python, an API key and a terminal. If you have already done this for another cookbook, go straight to [How to copy the commands](#how-to-copy-the-commands-in-this-guide).

### 1. Python 3.10 or newer

Python is the language this program is written in.

- **Windows:** download it from [python.org/downloads](https://www.python.org/downloads/). When the installer opens, **tick "Add python.exe to PATH"** at the bottom before you click **Install**.
- **Mac:** download it from [python.org/downloads](https://www.python.org/downloads/) and run the installer.

### 2. A Gnani API key

This is a password that lets the program use Gnani's voices through your account. Sign up at [app.gnani.ai](https://app.gnani.ai) and copy your key. It starts with `vach_`. **Steps 1 to 4 work without a real key**, so you can try the test run first.

### 3. A terminal open in this folder

A **terminal** is a window where you type commands. On Windows it is called **PowerShell**; on a Mac it is called **Terminal**.

- **Windows:** open this folder (`097-interactive-audio-story`) in File Explorer. Click the address bar at the top, type `powershell` and press **Enter**. A blue or black window opens, already inside this folder.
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

This creates a folder called `.venv` that keeps this program's add-ons (ready-made Python code it uses, listed in [requirements.txt](requirements.txt)) separate from the rest of your computer.

**1a. Create the space** (only once; it prints nothing when it works):

**Windows:**

```powershell
python -m venv .venv
```

**Mac:**

```bash
python3 -m venv .venv
```

**1b. Switch it on** (this is called "activating" it):

**Windows:** PowerShell blocks this command by default, so first run **one** of these two. If you are not sure, use Option A. If you already ran Option B before, go straight to the command that switches it on.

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

**3c. Paste your key** right after the `=` sign. The file already has a line `GNANI_API_KEY=`; when you're done it looks like this (with your real key):

```text
GNANI_API_KEY=vach_abc123yourkeyhere
```

No quotes and no spaces. No key yet? Leave it empty for now and add it before Step 5. **Save the file and close the editor**, then go back to the terminal.

> **Mac:** files that start with a dot are hidden. Press **Cmd + Shift + .** in Finder to see them.

### Step 4: Do a test run

This checks the story and runs the whole program with a pretend voice. **Nothing is sent to Gnani.** It tells you how many characters a real run would use.

**Windows:**

```powershell
python dry_run.py make_story.py make --out out/test_story
```

**Mac:**

```bash
python3 dry_run.py make_story.py make --out out/test_story
```

**You should see** one line per scene, then a summary. In this box, `...` stands for lines left out:

```text
  post office     2 choices   24.9s  voiced now
  open letter     2 choices   22.2s  voiced now
  bridge          2 choices   14.2s  voiced now
  ...
  open window     ending      15.5s  voiced now
Saved 13 scenes to out\test_story\test.html (225 s of audio, 2.6 MB). Characters: 2901
[dry run] 52 request(s), 2901 characters
```

(On a Mac the file is shown as `out/test_story/test.html`.)

A request is one line sent to the voice service, and characters are the letters, spaces and marks in it. In a test run, both are only counted, not sent.

**To try the test page,** open the `out` folder inside this folder, then `test_story`, and double-click `test.html`. It beeps instead of speaking, and says that it is a test. That's expected.

### Step 5: Run it for real

**Where to type this:** in the same terminal window as Steps 1 to 4. Check the line still starts with `(.venv)`. If you closed the window, open a new terminal in this folder ([how](#3-a-terminal-open-in-this-folder)) and run [Step 1b](#step-1-make-a-private-python-space) first. This step uses the real key you saved in [Step 3](#step-3-add-your-api-key), and **uses credits on your Gnani account**: the sample sends 2,901 characters.

**Windows:**

```powershell
python make_story.py make
```

**Mac:**

```bash
python3 make_story.py make
```

This takes about a minute. **You should see:**

```text
  post office     2 choices   26.6s  voiced now
  open letter     2 choices   23.9s  voiced now
  bridge          2 choices   16.0s  voiced now
  ...
  open window     ending      17.1s  voiced now
Saved 13 scenes to out\story\index.html (243 s of audio, 2.8 MB). Characters: 2901
```

The voices vary a little each time, so your lengths may differ slightly. Run it again and every line says `already saved`, with `Characters: 0`. If you change one line of the story, only that line is sent.

### Step 6: Play your story

Open the `out` folder inside this folder, then `story`. **Double-click `index.html`.** It opens in your browser and works without internet.

Press **1** or tap the large button to start. Close the page halfway and open it again: it offers to carry on from the same scene.

**To find all five endings,** press these numbers at the choices: 2 1 1, then 2 1 2, 1 1 2, 1 1 1 1 and 1 1 1 2. After an ending, press **1** to start again.

| In `out/story` | What it is | What to do with it |
|---|---|---|
| `index.html` | The finished story | Share this file ([how](#share-your-story)) |
| `clips/` | One recording per line | Keep it on your computer. It lets a re-run skip lines that haven't changed. Don't share it. |

## Make it your own

### Write your own story

1. Make a new file in this folder and name it `my_story.txt`.
2. Paste the small story below, which works as it is, and change the words.
3. Check it, then make it, with the commands below.

> **Save it as plain text, UTF-8.** Notepad and VS Code do this by default. **In TextEdit (Mac), first choose Format > Make Plain Text**, or the program can't read the file.

```text
TITLE: The Night Bus
LANGUAGE: en-IN
ABOUT: A made-up story. The voices are made by a computer.
VOICE NARRATOR: Vasudha
VOICE DRIVER: Prakash

SCENE: bus stop
NARRATOR: It is midnight. An empty bus stops in front of you.
DRIVER: Last bus. Are you coming?
CHOICE: To get on the bus -> bus
CHOICE: To walk home -> walk

SCENE: bus
NARRATOR: You sit down. Every seat has a flower on it.
DRIVER: <giggle> It is my last day at work too.
ENDING: The last passenger

SCENE: walk
NARRATOR: You walk for a while. Then the same bus stops beside you again.
GO: bus stop
```

What each line means:

| Line | What it means | Rules |
|---|---|---|
| `TITLE:` | The name of the story | **Needed** |
| `LANGUAGE:` | The language of the whole story | **Needed**: `hi-IN` or `en-IN` |
| `ABOUT:` | A small note on the first page | Optional |
| `VOICE NAME:` | Gives a speaker one of [the 13 voices](#the-13-voices) | **Needed** for every speaker, above the first `SCENE:`. `NARRATOR` must be there, because the narrator reads the choices. |
| `SCENE:` | Starts a scene and names it | **Needed**. The first scene is where the story starts. Listeners never see the name. |
| `NAME:` and words | One line that a speaker says | Up to 1,000 characters (one Timbre 3 request can hold 2,048). Put it above the choices. |
| `CHOICE: words -> scene` | One thing the listener can do, and the scene it leads to | 2 to 4 in a scene |
| `GO: scene` | Goes on without asking | Use it to join two paths |
| `ENDING: name` | The story ends here | At least one in the story |
| `# words` | A note to yourself | Never spoken |

**Every scene ends in one of three ways:** choices, `GO:` or `ENDING:`.

**Write a choice so that it fits before "press one".** In English, start with "To": "To get on the bus, press one." In Hindi, end with "के लिए": "पुल पार करने के लिए, एक दबाइए।"

Speaker names can be in Hindi, as in the sample. They appear on the page when a listener shows the words.

**Check your story.** This looks for scenes that lead nowhere, choices that point to a missing scene, scenes nobody can reach, and loops with no way out. It sends nothing and needs no key:

**Windows:**

```powershell
python make_story.py check --story my_story.txt
```

**Mac:**

```bash
python3 make_story.py check --story my_story.txt
```

**You should see:**

```text
No problems found. The Night Bus: 3 scenes, 1 ending(s).
Shortest way to each ending (the numbers to press):
  1          The last passenger
```

If something is wrong, the program lists **every problem at once, with its line number**. For example:

```text
Error: my_story.txt has 2 problem(s). Nothing was sent.
  line 11: There is no scene called "wlak". Did you mean "walk"?
  line 18: Nobody can reach scene "walk". No path from the first scene leads to it.
```

Then make it:

**Windows:**

```powershell
python make_story.py make --story my_story.txt --out out/my_story
```

**Mac:**

```bash
python3 make_story.py make --story my_story.txt --out out/my_story
```

### Tips for a story people listen to

- **Keep scenes under about 25 seconds.** The sample's scenes and choices take 12 to 27 seconds together.
- **Say who is in the scene.** A listener can't see a new character come in.
- **Remember every way into a scene.** The story doesn't know what the listener did before. In the sample, the temple scene must make sense to someone who hasn't opened the letter.
- **Loops are fine if there is a way out.** In the sample you can walk in circles in the forest, but one choice leads on to the temple.
- **Join paths.** Every fork doubles the writing if the paths never meet. In the sample, several paths lead back to the bridge.
- **Play every ending yourself.** `check` prints the numbers to press for each one.

### Add a language

1. Open [words.json](words.json) and copy the whole `en-IN` block.
2. Paste it after the last block, with a comma between them, and change `en-IN` to your language's code, such as `mr-IN`.
3. Translate the words in quotes on the right side. Keep `{choice}`, `{number}`, `{ending}`, `{found}` and `{all}` exactly as they are.

### Change a voice

Change the name after `VOICE ...:`. Only that speaker's lines are sent again.

#### The 13 voices

Timbre 3 voices in this cookbook: 7 female and 6 male. Write the name exactly as shown, with a capital first letter. If you use a name that isn't on this list, the program stops before sending anything and shows you the list.

| Voice | | Voice | |
|---|---|---|---|
| Avinash | male | Chetana | female |
| Shivani | female | Vasudha | female |
| Lakshmi | female | Harshad | male |
| Kalpana | female | Riyaa | female |
| Shubham | male | Tarika | female |
| Prakash | male | Devansh | male |
| Yashraj | male | | |

You can listen to the voices in the Gnani docs at [docs.gnani.ai](https://docs.gnani.ai). Give speakers who share a scene clearly different voices.

### Add feelings with audio tags

**Audio tags** are words in angle brackets that change how a line is spoken. In the sample, Chhotu giggles when he finds you in the forest: `<giggle> मिल गए!` The effect of a voice tag lasts until the next tag or the end of the line. Tags are never shown on the page.

**Only these 13 tags work:**

| Kind | Tags |
|---|---|
| Laughter | `<giggle>` `<laugh>` |
| Breath | `<sigh>` `<exhales>` `<sniffles>` `<yawns>` `<coughs>` `<clears throat>` |
| Voice | `<whispers>` `<shouting>` `<excited>` |
| Pace | `<slow>` |
| Silence | `<pauses>` (about half a second) |

If you make a typo like `<wisper>`, the program stops and tells you **before anything is sent**.

## Share your story

`index.html` holds everything, so you share one file. The sample is 2.8 MB, and each extra minute adds about 0.7 MB.

| Way | How | Good to know |
|---|---|---|
| **To someone's computer** | Send the file by email or a shared drive. They download it and double-click. | Works without internet. |
| **To phones** | Put the file online and send the link. | **Don't send the file itself to a phone.** Chat and mail apps often show a preview in which buttons don't work. |

**Two places to put it online.** Neither was tried for this guide, and both make the story public if you choose so:

- **[itch.io](https://itch.io/docs/creators/html5)**, a site for games and interactive stories. Create a project, choose HTML as the kind of project, and upload `index.html` as it is. Its guide says a single HTML file doesn't need to be zipped.
- **GitHub Pages**, if you have a GitHub account. Make a public repository, upload `index.html`, then open **Settings > Pages** and choose the `main` branch.

Upload only `index.html`. **Never upload `.env`: it holds your key.** To change the story later, run `make` again and upload the new `index.html` in place of the old one.

**Try the link on a real phone before you send it to many people.** This cookbook was tested at phone size on a computer, not on a phone.

## If something goes wrong

The program checks your story before it sends anything. Find the message you see:

| You see | What it means | How to fix it |
|---|---|---|
| `running scripts is disabled on this system` (Windows) | Windows blocks the activate command by default. | Run Option A or Option B from [Step 1b](#step-1-make-a-private-python-space), then run `.venv\Scripts\activate` again. If it is still blocked, your company may control this setting: type `cmd`, press **Enter**, and run `.venv\Scripts\activate` there. |
| `python is not recognized` or the Microsoft Store opens (Windows) | Python isn't installed, or "Add python.exe to PATH" wasn't ticked. | Run the Python installer again, choose **Modify**, and tick **Add Python to environment variables**. Then close and reopen the terminal. |
| `command not found: python` (Mac) | A Mac calls it `python3`. | Use the **Mac** boxes in this guide, which all say `python3`. |
| `No module named 'dotenv'`, `'requests'` or `'lameenc'` | The add-ons aren't installed, or `(.venv)` isn't active. | Run [Step 1b](#step-1-make-a-private-python-space), then [Step 2](#step-2-install-the-add-ons) again. |
| `Error: Set GNANI_API_KEY in your environment or in a .env file.` | The program can't find your key. | Check there is a file named exactly `.env` (not `.env.txt`) in this folder, with your key in it. See [Step 3](#step-3-add-your-api-key). |
| `Error: GNANI_API_KEY should start with vach_...` | The key was pasted with extra characters. | Open `.env` and make sure the line is `GNANI_API_KEY=vach_...` with no quotes or spaces. |
| `Timbre API returned 401` or `403` | The key is wrong or has expired. | Copy a fresh key from [app.gnani.ai](https://app.gnani.ai). |
| `Error: File not found: my_story.txt` | The file name is wrong, or the file isn't in this folder. | Check the spelling, and that it isn't saved as `my_story.txt.txt`. |
| `Error: out is a folder. Give the name of the story file, like my_story.txt.` | The name after `--story` is a folder. | Give the file's name. |
| `Error: my_story.txt isn't saved as UTF-8 text. ...` | The file wasn't saved as plain UTF-8 text. | Save it again as UTF-8. In TextEdit, choose **Format > Make Plain Text** first. |
| `Error: my_story.txt has 3 problem(s). Nothing was sent.` | Each line under it is one problem. | Fix them using the rows below, then run `check` again. |
| `Scene "tree" leads nowhere. ...` | The scene has no choices, `GO:` or `ENDING:`. | Add one of the three at its end. |
| `There is no scene called "tempel". ...` | A choice or `GO:` points to a missing scene. | Fix the spelling, or write that scene. |
| `Nobody can reach scene "letterbox". ...` | No path leads to it. | Add a choice that points to it, or delete it. |
| `This is a loop with no way out: "forest", "tree". ...` | A listener who gets there can never finish. | Let one choice in these scenes lead towards an ending. |
| `The story has no ending. ...` | There is no `ENDING:` line. | Add one to the last scene of a path. |
| `Scene "bridge" mixes CHOICE, GO and ENDING. Keep one kind.` | A scene can go on in one way only. | Keep one kind. |
| `Scene "bridge" has only one choice. ...` | One choice is not a choice. | Add another, or use `GO:`. |
| `Scene "bridge" has 5 choices. The most is 4, ...` | That is too many to remember by ear. | Split them over two scenes. |
| `Scene "bridge" has nothing to say. ...` | There is no spoken line in it. | Add a `NARRATOR:` line. |
| `Write a choice like this: ...` | The arrow or the scene name is missing. | Write the words, then `->`, then the scene. |
| `"To cross" is already a choice in this scene.` | Two choices have the same words. | Reword one. |
| `This scene already has GO. Keep one.` (or `ENDING`) | It is there twice. | Delete one. |
| `This line comes after CHOICE, GO or ENDING. ...` | A spoken line is below the choices. | Move it above them. |
| `NARRATOR: comes before the first SCENE: line.` | A line is above the first scene. | Add `SCENE:` and a name above it. |
| `There is already a scene called "forest", on line 34.` | Two scenes share a name. Capital letters don't make a difference. | Rename one, and the choices that lead to it. |
| `"..." has no name in front. ...` | A line doesn't start with a speaker, often because a long line was broken in two. | Join it to the line above, or add the speaker. |
| `"KAMALA" has no voice. ...` | The speaker's name is misspelled, or its `VOICE` line is missing or too low in the file. | Fix the spelling, or put the `VOICE` line above the first scene. |
| `"The clock showed 5..." has no speaker in front. ...` | The line has a colon in it, but no speaker. | Start it with a speaker, like `NARRATOR:`. |
| `"giggle" is in the wrong brackets, ...` | Only angle brackets make a tag. | Write it like `<giggle>`. |
| `There is nothing after NARRATOR:` | The line is empty. | Add the words, or delete it. |
| `"Vasuda" is not a voice this cookbook uses. ...` | The voice name is misspelled. | Use a name from [the 13 voices](#the-13-voices), exactly as written. |
| `A speaker can't be called GO, ...` | That word has its own meaning. | Choose another name. |
| `Unknown audio tag(s) ['wisper']. ...` | A tag is misspelled or not supported. | Fix it using the [list of 13 tags](#add-feelings-with-audio-tags). |
| `There is a stray < or >. ...` | A tag isn't closed. | Write it like `<sigh>`. |
| `There are no words to say here.` | The line has only a tag or a full stop. | Add words, or delete the line. |
| `This line has 1500 characters. The most is 1000. ...` | It is too long for one recording. | Split it into two lines with the same speaker. |
| `There is no TITLE: line.`, `There is no LANGUAGE: line. ...`, `There is no VOICE NARRATOR: line. ...` or `There are no scenes. ...` | A needed line is missing. | Add it, as in the [small story](#write-your-own-story). |
| `Error: "ta-IN" is not in words.json. ...` | The narrator has no ready-made sentences in that language. | Use `hi-IN` or `en-IN`, or [add the language](#add-a-language). |
| `Error: words.json is broken near line 12: ...` or `Error: words.json: "restart" is missing ...` | Something was broken while changing `words.json`. | Look at that line and the one above it, and compare with the `en-IN` block. |
| `Error: --out must be a folder, ...` | The name after `--out` belongs to a file. | Give a folder name, like `out/my_story`. |
| `Error: Timbre sent audio in an unexpected format. ...` | The sound isn't what was asked for. | Run it again. |
| `Retrying (1 of 3): the API returned 429` or `sent back empty audio` | Gnani's service is busy, or had a short hiccup. | Nothing. The program tries again by itself. |
| `Error: The API returned 429 on all 4 tries ...` | Too many requests in a short time, for example from another program using the same key. | Wait a minute and run the same command. Finished lines are not sent again. |
| `.env.txt` instead of `.env` (Windows) | Notepad added `.txt` when saving. | Run `ren .env.txt .env` in the terminal. |
| The page says that the sound didn't play | The browser blocked it, or the phone interrupted it. | Tap **Play** on the page. |
| The page beeps, and says it is a test | You opened `test.html`, made with `dry_run.py`. | Do [Step 5](#step-5-run-it-for-real) and open `index.html`. |
| The number keys do nothing | A scene is still playing. | Wait for the choices, or press the right arrow. |

## How it works, in one picture

```mermaid
flowchart LR
  A[story.txt] --> B[Check every path]
  B --> C[Timbre 3 reads<br/>each line once]
  C --> D[Scenes and<br/>spoken choices]
  D --> E[index.html,<br/>one page]
  E --> F[Listener chooses]
  F --> E
```

Reading it left to right:

1. **story.txt** holds your scenes and choices.
2. **Check every path** stops the run if a listener could get stuck.
3. **Timbre 3 reads each line once**, in the speaker's voice.
4. **Scenes and spoken choices** are joined from those lines.
5. **index.html** is the player with all the sound inside.
6. **Listener chooses**, and the page plays the next scene.

## For developers: how the code works

The builder is a Python script, [make_story.py](make_story.py). The player is one file with no libraries, [player_template.html](player_template.html).

**Where to change things:**

- **Voices** are the `VOICE` lines in the story file, not in the script.
- **Pauses, limits and audio settings** are the constants just below the `timbre-client` block. Changing `LINE_GAP` or `CHOICE_GAP` sends nothing again, because silence is added when the clips are joined.
- **Audio format:** `AUDIO` must stay 16-bit mono WAV, and only its sample rate can change. For another format in the page, change `to_mp3()` and `audio/mpeg` in the template.
- **Speaking speed:** pass `speed=` to `synthesize()` in `ClipStore.get()`, and add it to `entry` there. Without that, clips saved at the old speed are used again.
- **Another input format:** return a `Story` with the same fields as `read_story()` does.

The main pieces:

| Part | What it does |
|---|---|
| `timbre-client` block (top) | A small client for the Timbre 3 REST API, shared by every cookbook. It retries empty audio and fixes the WAV header. If you change it, change it in the other cookbooks too. |
| [dry_run.py](dry_run.py) (separate file) | Swaps `requests.post` for a fake that returns a beep of 0.08 s per character. Logs every request to `out/dry_run_requests.json`. |
| `read_story()`, `add_line()`, `add_way_on()` | Parse `story.txt` and collect every problem with its line number. |
| `check_scenes()`, `reach()` | Check the graph of scenes. |
| `shortest_routes()` | Breadth-first search for the keys that lead to each ending. |
| `load_words()`, `check_words()` | Read `words.json`, and check a translation before anything is sent. |
| `ClipStore` | Voices a line with Timbre 3, or finds it in `clips/`. |
| `spoken_choices()` | Builds "To cross the bridge, press one." from `words.json`. |
| `cmd_make()` | Joins the lines, encodes MP3 and fills the template. |

### Checking the paths

The story is a directed graph. Two walks with the same function find both kinds of mistake:

```python
reached, finishing = reach([next(iter(scenes))], links), reach(stops, back)
...
trapped = [key for key in scenes if key in reached and key not in finishing]
```

- Forwards from the first scene: anything not reached is lost.
- Backwards from every scene where the story stops: a scene that is reached but not found here is in a loop with no way out.
- `stops` includes dead ends and missing scenes, so one mistake isn't also reported as a loop.
- If a line can't be read, its scene is marked `broken`, and checks that depend on it stay quiet.
- Scene and speaker names are compared after `name_key()`: Unicode NFC, case-folded, with zero-width joiners removed. Two names that look the same are the same.

### Lines are named by their content

The script saves each Timbre 3 clip under a hash of its text, voice and settings, so unchanged lines are not sent again:

```python
entry = {"text": text, "voice": voice, "language": self.language, "model": MODEL, "audio": AUDIO}
key = hashlib.sha256(json.dumps(entry, sort_keys=True).encode()).hexdigest()[:16]
real, beep = self.folder / f"{key}.wav", self.folder / f"{key}_test.wav"
```

- Moving a scene or changing where a choice leads sends nothing.
- Beeps have their own file names and their own page, `test.html`. A real run never uses them, and deletes them when it finishes.
- The page is written after every line is voiced. A run that fails halfway leaves the old story as it was.
- `clips/` keeps old recordings, so going back to earlier words sends nothing. Delete the folder to free the space.

### The player

- **One `<audio>` element plays everything.** Browsers on phones allow sound only after a tap. In Safari the permission has belonged to the element ([WebKit bug 134925](https://bugs.webkit.org/show_bug.cgi?id=134925)), so the same element is given each new clip. If `play()` is still refused, a message asks for a tap.
- **Sound is stored as base64** and turned into a `Blob` when it is played. That adds a third to the size, but the story works from a double-clicked file with no server.
- **Two clips per scene:** the scene, and its choices. Repeating the choices or going back doesn't replay the scene.
- **Keys are read by position** (`event.code`), so a Hindi keyboard that types १ still works.
- **`localStorage`** holds the path so far, the endings found and the words setting. If a changed story no longer allows the saved path, the listener starts again.

The waiting time and the number of repeats are `WAIT` and `REPEATS` at the top of the script in the template.

### Commands and options

`check`:

| Option | Default | Meaning |
|---|---|---|
| `--story` | `story.txt` | The file with your story |

`make`:

| Option | Default | Meaning |
|---|---|---|
| `--story` | `story.txt` | The file with your story |
| `--out` | `out/story` | The folder to save everything in |

Defaults are found next to the script, so it runs from any folder.

## Before you publish

- **Use a story you have the right to use.** The sample is original, and so should yours be, unless the author agrees.
- **Say that the voices are made by a computer.** The `ABOUT:` line is a good spot. The sample's voices are Timbre 3 voices, not real people.
- **For children,** listen to every path yourself first.
- **The page collects nothing.** The listener's place is saved in their own browser. Your web host may keep its own visit logs.

> **Last tested:** 30 Dec 2026 with `timbre-v3.0`, Python 3.14 on Windows. All 14 choices and 5 endings of the sample were played in Chrome on a computer, at phone screen size. **Not tested:** a real iPhone or Android phone, Safari, Firefox, Mac, a screen reader, a published page, and English voices. The Hindi was not reviewed by a native speaker.

## Next steps

Other Timbre cookbooks that go well with this one:

- **Build your own audio microdramas**, for one story with no choices, as an audio file
- **AI NPC: a browser game with a talking Hindi shopkeeper**, for a character who answers freely instead of following fixed paths
- **Audio tour app for phones in Hindi and English**, for a page with numbered stops at a real place

## Common questions

- **How do I make an interactive audio story without coding?** Write the scenes and choices in a text file, run one command, and share the web page it makes. Gnani's Timbre 3 speaks every line.
- **Which languages can the story be in?** Hindi is tested. English is included, but its voices were not tested. For another language, [add its words](#add-a-language) first.
- **Which voices can I use?** The [13 Timbre 3 voices](#the-13-voices) in this guide, 7 female and 6 male. Each character can have a different one.
- **Can listeners speak their choice?** No. They tap a button or press a number key, so no microphone is needed.
- **Does the story work offline?** Making it needs internet. The finished page doesn't.
- **How many scenes can I have?** The program sets no limit. Each minute of sound adds about 0.7 MB to the page.
- **Can I import a Twine story?** No. Copy the text into the format shown in [Write your own story](#write-your-own-story).
- **Can I use my own recordings?** Not with this program. It makes every line from the text.

<details>
<summary><strong>Full script</strong> (the whole of make_story.py, for reading on the web)</summary>

```python make_story.py
"""Make an interactive audio story: one web page that plays a scene, asks the listener to choose, and carries on.

Check the story for dead ends, missing scenes and loops. Nothing is sent, and no key is needed:
    python3 make_story.py check --story story.txt
Voice every scene once with Timbre 3 and make the page:
    python3 make_story.py make --story story.txt --out out/story
"""

from __future__ import annotations

import argparse
import base64
import difflib
import hashlib
import html
import io
import json
import os
import re
import sys
import unicodedata
import wave
from array import array
from collections import deque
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

        if voice not in VOICES:  # names are case-sensitive; checking here avoids a half-finished run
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

AUDIO = AudioConfig(sample_rate=24000)  # clear speech; the WAV files are only kept on this computer
MP3_KBPS = 64  # about half a megabyte a minute, so a whole story fits in one page
MAX_LINE = 1000  # characters in one line, about 80 seconds (Timbre takes up to 2,048)
MAX_CHOICES = 4  # a listener has to remember them all, and words.json has the numbers up to four
LINE_GAP, CHOICE_GAP = 0.35, 0.5  # seconds of silence between two spoken lines, and between two choices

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
ARROW_RE = re.compile(r"\s*(?:[-–—=]+>|→)\s*")
INVISIBLE = dict.fromkeys(map(ord, "\u200b\u200c\u200d\u2060\ufeff"))  # joiners that make two equal names differ
KEYWORDS = ("TITLE", "LANGUAGE", "ABOUT", "SCENE", "CHOICE", "GO", "ENDING")


# ---------------------------------------------------------------------------
# Reading story.txt: every problem is collected, so a writer sees them all at once
# ---------------------------------------------------------------------------

def name_key(name: str) -> str:
    """Two spellings of a name that look the same are the same name: capitals, spaces and joiners don't count."""
    return " ".join(unicodedata.normalize("NFC", name).translate(INVISIBLE).casefold().split())


def plain(text: str) -> str:
    """The words a listener reads on the page: no audio tags, no double spaces."""
    return " ".join(TAG_RE.sub(" ", text).split())


def text_problem(text: str) -> str:
    """What is wrong with a text that will be spoken, or an empty string."""
    unknown = sorted({t for t in TAG_RE.findall(text) if t not in ALLOWED_TAGS})
    if unknown:
        return f"Unknown audio tag(s) {unknown}. Timbre drops unknown tags without telling you, so fix them first."
    if re.search(r"[<>]", TAG_RE.sub("", text)):
        return "There is a stray < or >. Write tags like <sigh>, with nothing missing."
    for words in re.findall(r"[\[(]([^\])]+)[\])]", text):  # (laughs) or [giggle] would be read aloud
        tag = next((t for t in (words.lower(), words.lower() + "s", words.lower()[:-1]) if t in ALLOWED_TAGS), "")
        if tag:
            return f'"{words}" is in the wrong brackets, so it would be read aloud. Write <{tag}>.'
    if not re.search(r"\w", plain(text)):
        return "There are no words to say here."
    if len(text) > MAX_LINE:
        return f"This line has {len(text)} characters. The most is {MAX_LINE}. Split it into two lines."
    return ""


class Story:
    """story.txt as Python data. scenes is a dict in file order; the first scene is where the story starts."""

    def __init__(self, path: Path):
        self.path = path
        self.title = self.about = ""
        self.language = ""
        self.voices: dict[str, str] = {}
        self.names: dict[str, str] = {}
        self.scenes: dict[str, dict] = {}
        self.problems: list[tuple[int, str]] = []

    def problem(self, line: int, message: str) -> None:
        self.problems.append((line, message))

    def near(self, wrong: str, known: dict) -> str:
        close = difflib.get_close_matches(name_key(wrong), list(known), n=1)
        return f' Did you mean "{known[close[0]]}"?' if close else ""


def read_text(path: Path) -> str:
    if path.is_dir():
        raise ValueError(f"{path} is a folder. Give the name of the story file, like my_story.txt.")
    try:
        return path.read_text(encoding="utf-8-sig")
    except UnicodeDecodeError:
        raise ValueError(f"{path.name} isn't saved as UTF-8 text. Save it again and choose UTF-8.") from None


def read_story(path: Path) -> Story:
    story, scene, unknown = Story(path), None, set()
    for number, raw in enumerate(read_text(path).splitlines(), 1):
        line = " ".join(unicodedata.normalize("NFC", raw).split())
        if not line or line.startswith("#"):
            continue
        word, colon, text = (part.strip() for part in line.partition(":"))
        kind = word.upper()
        if not colon:
            story.problem(number, f'"{line[:40]}" has no name in front. Start it with a speaker, like NARRATOR: ...')
        elif not text:
            story.problem(number, f"There is nothing after {word}:")
        elif kind.startswith("VOICE "):
            add_voice(story, number, word[6:].strip(), text)
        elif kind == "VOICE":
            story.problem(number, "Write the speaker before the colon, like VOICE NARRATOR: Vasudha")
        elif kind in ("TITLE", "LANGUAGE", "ABOUT"):
            if getattr(story, kind.lower()):
                story.problem(number, f"There is already a {kind}: line above. Keep one.")
            setattr(story, kind.lower(), text)
        elif kind == "SCENE":
            key = name_key(text)
            if key in story.scenes:
                story.problem(number, f'There is already a scene called "{text}", on line {story.scenes[key]["line"]}.')
            scene = {"name": text, "line": number, "lines": [], "choices": [], "go": None, "ending": None, "broken": False}
            story.scenes.setdefault(key, scene)
        elif kind in KEYWORDS or name_key(word) in story.voices:
            if scene is None:
                story.problem(number, f"{word}: comes before the first SCENE: line.")
            elif kind in KEYWORDS:
                add_way_on(story, scene, number, kind, text)
            else:
                add_line(story, scene, number, name_key(word), text)
        else:
            if scene:
                scene["broken"] = True
            if len(word.split()) > 3:  # a sentence with a colon in it, such as "The clock showed 5:30"
                story.problem(number, f'"{word[:40]}..." has no speaker in front. Start the line with one, like NARRATOR: ...')
            elif name_key(word) not in unknown:  # one message for each name, not for each of its lines
                story.problem(number, f'"{word[:40]}" has no voice. Add a line VOICE {word[:40]}: with one of the 13 voices '
                                      f"near the top, above the first scene.{story.near(word, story.names)}")
            unknown.add(name_key(word))
    check_settings(story)
    check_scenes(story)
    if story.problems:
        listed = "\n".join(f"  line {n}: {message}" if n else f"  {message}" for n, message in sorted(story.problems))
        raise ValueError(f"{path.name} has {len(story.problems)} problem(s). Nothing was sent.\n{listed}")
    return story


def add_voice(story: Story, number: int, speaker: str, voice: str) -> None:
    if speaker.upper() in KEYWORDS:
        story.problem(number, f"A speaker can't be called {speaker}, because that word has its own meaning here.")
    if voice not in VOICES:
        story.problem(number, f'"{voice}" is not a voice this cookbook uses. Choose one of: {", ".join(VOICES)}.')
    if name_key(speaker) in story.voices:
        story.problem(number, f"{speaker} already has a voice. Keep one VOICE line for each speaker.")
    story.voices[name_key(speaker)] = voice
    story.names[name_key(speaker)] = speaker


def add_line(story: Story, scene: dict, number: int, speaker: str, text: str) -> None:
    if scene["choices"] or scene["go"] or scene["ending"]:
        story.problem(number, "This line comes after CHOICE, GO or ENDING. Move it above them.")
    if wrong := text_problem(text):
        story.problem(number, wrong)
    scene["lines"].append((speaker, text))


def add_way_on(story: Story, scene: dict, number: int, kind: str, text: str) -> None:
    if kind == "CHOICE":
        parts = ARROW_RE.split(text)
        if len(parts) != 2 or not all(parts):
            story.problem(number, "Write a choice like this: CHOICE: To cross the bridge -> bridge")
            scene["broken"] = True
            return
        label = parts[0].rstrip(" ,.;:!?।")  # "press one" follows it in the same sentence
        if wrong := text_problem(label):
            story.problem(number, wrong)
        if name_key(label) in (name_key(c["label"]) for c in scene["choices"]):
            story.problem(number, f'"{label}" is already a choice in this scene.')
        scene["choices"].append({"label": label, "to": parts[1], "line": number})
        return
    if scene[kind.lower()]:
        story.problem(number, f"This scene already has {kind}. Keep one.")
    if kind == "ENDING" and (wrong := text_problem(text)):
        story.problem(number, wrong)
    scene[kind.lower()] = {"to": text, "line": number} if kind == "GO" else text


def check_settings(story: Story) -> None:
    if not story.title:
        story.problem(0, "There is no TITLE: line.")
    if not story.language:
        story.problem(0, "There is no LANGUAGE: line. Write LANGUAGE: hi-IN or LANGUAGE: en-IN.")
    if "narrator" not in story.voices:
        story.problem(0, "There is no VOICE NARRATOR: line. The narrator reads the choices.")
    if not story.scenes:
        story.problem(0, "There are no scenes. Add a SCENE: line.")


# ---------------------------------------------------------------------------
# The shape of the story: dead ends, missing scenes, lost scenes and loops with no way out
# ---------------------------------------------------------------------------

def ways_on(scene: dict) -> list[dict]:
    return [*scene["choices"], *([scene["go"]] if scene["go"] else [])]


def reach(start: list[str], links: dict[str, list[str]]) -> set[str]:
    seen, waiting = set(start), deque(start)
    while waiting:
        for to in links.get(waiting.popleft(), []):
            if to not in seen:
                seen.add(to)
                waiting.append(to)
    return seen


def check_scenes(story: Story) -> None:
    scenes, names = story.scenes, {key: s["name"] for key, s in story.scenes.items()}
    links: dict[str, list[str]] = {}
    back: dict[str, list[str]] = {}
    stops = []  # scenes where the story ends, on purpose or by mistake
    for key, scene in scenes.items():
        name, line = scene["name"], scene["line"]
        kinds = [bool(scene["choices"]), bool(scene["go"]), bool(scene["ending"])]
        broken = scene["broken"]  # a line in it could not be read, so counting what is there would mislead
        if not scene["lines"] and not broken:
            story.problem(line, f'Scene "{name}" has nothing to say. Add a line such as NARRATOR: ...')
        if not any(kinds) and not broken:
            story.problem(line, f'Scene "{name}" leads nowhere. End it with CHOICE: lines, GO: or ENDING:')
        if sum(kinds) > 1:
            story.problem(line, f'Scene "{name}" mixes CHOICE, GO and ENDING. Keep one kind.')
        if len(scene["choices"]) == 1 and not broken:
            story.problem(line, f'Scene "{name}" has only one choice. Add another, or write GO: {scene["choices"][0]["to"]}')
        if len(scene["choices"]) > MAX_CHOICES:
            story.problem(line, f'Scene "{name}" has {len(scene["choices"])} choices. The most is {MAX_CHOICES}, '
                                "because a listener has to remember them.")
        missing = [way for way in ways_on(scene) if name_key(way["to"]) not in scenes]
        for way in missing:
            story.problem(way["line"], f'There is no scene called "{way["to"]}".{story.near(way["to"], names)}')
        links[key] = [name_key(way["to"]) for way in ways_on(scene) if way not in missing]
        for to in links[key]:
            back.setdefault(to, []).append(key)
        if missing or broken or scene["ending"] or not any(kinds):
            stops.append(key)
    if not scenes:
        return
    if not any(scene["ending"] for scene in scenes.values()):
        story.problem(0, "The story has no ending. Add ENDING: to at least one scene.")
    reached, finishing = reach([next(iter(scenes))], links), reach(stops, back)
    unread = any(scene["broken"] for scene in scenes.values())  # its paths are unknown, so "nobody can reach" could be wrong
    for key in (k for k in scenes if k not in reached and not unread):
        story.problem(scenes[key]["line"], f'Nobody can reach scene "{names[key]}". No path from the first scene leads to it.')
    trapped = [key for key in scenes if key in reached and key not in finishing]
    if trapped:
        listed = ", ".join(f'"{names[key]}"' for key in trapped)
        story.problem(scenes[trapped[0]]["line"], f"This is a loop with no way out: {listed}. Every path from here leads "
                                                  "back here. Let one choice lead to an ending.")


def shortest_routes(story: Story) -> dict[str, list[int]]:
    """For every scene, the numbers a listener presses to get there soonest."""
    first = next(iter(story.scenes))
    routes, waiting = {first: []}, deque([first])
    while waiting:
        key = waiting.popleft()
        scene = story.scenes[key]
        for number, way in enumerate(ways_on(scene), 1):
            to = name_key(way["to"])
            if to not in routes:
                routes[to] = routes[key] + ([number] if scene["choices"] else [])
                waiting.append(to)
    return routes


def load_words(story: Story) -> dict:
    """The ready-made sentences and button names in the story's language."""
    try:
        words = json.loads(read_text(HERE / "words.json"))
    except json.JSONDecodeError as error:
        raise ValueError(f"words.json is broken near line {error.lineno}: {error.msg}. Look for a missing comma or quote.") from None
    story.language = next((code for code in words if code.lower() == story.language.lower()), story.language)
    if story.language not in words:
        raise ValueError(f'"{story.language}" is not in words.json. Use one of: {", ".join(words)}. '
                         "To add a language, copy a block in words.json and translate it.")
    check_words(words[story.language], words["en-IN"], story.language)
    return words[story.language]


def check_words(mine: dict, english: dict, language: str) -> None:
    """A translated block must have every text of the English one, with the same {placeholders}. Checked before anything is sent."""
    for part, texts in english.items():
        for name, text in texts.items():
            translated = mine.get(part, {}).get(name)
            if not translated or type(translated) is not type(text) or len(translated) < (len(text) if name == "numbers" else 1):
                raise ValueError(f'words.json: "{name}" is missing or incomplete under "{part}" in the {language} block.')
            for placeholder in re.findall(r"\{\w+\}", text) if isinstance(text, str) else []:
                if placeholder not in translated:
                    raise ValueError(f'words.json: "{name}" in the {language} block must contain {placeholder}.')


def cmd_check(args) -> None:
    story = read_story(args.story)
    load_words(story)
    routes = shortest_routes(story)
    endings = [key for key, scene in story.scenes.items() if scene["ending"]]
    print(f"No problems found. {story.title}: {len(story.scenes)} scenes, {len(endings)} ending(s).")
    print("Shortest way to each ending (the numbers to press):")
    for key in endings:
        print(f"  {' '.join(map(str, routes[key])):<10} {story.scenes[key]['ending']}")


# ---------------------------------------------------------------------------
# make: one Timbre request per spoken line, then one page with all the sound inside
# ---------------------------------------------------------------------------

def read_wav(path: Path) -> array | None:
    """The samples of a saved clip, or None if it is missing or damaged, so it is voiced again."""
    try:
        with wave.open(io.BytesIO(path.read_bytes())) as w:
            if (w.getsampwidth(), w.getnchannels(), w.getframerate()) != (2, 1, AUDIO["sample_rate"]):
                return None
            samples = array("h", w.readframes(w.getnframes()))
    except (OSError, EOFError, wave.Error, ValueError):
        return None
    return samples or None


class ClipStore:
    """Every spoken line, saved in clips/ under a name made from its text, voice, language and audio settings.

    A name made from the content means that moving a scene never sends its lines again.
    """

    def __init__(self, folder: Path, client: TimbreClient, language: str):
        self.folder, self.client, self.language, self.sent = folder, client, language, 0
        self.test = bool(os.getenv("TIMBRE_DRY_RUN"))
        self.used_beep = False

    def get(self, text: str, voice: str) -> array:
        entry = {"text": text, "voice": voice, "language": self.language, "model": MODEL, "audio": AUDIO}
        key = hashlib.sha256(json.dumps(entry, sort_keys=True).encode()).hexdigest()[:16]
        real, beep = self.folder / f"{key}.wav", self.folder / f"{key}_test.wav"
        samples = read_wav(real)
        if samples is None and self.test:  # beeps have their own names, so a real run never uses one
            samples = read_wav(beep)
            self.used_beep = True
        if samples is None:
            path = beep if self.test else real
            self.client.synthesize(text, voice=voice, language=self.language, audio_config=AUDIO, output_file=path)
            self.sent += len(text)
            samples = read_wav(path)
            if samples is None:
                path.unlink(missing_ok=True)
                raise ValueError("Timbre sent audio in an unexpected format. Expected 16-bit mono WAV. Run it again.")
        return samples

    def join(self, lines: list[tuple[str, str]], gap: float) -> array:
        """Several (voice, text) lines as one recording, with a short silence between them."""
        joined = array("h")
        for voice, text in lines:
            if joined:
                joined.extend(array("h", bytes(2 * int(gap * AUDIO["sample_rate"]))))
            joined.extend(self.get(text, voice))
        return joined


def to_mp3(samples: array) -> str:
    """The recording as MP3, written as text (base64) so it can sit inside the page."""
    import lameenc

    encoder = lameenc.Encoder()
    encoder.set_bit_rate(MP3_KBPS)
    encoder.set_in_sample_rate(AUDIO["sample_rate"])
    encoder.set_channels(1)
    encoder.set_quality(2)
    encoder.silence()
    return base64.b64encode(encoder.encode(samples.tobytes()) + encoder.flush()).decode()


def spoken_choices(labels: list[str], words: dict, voice: str) -> list[tuple[str, str]]:
    """"To cross the bridge, press one." The action comes before the number, so nobody has to remember a number."""
    return [(voice, words["choice"].replace("{number}", words["numbers"][i]).replace("{choice}", label))
            for i, label in enumerate(labels)]


def cmd_make(args) -> None:
    story = read_story(args.story)
    words = load_words(story)
    template = (HERE / "player_template.html").read_text(encoding="utf-8")
    store = ClipStore(args.out / "clips", TimbreClient(), story.language)
    try:
        store.folder.mkdir(parents=True, exist_ok=True)  # before the first request, so a wrong --out costs nothing
    except (FileExistsError, NotADirectoryError):
        raise ValueError(f"--out must be a folder, but {args.out} is a file, or is inside one. Nothing was sent.") from None
    narrator, rate = story.voices["narrator"], AUDIO["sample_rate"]
    scenes, total = {}, 0.0
    for key, scene in story.scenes.items():
        before = store.sent
        lines = [(story.voices[who], text) for who, text in scene["lines"]]
        if scene["ending"]:
            lines.append((narrator, words["spoken"]["ending"].replace("{ending}", scene["ending"].rstrip(" .।"))))
        sound = store.join(lines, LINE_GAP)
        ask = store.join(spoken_choices([c["label"] for c in scene["choices"]], words["spoken"], narrator), CHOICE_GAP)
        scenes[key] = {
            "words": [{"who": story.names[who] if who != "narrator" else "", "text": plain(text)} for who, text in scene["lines"]],
            "sound": to_mp3(sound), "ask": to_mp3(ask) if ask else "",
            "choices": [{"label": plain(c["label"]), "to": name_key(c["to"])} for c in scene["choices"]],
            "go": name_key(scene["go"]["to"]) if scene["go"] else "", "ending": plain(scene["ending"] or ""),
        }
        seconds = (len(sound) + len(ask)) / rate
        total += seconds
        way = "ending" if scene["ending"] else "goes on" if scene["go"] else f"{len(scene['choices'])} choices"
        print(f"  {scene['name']:<14}  {way:<9}  {seconds:>5.1f}s  {'voiced now' if store.sent > before else 'already saved'}")
    menu = spoken_choices([words["page"]["restart"], words["page"]["last_choice"]], words["spoken"], narrator)
    data = {"title": plain(story.title), "about": plain(story.about), "language": story.language, "words": words["page"],
            "first": next(iter(scenes)), "scenes": scenes, "help": to_mp3(store.get(words["spoken"]["help"], narrator)),
            "menu": to_mp3(store.join(menu, CHOICE_GAP)), "test": store.used_beep}

    # Written last, so a run that stops halfway leaves the old story working.
    page = args.out / ("test.html" if store.used_beep else "index.html")
    text = json.dumps(data, ensure_ascii=False).replace("<", "\\u003c")  # no text can close the script tag early
    filled = template.replace("PAGE_LANGUAGE", story.language, 1).replace("PAGE_TITLE", html.escape(data["title"]), 1)
    page.write_text(filled.replace("/*STORY_DATA*/null", text), encoding="utf-8", newline="\n")
    if not store.used_beep:  # the test page and its beeps have done their job
        for old in [args.out / "test.html", *store.folder.glob("*_test.wav")]:
            old.unlink(missing_ok=True)
    print(f"Saved {len(scenes)} scenes to {shown(page)} ({total:.0f} s of audio, {page.stat().st_size / 1e6:.1f} MB). "
          f"Characters: {store.sent}")


def shown(path: Path) -> str:
    """A short path when it is under the current folder."""
    try:
        short = os.path.relpath(path)
    except ValueError:  # on another drive (Windows)
        return str(path)
    return str(path) if short.startswith("..") else short


def main() -> None:
    for stream in (sys.stdout, sys.stderr):  # Windows can't print Hindi into a file or a pipe without this
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = parser.add_subparsers(dest="command", required=True)
    check = sub.add_parser("check", help="look for dead ends, missing scenes and loops; sends nothing")
    check.add_argument("--story", type=Path, default=HERE / "story.txt", help="the file with your story")
    make = sub.add_parser("make", help="voice the story with Timbre 3 and make the web page")
    make.add_argument("--story", type=Path, default=HERE / "story.txt", help="the file with your story")
    make.add_argument("--out", type=Path, default=HERE / "out/story")
    args = parser.parse_args()
    {"check": cmd_check, "make": cmd_make}[args.command](args)


if __name__ == "__main__":
    run(main)
```

</details>
