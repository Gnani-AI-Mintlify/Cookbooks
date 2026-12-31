# Gnani AI Cookbooks

One hundred ready-made projects that show what you can build with Gnani's voice AI: audiobooks, radio ads, quiz hosts, talking textbooks, live captions, meeting notes, phone booking lines and more.

Each project (we call them "cookbooks" or "recipes") is a folder with a small program, sample files to try it on, and a step-by-step guide. You don't need to write any code to try one. If you can copy and paste a command, you can run it.

> **Before you use these for real:** these are sample projects to learn from and build on, not finished products. Test a cookbook with your own data before you use it with real customers, and see [SECURITY.md](SECURITY.md) before you put one on the internet.
>
> **Something not working?** Tell us through [GitHub Issues](../../issues). Never paste your API key, or a real customer's recording or details, into an issue.

The cookbooks are numbered from 1 to 100. Folder names use three digits (`001` to `100`), so they stay in order.

## Contents

1. [New here? Start with this](#new-here-start-with-this)
2. [Words you'll see](#words-youll-see)
3. [What's in this folder](#whats-in-this-folder)
4. [Pick a cookbook](#pick-a-cookbook)
5. [How to run any cookbook](#how-to-run-any-cookbook)
6. [Timbre 3 voices](#timbre-3-voices)
7. [Audio tags in one minute](#audio-tags-in-one-minute)
8. [Try any cookbook with a test run](#try-any-cookbook-with-a-test-run)
9. [Limits](#limits)
10. [Use another AI model instead of Evon](#use-another-ai-model-instead-of-evon)
11. [Good habits](#good-habits)
12. [If you see "Retrying"](#if-you-see-retrying)
13. [For maintainers](#for-maintainers)
14. [License](#license)

## New here? Start with this

1. **See or hear the result first.** Cookbooks 1 to 45, 61, 65 to 68, 71 to 78 and 80 to 100 each have a `sample.mp3` showing what they make (31 has one in each of its two folders). Cookbooks 58 to 60, 62 to 64, 69, 70 and 79 have a sample result file to read instead. Open a few and pick the one you like. Cookbooks 46 to 57 come with sample input recordings, and you hear the result when you run them.
2. **Start with an easy one.** [1 Audiobook](001-audiobook-public-domain) or [3 Quiz host](003-quiz-host) take about 15 minutes.
3. **Open that folder's README** and follow "Run it, step by step". It walks you through installing Python, getting a key, and running the program, on Windows or Mac.
4. **Test first.** Every cookbook except [7](007-indic-character-bot) (a Telegram bot, which only runs live) has a test run that pretends to call Gnani, so you see what will happen before anything is sent.

## Words you'll see

| Word | What it means |
|---|---|
| **Timbre 3** | Gnani's **text-to-speech**: you send text, you get back spoken audio. Used by most cookbooks. |
| **Prisma** | Gnani's **speech-to-text**: you send audio, you get back the words that were said. Used by cookbooks 11, 19 to 30, 33, 34, 40 to 57, 65 to 69, 71 to 74, 76 to 83, 85, 87, 88, 91, 92, 96 and 98 to 100. |
| **Evon** | Gnani's **AI writing model** (like ChatGPT). Cookbooks use it to translate, rewrite or summarise text. It uses the same key as Timbre and Prisma. Cookbooks 58 to 60 and 62 to 64 use only Evon. |
| **API key** | A private password that lets the programs use Gnani's services through your account. You get it at [app.gnani.ai](https://app.gnani.ai). It starts with `vach_`. |
| **`.env` file** | A small text file where you paste your API key, so the program can read it. Each cookbook has a `.env.example` you copy to make one. |
| **Terminal** | A window where you type commands. PowerShell on Windows, Terminal on a Mac. |
| **Python** | The programming language the cookbooks are written in. You install it once from [python.org](https://www.python.org/downloads/). |
| **Virtual environment (`.venv`)** | A private folder of Python add-ons for one project, so it doesn't clash with anything else on your computer. |
| **`requirements.txt`** | The list of Python add-ons a cookbook needs. One command installs them all. |
| **Dry run** | A practice run against a pretend Gnani service. Nothing is sent to Gnani. |
| **Audio tags** | Words in angle brackets, like `<whispers>`, that change how a line is spoken. See [Audio tags in one minute](#audio-tags-in-one-minute). |
| **WAV / MP3** | Audio file types. Double-click either to play it. |

## What's in this folder

```text
Cookbooks/
├── README.md                  <- you are here
├── .env.example               <- key template, if you want one key file for ALL cookbooks
├── requirements.txt           <- add-ons for ALL cookbooks at once
├── 001-audiobook-public-domain/
│   ├── README.md              <- the step-by-step guide for this cookbook
│   ├── make_audiobook.py      <- the program you run
│   ├── sample_chapter.txt     <- sample input (edit to use your own)
│   ├── cast.json              <- sample settings (edit to change voices)
│   ├── sample.mp3             <- what the result sounds like (cookbooks 1 to 45, 61, 65 to 68, 71 to 78 and 80 to 100)
│   ├── .env.example           <- key template for just this cookbook
│   └── requirements.txt       <- add-ons for just this cookbook
├── 002-audio-microdrama/      <- every cookbook folder follows the same pattern
├── ...
├── 031-payment-soundbox/      <- two versions inside: online/ and offline/, each a full cookbook
├── 032-accessible-textbook/
├── 033-live-compliance-monitor/
├── 034-call-archive-pipeline/
├── 035-bilingual-readalong/
├── 036-shorts-voiceover-factory/
├── 037-live-cricket-commentary/
├── 038-catalogue-audio/
├── 039-guided-workout-timelines/
├── 040-field-survey-recordings/
├── 041-long-audio-over-rest/
├── 042-voice-product-search/
├── 043-restaurant-voice-ordering/
├── 044-voice-pension-form/
├── 045-call-anonymiser/
├── 046-realtime-voice-agent/  <- 46 to 57 have a tests/ folder and preview with --dry-run (see each README)
├── ...
├── 057-accessibility-widget/
├── 058-support-ticket-router/ <- 58 to 60 and 62 to 64 work with text only, so they have no sample.mp3
├── ...
├── 061-text-to-speech-mcp-server/
├── ...
├── 064-bot-safety-tests/
├── 065-live-voice-translator/
├── 066-livekit-hotel-agent/   <- 66 and 67 need their own .venv (see each README)
├── 067-pipecat-plan-advisor/
├── 068-twilio-refill-call/
├── 069-n8n-voice-notes/       <- 69, 70 and 79 have a sample result file, not a sample.mp3
├── 070-csv-call-campaign/
├── ...
├── 083-address-landmark-capture/
├── 084-audio-wedding-invitation/
├── 085-record-family-stories/
├── 086-ivr-voice-prompts/
├── 087-voice-teleprompter/
├── 088-hindi-voice-typing/
├── 089-twitch-chat-tts/
├── 090-talking-avatar/
├── 091-edit-podcast-from-transcript/
├── 092-audio-description/
├── 093-audio-tour-app/
├── 094-anki-text-to-speech/
├── 095-google-sheets-text-to-speech/
├── 096-ai-npc/
├── 097-interactive-audio-story/
├── 098-media-monitoring/
├── 099-voice-agent-testing/
├── 100-deploy-voice-agent/
├── tools/                     <- shared helpers (you only ever run dry_run.py)
└── .github/                   <- automatic checks for maintainers. Ignore it.
```

Every cookbook folder works on its own. Open the folder you want, follow its README, and you never need to touch the others.

The `tools` folder holds files the cookbooks share:

| File | What it's for | Will you use it? |
|---|---|---|
| [tools/dry_run.py](tools/dry_run.py) | Runs cookbooks 1 to 45 against a pretend Gnani service (46 to 57 have a `--dry-run` option built in, and 58 onwards have their own `dry_run.py`) | Yes, in the "test it first" step |
| [tools/tags.json](tools/tags.json) | The official list of voices and audio tags | No (maintainers only) |
| [tools/sync_tags.py](tools/sync_tags.py) | Copies that list and the shared code into every program | No (maintainers only) |
| [tools/test_fixes.py](tools/test_fixes.py) | Checks that mistakes fixed earlier haven't come back | No (maintainers only) |
| [tools/client_block.py](tools/client_block.py) | The shared code every program uses to talk to Timbre 3 | No (maintainers only) |
| [tools/live_check.py](tools/live_check.py) | A quick check against the real service | No (maintainers only) |
| [tools/make_timbre_samples.py](tools/make_timbre_samples.py) | Remakes the sample recordings of cookbooks 46 to 57 with natural Timbre voices | No (maintainers only) |

## Pick a cookbook

"Needs" tells you what you'll need besides Python and a Gnani key. "Evon" uses the same Gnani key, so it needs nothing extra. Most of the cookbooks that use Evon can also run without it: their READMEs show the flag or sample file. Cookbooks 46 to 57 need Evon for a real run (57 only to translate; `--no-translate` skips it), and so do 66, 67, 69, 71 and 79. Without it, 46 to 57 only have a preview, `--dry-run`, where the AI's answers are made up.

### Make audio from text (Timbre 3 only)

| # | Cookbook | What you get | Needs | Level |
|---|---|---|---|---|
| 1 | [Audiobooks from public-domain Indian literature](001-audiobook-public-domain) | A narrated story with a voice per character | Nothing extra | Beginner |
| 2 | [Audio microdramas](002-audio-microdrama) | A finished drama episode, plus each line as its own file | Nothing extra | Beginner |
| 3 | [Audio host for a quiz app](003-quiz-host) | Quiz-host audio clips and a list your app can play from | Nothing extra | Beginner |
| 4 | [SRT to timed voiceover](004-srt-to-voiceover) | A voiceover that lines up with a video's subtitles | Nothing extra | Beginner |
| 6 | [Radio and audio ad variants](006-ad-variants) | Five different readings of one ad, each fitted to the slot length | Nothing extra | Beginner |
| 9 | [Listen-to-article for publishers](009-listen-to-article) | An article read aloud, with chapter markers | Nothing extra | Beginner |
| 10 | [Training modules for frontline staff](010-training-modules) | Narrated audio for each slide of a PowerPoint deck | Nothing extra | Beginner |
| 31 | [Payment soundbox for small shops](031-payment-soundbox) | A spoken "payment received" alert for any amount, in two versions: online (whole sentences) or offline (no internet needed) | Nothing extra | Beginner |
| 35 | [Bilingual read-along storybook](035-bilingual-readalong) | A children's story read aloud page by page in Hindi and English, with timings that light up each word as it is read | A web browser | Beginner |
| 39 | [Guided workout and meditation audio](039-guided-workout-timelines) | One spoken workout or meditation session where every instruction, countdown and breath cue starts on its exact second, plus a cue sheet and captions for an app | Nothing extra | Beginner |
| 84 | [Audio wedding invitation in Hindi and English](084-audio-wedding-invitation) | A spoken invitation in Hindi and English as MP3 files, one for each guest by name if you add a guest list, and a page to hear every name first | Nothing extra | Beginner |
| 86 | [IVR voice prompts in Hindi and English](086-ivr-voice-prompts) | Every recording a business phone menu needs (greeting, "press 1 for...", wrong key, hold, closed hours) as WAV files, from one menu file that is checked first, and a page to click through the menu like a caller. Not tested on a real phone system yet | A web browser | Beginner |
| 90 | [Talking avatar that speaks Hindi](090-talking-avatar) | A cartoon character that speaks your Hindi script with a moving mouth, as a web page and a video. Not photorealistic. | A web browser (ffmpeg, free, for the video) | Beginner |
| 93 | [Audio tour app for phones in Hindi and English](093-audio-tour-app) | A phone web page with numbered stops visitors hear in Hindi or English, opened from a list or a printed QR code, with no key or app for them to install | A web browser; a web host to put it online (free ones exist) | Beginner |
| 94 | [Anki text to speech: make a deck that speaks Hindi](094-anki-text-to-speech) | An Anki deck from your word list, with each word and example sentence spoken on the card, and a page to hear it first. The import into Anki itself is not tested yet | Anki (free) to study the deck | Beginner |
| 95 | [Google Sheets text to speech: turn each row into an MP3](095-google-sheets-text-to-speech) | A menu in your Google Sheet that turns each new or changed row into an MP3 in your Drive, with the link beside the row. The Google side has not been tried with a real account yet | A Google account; no Python | Beginner |
| 97 | [Interactive audio story with your own branching script](097-interactive-audio-story) | A story listeners steer with buttons or number keys, spoken by a voice per character, as one web page you can share. Your script is checked for dead ends and loops first | A web browser | Beginner |
| 7 | [Indic character bot for Telegram](007-indic-character-bot) | A Telegram bot that replies with voice notes | A Telegram bot token | Intermediate |
| 8 | [Talking toy on Raspberry Pi](008-talking-toy-raspberry-pi) | Toy phrases that play offline at the press of a button | A Raspberry Pi (optional for testing) | Intermediate |
| 12 | [Smart-home announcements](012-smart-home-announcements) | Spoken home announcements, saved so common ones play offline | Home Assistant (optional) | Intermediate |
| 32 | [Accessible textbook chapters for visually impaired students](032-accessible-textbook) | A textbook chapter as audio a blind student can move through by heading, with tables and maths read out properly | Nothing extra | Intermediate |
| 36 | [Shorts and Reels voiceover factory](036-shorts-voiceover-factory) | Voiceovers that last exactly 30 or 60 seconds, with captions burned into a vertical video | ffmpeg (free) | Intermediate |
| 61 | [Text to speech MCP server: give Claude or Cursor an Indian voice](061-text-to-speech-mcp-server) | A small server on your computer that lets an AI app speak out loud or save audio files in Hindi, English and other Indian languages, with a daily limit. Not tested inside a real AI app yet | An AI app that supports local MCP servers (not for the sample) | Intermediate |
| 89 | [Twitch chat text to speech in Hindi, Hinglish and English](089-twitch-chat-tts) | Your Twitch chat read aloud on stream through an OBS browser source, with spam, links and blocked words filtered and a daily character cap. Live reading was tested against a pretend Twitch only | Nothing extra for the sample; OBS (free) and a Twitch account for your own stream | Intermediate |
| 14 | [Low-latency narration server](014-narration-server) | A web page that starts reading aloud almost instantly | A web browser | Advanced |

### Text-to-speech plus AI writing (Timbre 3 + Evon)

| # | Cookbook | What you get | Needs | Level |
|---|---|---|---|---|
| 5 | [Game localisation pipeline](005-game-localisation) | Game dialogue translated and voiced in several languages | Nothing extra | Intermediate |
| 11 | [Brand voice with voice cloning](011-brand-voice-cloning) | One consented, cloned voice speaking ads in several languages | A voice recording and written consent | Advanced |
| 13 | [Discharge instructions in the patient's language](013-discharge-instructions) | Slow, clear audio of hospital instructions, plus a printed sheet with a QR code | Nothing extra | Intermediate |
| 15 | [Hourly news bulletin](015-hourly-news-bulletin) | A three-minute news bulletin read by an anchor and reporters | Nothing extra | Intermediate |
| 16 | [Brand pronunciation management](016-brand-pronunciation) | A list of how to say brand names, with a page to approve each by ear | A web browser | Intermediate |
| 17 | [Podcast production pipeline](017-podcast-production) | A two-host podcast episode as MP3, with chapters, show notes and a feed entry | Nothing extra | Intermediate |
| 18 | [Railway and bus station announcements](018-station-announcements) | Station announcements in Hindi, English and a regional language, with chimes | Nothing extra | Intermediate |
| 37 | [Live Hindi cricket commentary](037-live-cricket-commentary) | Spoken Hindi commentary for every ball of a match from a scoring app's feed, with excited calls for fours, sixes and wickets and the exact score after each over | Nothing extra | Intermediate |
| 38 | [Product catalogue audio for online stores](038-catalogue-audio) | Each product's name and description spoken in Hindi, English, Marathi and Tamil, made again only when a product changes | Nothing extra | Intermediate |
| 75 | [Insurance policy explainer in Hindi](075-policy-explainer) | Answers to questions about an insurance policy PDF, in Hindi and read aloud, with the exact clause and page, and the limits, waiting periods and exclusions that go with it | Nothing extra | Beginner |

### Work with written text (Evon only)

These cookbooks have no audio. Each one has a sample result file to read instead of a `sample.mp3`.

| # | Cookbook | What you get | Needs | Level |
|---|---|---|---|---|
| 58 | [Support ticket router for Indian languages](058-support-ticket-router) | Chats and emails sorted into queues and priorities as JSON, with an accuracy report on your own labelled tickets | Nothing extra | Beginner |
| 59 | [Bank complaint triage with reasoning](059-bank-complaint-triage) | Each complaint sorted into an RBI Ombudsman category, with the AI's reasoning, the date the customer may go to the Ombudsman, and a draft reply in the customer's language | Nothing extra | Beginner |
| 60 | [Circular and notice digest](060-circular-digest) | A pile of circulars, policies or notices, as PDFs or links, turned into a one-page digest in the reader's language: what changed, who it affects, what to do, with the page and exact words behind each point | Nothing extra | Beginner |
| 62 | [Credit memo from relationship manager notes](062-credit-memo) | A draft credit memo from Hindi-English visit notes, with the source sentence beside every fact and a list of what is still missing | Nothing extra | Beginner |
| 63 | [Swap OpenAI for Gnani Evon](063-swap-openai-for-evon) | The few-line change that moves an OpenAI app to Evon, and a side-by-side report of both apps' answers to your own Indian-language questions | Nothing extra (your own OpenAI key is optional) | Beginner |
| 64 | [Safety test suite for Indian-language bots](064-bot-safety-tests) | 30 tricky messages in 10 Indian languages sent to your bot, and a report of every one that got through: leaked secrets, rude replies and off-topic answers | Nothing extra | Beginner |

### Turn speech into text (Prisma, often with Evon)

| # | Cookbook | What you get | Needs | Level |
|---|---|---|---|---|
| 69 | [n8n speech to text: voice notes into a sheet](069-n8n-voice-notes) | An n8n workflow to import: voice notes in, the words, a short summary and the next step out, one table row each | Node.js (free) | Beginner |
| 79 | [Make.com speech to text: voice notes into Google Sheets and Slack](079-make-voice-notes) | A Make scenario to import: email a voice note in, get the words, a short summary and the next step in a sheet row and a Slack message | Make, Google and Slack accounts (free plans) | Beginner |
| 85 | [Record family stories in an elder's own voice](085-record-family-stories) | A page of chapters you can open without the internet: spoken questions, the elder's own phone recordings, and the words they said beside each one, with names and years marked for the family to check | A web browser; a phone that records sound (not for the sample) | Beginner |
| 88 | [Hindi voice typing: speak and get typed Devanagari text](088-hindi-voice-typing) | A browser page that types what you say in Hindi, with spoken commands such as "पूर्ण विराम" and "नई लाइन", into text you can edit, copy or save | A web browser; a microphone (not for the sample) | Beginner |
| 91 | [Edit a podcast from its transcript](091-edit-podcast-from-transcript) | Your recording back without the words or lines you deleted from its transcript, with each cut checked | Nothing extra; ffmpeg (free) for MP3 or phone recordings | Beginner |
| 92 | [Add Hindi audio description to a video](092-audio-description) | Your video with a voice that says what is on screen, placed in the gaps between dialogue, and a report of any description that didn't fit. You write the descriptions | ffmpeg (free) | Beginner |
| 98 | [Media monitoring for radio, TV and podcast recordings](098-media-monitoring) | Every mention of the names you watch, in recordings you already have, with the time, the words around it and a clip. It can't listen to live stations | Nothing extra; ffmpeg (free) for MP3 or video files | Beginner |
| 19 | [Meeting minutes for code-mixed teams](019-team-meeting-minutes) | Who-said-what notes and action items from a Hindi-English meeting | Nothing extra | Intermediate |
| 21 | [Transcripts for hour-long hybrid meetings](021-hybrid-meeting-transcripts) | A full meeting transcript with speakers, chapters and captions | ffmpeg (free) | Intermediate |
| 22 | [Subtitles for regional creators](022-regional-subtitles) | Hindi subtitle files for a video, plus a Hinglish version | Nothing extra | Intermediate |
| 23 | [Searchable voice-note archive](023-voice-note-archive) | WhatsApp voice notes turned into searchable text | Nothing extra | Intermediate |
| 34 | [Multilingual call-archive pipeline for banks and call centres](034-call-archive-pipeline) | Recorded calls turned into a searchable archive with account numbers, OTPs and names masked, amounts pulled out, and an accuracy check | Nothing extra | Intermediate |
| 40 | [Field survey answers from offline recordings](040-field-survey-recordings) | Household interviews recorded on a phone with no network, turned into one filled questionnaire per household, with every unclear answer listed with its time in the recording | Nothing extra | Intermediate |
| 41 | [Few-minute recordings transcribed in seconds](041-long-audio-over-rest) | The full text of a two- or three-minute recording about 10 seconds after you send it, plus a speed and accuracy test against Prisma Batch | Nothing extra | Intermediate |
| 20 | [Live call captions for agents](020-live-call-captions) | Live captions of a phone call in a web page | A web browser | Advanced |
| 25 | [Live lecture captions](025-live-lecture-captions) | Big live captions of a teacher's voice on a projector, plus notes after class | A web browser | Advanced |
| 52 | [Voice memo to CRM logger](052-voice-crm-logger) | A voice memo after a client meeting turned into a CRM record, a follow-up email draft and a calendar invite | Nothing extra | Intermediate |
| 53 | [Standup to decisions, blockers and tickets](053-standup-action-items) | A Hinglish standup turned into decisions, blockers and owner-assigned tasks ready for Slack, Linear or Jira | Nothing extra | Intermediate |
| 73 | [Promise-to-pay extractor for collection calls](073-promise-to-pay) | The amount, date and reason a customer promised on each collection call, checked against their own words, as JSON and a CSV for your CRM; unclear calls go to a person | Nothing extra | Intermediate |
| 76 | [AI medical scribe for Indian doctors](076-medical-scribe) | A draft doctor's note from spoken Hindi-English notes, with every medicine, dose and "no" marked for the doctor to check | Nothing extra | Intermediate |
| 77 | [Churn-risk spotter for telecom support calls](077-churn-risk-spotter) | A list of customers who said they may leave, each with a quote checked against the customer's side of the call | Nothing extra | Intermediate |
| 82 | [Fleet incident report by voice](082-fleet-incident-report) | A driver's spoken report of a breakdown or accident turned into an incident report with type, place and severity, plus the questions still to ask | Nothing extra | Intermediate |
| 87 | [Voice activated teleprompter for Hindi and Hinglish scripts](087-voice-teleprompter) | A teleprompter page that scrolls as you read, waits when you pause or go off script, and a report of the lines you skipped, repeated or added | A web browser; a microphone for your own script | Intermediate |
| 33 | [Real-time compliance monitor for calls](033-live-compliance-monitor) | Live alerts, on screen and spoken, when an agent skips a required disclosure or says a banned phrase, plus a report after the call | A web browser | Advanced |

### Two-way voice apps (Prisma + Timbre 3, most with Evon)

| # | Cookbook | What you get | Needs | Level |
|---|---|---|---|---|
| 24 | [Hands-free data entry for field agents](024-hands-free-field-forms) | A form filled in by speaking, read back to check | Nothing extra | Intermediate |
| 26 | [Front-desk phrasebook](026-front-desk-phrasebook) | Approved replies played in the visitor's own language | Nothing extra | Intermediate |
| 27 | [Reading fluency assessment for schools](027-reading-fluency) | A reading-speed report for each child in a class, with practice audio | Nothing extra | Intermediate |
| 28 | [Clinic appointment booking by phone](028-clinic-appointment-booking) | Appointments booked, moved and cancelled by voice | Nothing extra | Advanced |
| 29 | [Voice tutor for viva practice](029-viva-voice-tutor) | Spoken exam questions, marked answers and spoken hints | Nothing extra | Intermediate |
| 30 | [Spoken English coach](030-spoken-english-coach) | Spoken corrections, grammar tips and a pronunciation drill | Nothing extra | Intermediate |
| 42 | [Voice search for a product catalogue](042-voice-product-search) | Spoken product searches in Hindi or English matched to the right product, even when the brand is misheard, with a spoken answer and the price | Nothing extra | Intermediate |
| 44 | [Pension form by voice at a help desk](044-voice-pension-form) | A government form filled in by speaking, with every answer read back for a yes or no and anything unclear left for staff, without an AI model | Nothing extra | Intermediate |
| 72 | [Loan eligibility pre-screen call](072-loan-prescreen-call) | A Hindi call that asks about work, income and EMIs, reads the figures back, checks them against example rules, and says the caller may qualify or a person will look at it | Nothing extra | Intermediate |
| 74 | [Insurance claim status line](074-claim-status-line) | A bot that hears a claim number in Hindi or English, checks the caller, and says the claim's status and next step from your own file | Nothing extra | Intermediate |
| 78 | [Insurance agent pitch practice](078-insurance-pitch-practice) | A Hindi practice call with an AI customer who raises doubts one at a time, then marks for the facts you told and the doubts you answered, with your wrong promises quoted | Nothing extra for the sample; a microphone to practise out loud | Intermediate |
| 80 | [Bus and metro route finder by voice](080-transit-route-finder) | Spoken directions in Hindi, Kannada or Tamil, with the line, the change and when to go, taken from a timetable. The sample is two Delhi Metro lines, from an unofficial timetable | Nothing extra | Intermediate |
| 81 | [EV charging helpline](081-ev-charging-helpline) | A bot that asks where a driver is, in Hindi or English, finds the nearest free charger that fits the vehicle, and says the address and expected wait | Nothing extra | Intermediate |
| 83 | [Address verification call with landmark capture](083-address-landmark-capture) | Practice calls after a failed delivery: the customer says the address and landmark, hears it read back, and it is saved as clean fields, with anything unclear marked for a person | Nothing extra | Intermediate |
| 96 | [AI NPC: a browser game with a talking Hindi shopkeeper](096-ai-npc) | A small browser game where you talk freely to a shopkeeper in Hindi and he answers aloud, while ordinary code keeps the prices, the coins and the secret safe | A web browser (a microphone is optional) | Intermediate |
| 99 | [Voice agent testing: scripted calls with a pass or fail report](099-voice-agent-testing) | Nine spoken test calls to a voice agent (noise, silence, a changed mind, Hinglish, talking over it), with a pass or fail report on the booking, the words and the delay. Works with your own agent over a WebSocket | Nothing extra for the sample; Python 3.11 or newer | Intermediate |
| 45 | [Anonymise recorded calls for sharing](045-call-anonymiser) | A copy of each call in new voices, with names, phone, account and OTP numbers swapped for made-up ones, and a check that no real detail can still be heard | Nothing extra | Intermediate |
| 43 | [Restaurant voice ordering by phone](043-restaurant-voice-ordering) | Phone orders taken in Hindi: dishes added to a cart, a side offered, sold-out dishes swapped, the order and total read back, and a ticket for the kitchen | Nothing extra | Advanced |
| 49 | [Mock interview coach](049-mock-interview-coach) | Interview questions asked out loud, your spoken answers scored, and spoken feedback on each | Nothing extra | Intermediate |
| 55 | [Pronunciation coach for Hindi, Tamil and Kannada](055-pronunciation-coach) | Word-by-word feedback on what came through when a learner says a phrase, plus a slow clip to repeat | Nothing extra | Intermediate |
| 54 | [Voice SQL runner](054-voice-sql-runner) | A question asked out loud answered from a local database, through read-only guardrails, and spoken back | Nothing extra | Intermediate |
| 56 | [Proof-of-delivery voice logger](056-delivery-pod-logger) | A driver's spoken update turned into a dispatch event, with problems routed to the right team | Nothing extra | Intermediate |
| 47 | [Support agent grounded in your docs](047-docs-support-agent) | Spoken answers taken only from your help articles, by voice or WhatsApp voice note, and "I don't know" when they don't cover it | Nothing extra | Advanced |
| 48 | [Post-call QA scorecards](048-post-call-qa-scorecards) | Every call scored against your rubric, pass or fail with timestamped evidence, and a spoken summary for the manager | Nothing extra | Advanced |
| 50 | [Cross-language dubbing](050-cross-language-dubbing) | A video or recording dubbed into another Indian language, each line fitted to its original timing, with subtitles | ffmpeg (free) for video | Advanced |
| 46 | [Realtime voice agent with interruption handling](046-realtime-voice-agent) | A voice agent that stops talking the moment the caller does, with latency per turn and a browser playground | A web browser (optional) | Advanced |
| 51 | [Live agent assist](051-live-agent-assist) | Live captions and playbook suggestions on a call-centre agent's screen during the call | Nothing extra | Advanced |
| 57 | [Voice accessibility widget for any website](057-accessibility-widget) | One script tag that gives a website "Listen in Hindi, Tamil or English" and spoken navigation | A web browser | Advanced |
| 65 | [Live translator in your own voice](065-live-voice-translator) | You speak Tamil and the other person hears Hindi, about two seconds later in a stock voice or about three in your own cloned voice, with the delay of every sentence | A web browser and microphone (optional) | Advanced |
| 66 | [LiveKit phone agent for hotel bookings](066-livekit-hotel-agent) | A LiveKit Hindi voice agent that answers calls in Hindi or English, reads the booking back and saves it after a yes | Nothing extra for the sample calls; a LiveKit project and a phone number for real calls | Advanced |
| 67 | [Telecom plan advisor with Pipecat](067-pipecat-plan-advisor) | A Pipecat voice bot that hears a caller's usage in Hindi, picks the cheapest recharge plan that covers it and says the exact price | About 300 MB of free disk space. On a Mac: an Apple chip and macOS 14 or newer | Advanced |
| 71 | [Python SDK in 30 seconds](071-python-sdk-quickstart) | One short script that turns a Hindi question into text, answers it and speaks the answer, with a matching cURL command for each step | Nothing extra | Beginner |
| 68 | [Pharmacy refill reminder calls with Twilio](068-twilio-refill-call) | A Hindi phone call that asks if a refill is wanted, hears yes, no or later, and leaves the staff a list. Tested with practice calls only, not a real phone call | Nothing extra to practise; a paid Twilio account for real calls | Advanced |
| 100 | [Deploy a voice agent on the web, with a secret key and limits](100-deploy-voice-agent) | A small Hindi voice agent on a web address, for people you invite, with the key only on the server and limits on calls and daily use. Tested on a computer, not on a real host | A web browser and microphone; free GitHub and web host accounts to go online | Advanced |

### Phone campaigns (Campaign Manager API)

This one uses Gnani's Campaign Manager, which needs its own key. Your `vach_` key doesn't work with it.

| # | Cookbook | What you get | Needs | Level |
|---|---|---|---|---|
| 70 | [Outbound campaign from a CSV](070-csv-call-campaign) | A checked contact list, a do-not-call list and a call campaign you launch with a typed confirmation and pause with one command. Tested against a pretend service only | Nothing extra for the practice campaign; a Campaign Manager key, an agent and a calling number for real calls | Intermediate |

## How to run any cookbook

Every cookbook's README has exact commands for Windows and Mac, in a section called **Run it, step by step**. The steps are nearly always the same shape:

1. Open a terminal inside the cookbook's folder.
2. Make a private Python space: `python -m venv .venv`, then activate it.
3. Install the add-ons: `python -m pip install -r requirements.txt`
4. Copy `.env.example` to `.env` and paste your Gnani key into it.
5. Test with the dry run (every cookbook except 7).
6. Run it for real and open the result in the `out` folder.

Direct links: [1](001-audiobook-public-domain/README.md#run-it-step-by-step) · [2](002-audio-microdrama/README.md#run-it-step-by-step) · [3](003-quiz-host/README.md#run-it-step-by-step) · [4](004-srt-to-voiceover/README.md#run-it-step-by-step) · [5](005-game-localisation/README.md#run-it-step-by-step) · [6](006-ad-variants/README.md#run-it-step-by-step) · [7](007-indic-character-bot/README.md#run-it-step-by-step) · [8](008-talking-toy-raspberry-pi/README.md#run-it-step-by-step) · [9](009-listen-to-article/README.md#run-it-step-by-step) · [10](010-training-modules/README.md#run-it-step-by-step) · [11](011-brand-voice-cloning/README.md#run-it-step-by-step) · [12](012-smart-home-announcements/README.md#run-it-step-by-step) · [13](013-discharge-instructions/README.md#run-it-step-by-step) · [14](014-narration-server/README.md#run-it-step-by-step) · [15](015-hourly-news-bulletin/README.md#run-it-step-by-step) · [16](016-brand-pronunciation/README.md#run-it-step-by-step) · [17](017-podcast-production/README.md#run-it-step-by-step) · [18](018-station-announcements/README.md#run-it-step-by-step) · [19](019-team-meeting-minutes/README.md#run-it-step-by-step) · [20](020-live-call-captions/README.md#run-it-step-by-step) · [21](021-hybrid-meeting-transcripts/README.md#run-it-step-by-step) · [22](022-regional-subtitles/README.md#run-it-step-by-step) · [23](023-voice-note-archive/README.md#run-it-step-by-step) · [24](024-hands-free-field-forms/README.md#run-it-step-by-step) · [25](025-live-lecture-captions/README.md#run-it-step-by-step) · [26](026-front-desk-phrasebook/README.md#run-it-step-by-step) · [27](027-reading-fluency/README.md#run-it-step-by-step) · [28](028-clinic-appointment-booking/README.md#run-it-step-by-step) · [29](029-viva-voice-tutor/README.md#run-it-step-by-step) · [30](030-spoken-english-coach/README.md#run-it-step-by-step) · [31 online](031-payment-soundbox/online/README.md#run-it-step-by-step) · [31 offline](031-payment-soundbox/offline/README.md#run-it-step-by-step) · [32](032-accessible-textbook/README.md#run-it-step-by-step) · [33](033-live-compliance-monitor/README.md#run-it-step-by-step) · [34](034-call-archive-pipeline/README.md#run-it-step-by-step) · [35](035-bilingual-readalong/README.md#run-it-step-by-step) · [36](036-shorts-voiceover-factory/README.md#run-it-step-by-step) · [37](037-live-cricket-commentary/README.md#run-it-step-by-step) · [38](038-catalogue-audio/README.md#run-it-step-by-step) · [39](039-guided-workout-timelines/README.md#run-it-step-by-step) · [40](040-field-survey-recordings/README.md#run-it-step-by-step) · [41](041-long-audio-over-rest/README.md#run-it-step-by-step) · [42](042-voice-product-search/README.md#run-it-step-by-step) · [43](043-restaurant-voice-ordering/README.md#run-it-step-by-step) · [44](044-voice-pension-form/README.md#run-it-step-by-step) · [45](045-call-anonymiser/README.md#run-it-step-by-step) · [46](046-realtime-voice-agent/README.md#run-it-step-by-step) · [47](047-docs-support-agent/README.md#run-it-step-by-step) · [48](048-post-call-qa-scorecards/README.md#run-it-step-by-step) · [49](049-mock-interview-coach/README.md#run-it-step-by-step) · [50](050-cross-language-dubbing/README.md#run-it-step-by-step) · [51](051-live-agent-assist/README.md#run-it-step-by-step) · [52](052-voice-crm-logger/README.md#run-it-step-by-step) · [53](053-standup-action-items/README.md#run-it-step-by-step) · [54](054-voice-sql-runner/README.md#run-it-step-by-step) · [55](055-pronunciation-coach/README.md#run-it-step-by-step) · [56](056-delivery-pod-logger/README.md#run-it-step-by-step) · [57](057-accessibility-widget/README.md#run-it-step-by-step) · [58](058-support-ticket-router/README.md#run-it-step-by-step) · [59](059-bank-complaint-triage/README.md#run-it-step-by-step) · [60](060-circular-digest/README.md#run-it-step-by-step) · [61](061-text-to-speech-mcp-server/README.md#run-it-step-by-step) · [62](062-credit-memo/README.md#run-it-step-by-step) · [63](063-swap-openai-for-evon/README.md#run-it-step-by-step) · [64](064-bot-safety-tests/README.md#run-it-step-by-step) · [65](065-live-voice-translator/README.md#run-it-step-by-step) · [66](066-livekit-hotel-agent/README.md#run-it-step-by-step) · [67](067-pipecat-plan-advisor/README.md#run-it-step-by-step) · [68](068-twilio-refill-call/README.md#run-it-step-by-step) · [69](069-n8n-voice-notes/README.md#run-it-step-by-step) · [70](070-csv-call-campaign/README.md#run-it-step-by-step) · [71](071-python-sdk-quickstart/README.md#run-it-step-by-step) · [72](072-loan-prescreen-call/README.md#run-it-step-by-step) · [73](073-promise-to-pay/README.md#run-it-step-by-step) · [74](074-claim-status-line/README.md#run-it-step-by-step) · [75](075-policy-explainer/README.md#run-it-step-by-step) · [76](076-medical-scribe/README.md#run-it-step-by-step) · [77](077-churn-risk-spotter/README.md#run-it-step-by-step) · [78](078-insurance-pitch-practice/README.md#run-it-step-by-step) · [79](079-make-voice-notes/README.md#run-it-step-by-step) · [80](080-transit-route-finder/README.md#run-it-step-by-step) · [81](081-ev-charging-helpline/README.md#run-it-step-by-step) · [82](082-fleet-incident-report/README.md#run-it-step-by-step) · [83](083-address-landmark-capture/README.md#run-it-step-by-step) · [84](084-audio-wedding-invitation/README.md#run-it-step-by-step) · [85](085-record-family-stories/README.md#run-it-step-by-step) · [86](086-ivr-voice-prompts/README.md#run-it-step-by-step) · [87](087-voice-teleprompter/README.md#run-it-step-by-step) · [88](088-hindi-voice-typing/README.md#run-it-step-by-step) · [89](089-twitch-chat-tts/README.md#run-it-step-by-step) · [90](090-talking-avatar/README.md#run-it-step-by-step) · [91](091-edit-podcast-from-transcript/README.md#run-it-step-by-step) · [92](092-audio-description/README.md#run-it-step-by-step) · [93](093-audio-tour-app/README.md#run-it-step-by-step) · [94](094-anki-text-to-speech/README.md#run-it-step-by-step) · [95](095-google-sheets-text-to-speech/README.md#run-it-step-by-step) · [96](096-ai-npc/README.md#run-it-step-by-step) · [97](097-interactive-audio-story/README.md#run-it-step-by-step) · [98](098-media-monitoring/README.md#run-it-step-by-step) · [99](099-voice-agent-testing/README.md#run-it-step-by-step) · [100](100-deploy-voice-agent/README.md#run-it-step-by-step)

### Want to try many cookbooks? Set up once in this main folder

Instead of setting up each folder, you can do it once here. **You need Python 3.11 or newer** (some cookbooks work with 3.10 on their own, but the full set of add-ons doesn't). Check with `python --version` (Mac: `python3 --version`). Cookbooks 46 to 57, 66 and 67 are not covered: set those up in their own folders. Open a terminal in this main folder, then:

Windows: PowerShell blocks the `activate` command by default, so first run **one** of these two.

**Option A: allow scripts in this window only.** Nothing changes for good. Run it again in every new window.

```powershell
Set-ExecutionPolicy -Scope Process Bypass -Force
```

**Option B: allow scripts in general.** You run it once and it covers every PowerShell window you open from now on, for your Windows account only. Unsigned scripts downloaded from the internet stay blocked. To undo it later, run `Set-ExecutionPolicy -Scope CurrentUser Undefined -Force`.

```powershell
Set-ExecutionPolicy -Scope CurrentUser RemoteSigned -Force
```

Then:

```powershell
python -m venv .venv
.venv\Scripts\activate
python -m pip install -r requirements.txt
copy .env.example .env
notepad .env
```

Mac:

```bash
python3 -m venv .venv
source .venv/bin/activate
python3 -m pip install -r requirements.txt
cp .env.example .env
open -e .env
```

Paste your key after `GNANI_API_KEY=` and save. Then run any cookbook from this main folder by putting its folder name in front, for example:

```bash
python 003-quiz-host/make_quiz_host.py
```

The programs look for a `.env` in their own folder first, then in this main folder, so one key file here works for all of them. If a cookbook's own `.env` has no key in it, the key in this one is used.

**If the program says it is using the key set in this terminal:** you (or another guide) typed a key into the terminal earlier, and that one is used before `.env`. To go back to `.env`, run `Remove-Item Env:GNANI_API_KEY` in PowerShell, or `unset GNANI_API_KEY` on a Mac.

## Timbre 3 voices

These cookbooks use 13 of Timbre 3's 34 voices. Every cookbook has the same list. Names must be spelled exactly as shown, with a capital first letter. If you use a name that isn't on this list, the program stops before sending anything and shows you the list.

| Voice | | Voice | |
|---|---|---|---|
| Avinash | male | Chetana | female |
| Shivani | female | Vasudha | female |
| Lakshmi | female | Harshad | male |
| Kalpana | female | Riyaa | female |
| Shubham | male | Tarika | female |
| Prakash | male | Devansh | male |
| Yashraj | male | | |

You can listen to all 34 voices in the Gnani docs at [docs.gnani.ai](https://docs.gnani.ai). To use one that isn't in the table, add its name to the `VOICES` list near the top of the cookbook's script. In cookbooks 46 to 57, add it to `TIMBRE_VOICES` in `gnani.py` instead. Try a few on your own text before you pick one.

## Audio tags in one minute

Put a tag in angle brackets where the way of speaking should change. It lasts until the next tag or the end of that piece of text.

```text
<giggle> Ten coins? <pauses> You think I'm that cheap?
```

Only these 13 tags work: `<clears throat>`, `<coughs>`, `<excited>`, `<exhales>`, `<giggle>`, `<laugh>`, `<pauses>`, `<shouting>`, `<sigh>`, `<slow>`, `<sniffles>`, `<whispers>`, `<yawns>`.

- Any other tag, like `<chuckle>` or `<softly>`, is quietly ignored by Gnani, with no error. Every program here checks your tags first and stops if one is wrong, before anything is sent.
- `<pauses>` adds about half a second of silence.
-
- In story files (cookbooks 1, 2 and 17), speaker names are written in CAPITALS, like `NARRATOR:`.

Full list and rules: [Audio tags docs](https://docs.gnani.ai/api/TTS/tts-audio-tags).

## Try any cookbook with a test run

For cookbooks 1 to 45, `tools/dry_run.py` runs a program against a pretend Gnani service. It returns a beep instead of a voice (and fixed sample text instead of a real transcript), then tells you how many characters a real run would use. Each cookbook's README gives the exact command for its test run. Cookbooks 46 to 57 use `--dry-run` on their own program instead, 58 onwards have their own `dry_run.py`, and 7 has no test run. From inside a cookbook folder it looks like this:

```bash
python ../tools/dry_run.py ad_variants.py
```

Cookbooks 46 to 57 have this built in: add `--dry-run` to the command, as their READMEs show. Cookbooks 58 onwards each have their own `dry_run.py`, so their folder works on its own.

In cookbooks 1 to 45, 58 to 65, 72 to 78, 80 to 83, 96, 98 and 100, Evon (the AI writing model) is not pretended, so each README shows the flag or sample file to use instead during a dry run.

## Limits

| Service | What it does | Limit |
|---|---|---|
| Timbre (`timbre-v3.0`, `timbre-v2.5`) | Text to speech | 60 requests a minute |
| Prisma REST and Batch (`prisma-v3.0`, `prisma-v2.5`) | Speech to text from a file | 60 requests a minute |
| Prisma realtime (`prisma-v3.0`, `prisma-v2.5`) | Live speech to text | 20 at the same time |
| Evon (`evon-v3.5`) | AI writing | 1 request a second, 60 a minute; 62K input tokens, 64K input and output together; 20 tool calls per request |

A **token** is roughly a short word or part of a word. Limits can change, so check [app.gnani.ai](https://app.gnani.ai). For cloned voices (cookbooks 11 and 65), see [voice cloning limits](https://docs.gnani.ai/api/VC/limits).

## Use another AI model instead of Evon

The cookbooks that write or translate text talk to Evon in the same way you'd talk to OpenAI. So any AI service that offers an "OpenAI-compatible" connection works too. You don't need to change any code. Just change four lines in your `.env` file:

```bash
# The provider's OpenAI-compatible address
LLM_BASE_URL=https://api.openai.com/v1
# A model name that provider offers
LLM_MODEL=gpt-4o-mini
# Your key for that provider
LLM_API_KEY=sk-...
# Leave this empty if the model rejects the setting
LLM_REASONING_EFFORT=
```

| Provider | `LLM_BASE_URL` | Notes |
|---|---|---|
| Gnani Evon (default) | `https://api.vachana.ai/v1` | Uses your `GNANI_API_KEY`. Leave `LLM_API_KEY` empty. |
| OpenAI | `https://api.openai.com/v1` | Leave `LLM_REASONING_EFFORT` empty for models like `gpt-4o-mini` |
| Google Gemini | `https://generativelanguage.googleapis.com/v1beta/openai/` | Gemini's OpenAI-compatible address |
| Ollama (runs on your own computer) | `http://localhost:11434/v1` | No key needed. Download the model first, for example `ollama pull llama3.1` |
| Groq, Together, OpenRouter, vLLM and others | Their OpenAI-compatible address | Check the model supports "JSON mode" |

Good to know:

- **Your Gnani key only goes to Gnani.** If `LLM_BASE_URL` isn't a Gnani address and `LLM_API_KEY` is empty, the program stops and asks for `LLM_API_KEY` rather than send your Gnani key somewhere else.
- **The model must support JSON mode,** and tool calling for cookbooks [28](028-clinic-appointment-booking), [72](072-loan-prescreen-call), [74](074-claim-status-line), [80](080-transit-route-finder), [81](081-ev-charging-helpline), [83](083-address-landmark-capture) and [96](096-ai-npc).
- **The prompts were tuned on Evon,** including for Hindi and other Indian languages. Check the first results from another model carefully.
- **Token counts** in each README are Evon's. Other models count differently.
- **Most cookbooks also run without an AI model.** Their READMEs show the flag or sample file to use. Cookbooks 46 to 57 don't, apart from `--no-translate` in 57: their `--dry-run` is only a preview with made-up answers. The test runs of 66 and 67 replay saved Evon answers, but their real calls need a model. 69 (an n8n workflow), 71 (Gnani's own SDK) and 79 (a Make scenario) call Evon directly, so the settings above don't apply to them.

## Good habits

- **Test first, then run for real once.** After the real run, check that no audio clip is 0.0 seconds long and the total length looks right.
- **Use only the 13 tags above, and use them sparingly.** Two or three per paragraph is plenty. Tag the original text, not translations.
- **Plan for about 0.08 seconds of audio per character in Hindi.** To fit a time slot, the programs render once, measure, and re-render once a little faster or slower. If a line still runs over, shorten the text.
- **Make the audio once, then reuse the files.** Quiz clips, toy phrases and training audio are made ahead of time, so playing them sends nothing.
- **Put limits on anything the public can type into.** The Telegram bot caps messages at 300 characters, with a 10-second wait per user.
- **Know Evon's limits.** On Free and Pay-as-you-go plans, Evon takes 1 request a second and 100,000 tokens a day (reset at midnight IST). See [LLM limits](https://docs.gnani.ai/api/LLM/limits).
- **Never share your `.env` file,** and have medical, children's or other sensitive content checked by someone qualified for your market and language.

## If you see "Retrying"

Sometimes Gnani's service sends back empty audio or a temporary error. The programs notice this and ask again, up to 3 more times, printing a line like:

```text
  Retrying (1 of 3): the API sent back empty audio. Sending the same request again in 2s, so this line takes a little longer.
```

This is normal. It isn't stuck, and only that one line takes longer. If all 4 tries fail, the program stops with a clear `Error:` line. Wait a minute and run it again.

## For maintainers

- To report a security problem, see [SECURITY.md](SECURITY.md).
- To fix a cookbook or add a new one, see [CONTRIBUTING.md](CONTRIBUTING.md). CI ([.github/workflows/ci.yml](.github/workflows/ci.yml)) runs `sync_tags.py --check` and a dry run of every cookbook except 7 on each push, with no API key.
- The root `requirements.txt` pins the versions last tested. Each cookbook's own `requirements.txt` uses the same versions, so bump them together and re-run every cookbook.
- `tools/tags.json` holds the Timbre 3 model ID, the 13 tags and the 13 voices, and `tools/client_block.py` holds the API client every script uses. Edit either, then run `python3 tools/sync_tags.py` to update every script. `--check` fails if anything is out of sync or a sample uses an unknown tag.
- `tools/key_block.py` holds `load_key()`, which reads `.env`. It is copied into every script the same way. Cookbooks 46 to 57 have their own version in `gnani.py`: keep the 12 copies identical.
- `tools/edits_block.py` holds `save_text()`, which keeps a file someone edited by hand instead of overwriting it. Cookbooks 19, 21, 22 and 62 have it, copied in the same way.
- `tools/client_block.py` also retries empty audio and temporary 429/5xx responses (`TRIES` at the top). Change it there and run `sync_tags.py`.
- `sync_tags.py` refreshes the "Full script" block (folded at the bottom of each cookbook README) from the script, so edit the script, never the README copy.
- Each cookbook README follows the same beginner-first layout: plain summary, folder map, one-time setup, step-by-step run, make it your own, troubleshooting, diagram explained, then developer notes. Keep new cookbooks to it.

## License

The cookbooks are released under the [Apache License 2.0](LICENSE). You can use, change and share the code, including in commercial products, as long as you keep the licence and copyright notices and say which files you changed.

The people, phone numbers, addresses and businesses in the sample files are made up. Any match with real ones is a coincidence, so please don't call or message them.

The licence covers the code and samples in this repository, except the timetable in `080-transit-route-finder/delhi_metro/`, which has its own licence, the ODbL. See [ABOUT_THIS_DATA.md](080-transit-route-finder/delhi_metro/ABOUT_THIS_DATA.md). Calling Gnani's Timbre, Prisma and Evon still needs your own Gnani API key, and that use follows Gnani's terms of service.
