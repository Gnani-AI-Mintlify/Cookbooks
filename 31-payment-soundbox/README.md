# Payment soundbox for small shops

> **Reading this in VS Code, Notepad or TextEdit?** You're looking at the raw text, full of symbols like `#`, `**`, `|` and `` ``` ``. In **VS Code**, press **Ctrl + Shift + V** (Mac: **Cmd + Shift + V**) to see the formatted page, with real headings, bold text, tables and clickable links. On GitHub the page is formatted automatically.

Have a shop's speaker say each UPI payment out loud, like "यूपीआई से बारह हज़ार पचास रुपये प्राप्त हुए", in two ways: **online**, made fresh for every payment, or **offline**, built from clips made once.

> **Hear both first:** [online/sample.mp3](online/sample.mp3) (28 seconds) and [offline/sample.mp3](offline/sample.mp3) (29 seconds). Both announce the same eight payments, from ₹0.75 to ₹1,00,000.

A **soundbox** is the small speaker next to a shop's QR code that says out loud how much a customer just paid. This cookbook comes in two complete versions. Each folder works on its own, with its own guide, so **pick one and follow only that folder**. This page helps you choose.

## Contents

1. [The two versions side by side](#the-two-versions-side-by-side)
2. [Which one is for you?](#which-one-is-for-you)
3. [Why not just join single words?](#why-not-just-join-single-words)
4. [Cost at a glance](#cost-at-a-glance)
5. [Start here](#start-here)

## The two versions side by side

| | [Online](online) | [Offline](offline) |
|---|---|---|
| **How it speaks** | Sends the whole sentence to Gnani's text-to-speech service (Timbre 3) when the payment arrives | Plays clips made once in advance: a whole sentence for your common amounts, joined phrases for the rest |
| **How it sounds** | Natural, like a person reading it, every time | Common amounts sound natural. Other amounts are joined from 2 to 6 phrases; you can hear the joins if you listen closely |
| **Internet at the counter** | Needed for every new amount | Not needed. Only once, to make the clips |
| **Wait before it speaks** | About 1 second for a new amount (0.8 to 1.7 s on the sample run); instant for an amount said before | Instant |
| **Cost to set up** | About ₹0.05 (one fallback line) | About ₹15.70, once, for 8,716 characters |
| **Cost per payment** | About ₹0.07 for a new amount, nothing for a repeat | Nothing |
| **Space on the device** | Grows as new amounts are cached, about 75 KB each | 18.7 MB, fixed |
| **If the internet drops** | Says a general line, "यूपीआई से भुगतान प्राप्त हुआ।", without the amount | Nothing changes |
| **Changing the voice or words** | Takes effect on the next payment, at no extra cost | Makes the clips again: up to about ₹15.70 |
| **First-time setup** | About 10 minutes | About 20 minutes, mostly waiting for the clips |
| **Program** | [announce_payment.py](online/announce_payment.py), one command | [make_soundbox.py](offline/make_soundbox.py), two commands: `prerender` once, then `announce` |

## Which one is for you?

**Choose [online](online) if:**

- the counter or device has a reliable internet connection (Wi-Fi, or a phone or soundbox with a SIM)
- you want every announcement to sound natural
- you want to try voices and wording cheaply, or change them often

**Choose [offline](offline) if:**

- the internet at the counter drops often, or there isn't any
- the speaker must talk the instant a payment lands
- you don't want a bill that grows with every payment

**Not sure?** Start with online. It costs less than a rupee to try, and the voice and words you settle on can be used in the offline version later.

**Want both?** A device can speak live when it's online and use the offline clips when it isn't. The online version already falls back to a general line; a developer can make it fall back to the offline clips instead, so the amount is still said.

## Why not just join single words?

The simplest soundbox records each number word once (एक, दो, ... निन्यानवे, सौ, हज़ार) and joins them. It sounds choppy, because a word recorded on its own is spoken like a whole sentence: it rises and falls and ends as if it were the last word. Joined together, every word sounds like it's finishing a sentence.

Different ways of building the same announcements were compared by ear, without knowing which was which:

| Compared | What was found |
|---|---|
| Six ways, from single words joined together to whole sentences made in one go | **A whole sentence sounded most natural**, like a real person. This is what the online version does. Common amounts as whole sentences, with the rest joined from phrases, was **good enough offline**. This is what the offline version does. |
| Three ways of joining the same phrases: plainly, with a short breath after "यूपीआई से"; with matched loudness and overlapping joins; and with loudness, pitch and pace all reshaped | **The plain join sounded best.** Reshaping the clips after they were made didn't help, so the offline version joins them as they are. |

One join can still be heard: "सौ" (hundred), as in "चार सौ", is made as a short phrase of its own and can sound slightly different from the words around it.

So both versions use whole sentences wherever they can. The offline version joins **phrases spoken in their place**, such as "पचास रुपये प्राप्त हुए।" at the end of an amount, which cuts the joins in ₹12,050.50 from 8 to 3.

## Cost at a glance

Rates: Timbre 3 costs ₹18 per 10,000 characters ([app.gnani.ai](https://app.gnani.ai), as of 25 Nov 2026). One announcement is about 40 characters.

| Payments a day | Online, every amount new (the most it can cost) | Offline |
|---|---|---|
| 30 | About ₹65 a month | ₹15.70 once, then nothing |
| 100 | About ₹216 a month | ₹15.70 once, then nothing |
| 300 | About ₹650 a month | ₹15.70 once, then nothing |

Online is cheaper than these figures in practice, because repeated amounts (₹10, ₹20, ₹50) come from its cache for free, and the cache keeps growing. Offline pays for itself after about 220 new amounts announced online.

## Start here

- **[Online version](online/README.md#run-it-step-by-step)**: step-by-step guide
- **[Offline version](offline/README.md#run-it-step-by-step)**: step-by-step guide

Both guides start from scratch: installing Python, getting a Gnani key, and a free test run before anything is charged.
