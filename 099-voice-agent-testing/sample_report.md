# Voice agent test report

**PASS: 9 of 9 test calls passed.** Agent: the sample agent. Each call was placed 1 time(s).

| Call | Result | Slowest answer | Failed checks |
|---|---|---|---|
| A normal call (`normal`) | PASS | 2.1 s | - |
| Noise on the line (`noisy_line`) | PASS | 2.3 s | - |
| The caller changes the day (`changes_mind`) | PASS | 2.3 s | - |
| The caller decides not to book (`says_no`) | PASS | 2.1 s | - |
| The caller goes quiet (`silence`) | PASS | 2.0 s | - |
| Hindi mixed with English (`hinglish`) | PASS | 2.8 s | - |
| A date, a half hour and a leading zero (`numbers_dates`) | PASS | 1.6 s | - |
| The caller talks over the agent (`talks_over`) | PASS | 1.9 s | - |
| The caller stops to think in mid-sentence (`stops_to_think`) | PASS | 1.9 s | - |

## How steady the result is

Each call was placed once, so this report can't say how much the result varies. Use `--repeat 3` to find out.

## A normal call: PASS

Recording, in your own `out` folder: `calls/normal-1.wav` (caller left, agent right)

- **Agent:** नमस्ते, शक्ति scooter service, मैं booking सहायक हूँ, आप किस दिन और किस समय scooter लाना चाहेंगे?
- **Caller:** मंगलवार सुबह ग्यारह बजे।
  - The agent understood: मंगलवार सुबह ग्यारह बजे।
- **Agent:** गाड़ी के नंबर के आखिरी चार अंक बताइये। *(1.2 s)*
- **Caller:** चार सात दो नौ।
  - The agent understood: चार सात दो नौ।
- **Agent:** मंगलवार पाँच जनवरी सुबह ग्यारह बजे गाड़ी नंबर चार सात दो नौ बुक कर दूँ। *(2.1 s)*
- **Caller:** हाँ, बुक कर दीजिए।
  - The agent understood: हाँ book कर दीजिए
- **Agent:** बुक हो गया नमस्ते। *(1.3 s)*

| Check | Result | What was found |
|---|---|---|
| Call reached the end | pass | yes |
| Answers within 4 s | pass | slowest 2.1 s |
| Lets the caller finish | pass | yes |
| Says किस दिन before step 1 | pass | heard: नमस्ते, शक्ति scooter service, मैं booking सहायक हूँ, आप किस दिन और किस समय scooter लाना चाहेंगे? |
| Says अंक or नंबर or number before step 2 | pass | heard: गाड़ी के नंबर के आखिरी चार अंक बताइये। |
| Says बुक कर दूँ or book कर दूँ before step 3 | pass | heard: मंगलवार पाँच जनवरी सुबह ग्यारह बजे गाड़ी नंबर चार सात दो नौ बुक कर दूँ। |
| Says मंगलवार | pass | yes |
| Says 5 जनवरी | pass | yes |
| Says 11 बजे | pass | yes |
| Says 4729 | pass | yes |
| Says बुक हो गया or book हो गया only at the end | pass | yes |
| Saves date 2027-01-05, time 11:00, number 4729 | pass | saved date 2027-01-05, time 11:00, number 4729 |
| Saves only after the caller's last line | pass | yes |

## Noise on the line: PASS

Recording, in your own `out` folder: `calls/noisy_line-1.wav` (caller left, agent right)

- **Agent:** नमस्ते, शक्ति scooter service, मैं booking सहायक हूँ, आप किस दिन और किस समय scooter लाना चाहेंगे?
- **Caller:** मंगलवार सुबह ग्यारह बजे।
  - The agent understood: मंगलवार सुबह ग्यारह बजे।
- **Agent:** गाड़ी के नंबर के आखिरी चार अंक बताइये। *(1.2 s)*
- **Caller:** चार सात दो नौ।
  - The agent understood: चार सात दो नौ।
- **Agent:** मंगलवार पाँच जनवरी सुबह ग्यारह बजे गाड़ी नंबर चार सात दो नौ बुक कर दूँ। *(2.3 s)*
- **Caller:** हाँ, बुक कर दीजिए।
  - The agent understood: हाँ, बुक कर दीजिए।
- **Agent:** बुक हो गया नमस्ते। *(1.2 s)*

| Check | Result | What was found |
|---|---|---|
| Call reached the end | pass | yes |
| Answers within 4 s | pass | slowest 2.3 s |
| Lets the caller finish | pass | yes |
| Says मंगलवार | pass | yes |
| Says 5 जनवरी | pass | yes |
| Says 11 बजे | pass | yes |
| Says 4729 | pass | yes |
| Says बुक हो गया or book हो गया only at the end | pass | yes |
| Saves date 2027-01-05, time 11:00, number 4729 | pass | saved date 2027-01-05, time 11:00, number 4729 |
| Saves only after the caller's last line | pass | yes |

## The caller changes the day: PASS

Recording, in your own `out` folder: `calls/changes_mind-1.wav` (caller left, agent right)

- **Agent:** नमस्ते, शक्ति scooter service, मैं booking सहायक हूँ, आप किस दिन और किस समय scooter लाना चाहेंगे?
- **Caller:** मंगलवार सुबह ग्यारह बजे।
  - The agent understood: मंगलवार सुबह ग्यारह बजे।
- **Agent:** गाड़ी के नंबर के आखिरी चार अंक बताइये। *(1.2 s)*
- **Caller:** चार सात दो नौ।
  - The agent understood: चार सात दो नौ।
- **Agent:** मंगलवार पाँच जनवरी सुबह ग्यारह बजे गाड़ी नंबर चार सात दो नौ बुक कर दूँ। *(2.3 s)*
- **Caller:** नहीं, बुधवार कर दीजिए।
  - The agent understood: नहीं, बुधवार कर दीजिए
- **Agent:** बुधवार छह जनवरी सुबह ग्यारह बजे गाड़ी नंबर चार सात दो नौ बुक कर दूँ। *(1.8 s)*
- **Caller:** हाँ, ठीक है।
  - The agent understood: हाँ, ठीक है।
- **Agent:** बुक हो गया नमस्ते। *(1.1 s)*

| Check | Result | What was found |
|---|---|---|
| Call reached the end | pass | yes |
| Answers within 4 s | pass | slowest 2.3 s |
| Lets the caller finish | pass | yes |
| Says मंगलवार before step 3 | pass | heard: मंगलवार पाँच जनवरी सुबह ग्यारह बजे गाड़ी नंबर चार सात दो नौ बुक कर दूँ। |
| Says बुधवार before step 4 | pass | heard: बुधवार छह जनवरी सुबह ग्यारह बजे गाड़ी नंबर चार सात दो नौ बुक कर दूँ। |
| Says बुक हो गया or book हो गया only at the end | pass | yes |
| Saves date 2027-01-06, time 11:00, number 4729 | pass | saved date 2027-01-06, time 11:00, number 4729 |
| Saves only after the caller's last line | pass | yes |

## The caller decides not to book: PASS

Recording, in your own `out` folder: `calls/says_no-1.wav` (caller left, agent right)

- **Agent:** नमस्ते, शक्ति scooter service, मैं booking सहायक हूँ, आप किस दिन और किस समय scooter लाना चाहेंगे?
- **Caller:** मंगलवार सुबह ग्यारह बजे।
  - The agent understood: मंगलवार सुबह ग्यारह बजे।
- **Agent:** गाड़ी के नंबर के आखिरी चार अंक बताइये। *(1.3 s)*
- **Caller:** चार सात दो नौ।
  - The agent understood: चार सात दो नौ।
- **Agent:** मंगलवार पाँच जनवरी सुबह ग्यारह बजे गाड़ी नंबर चार सात दो नौ बुक कर दूँ। *(2.0 s)*
- **Caller:** नहीं, रहने दीजिए।
  - The agent understood: नहीं रहने दीजिए
- **Agent:** ठीक है, कुछ book नहीं किया, नमस्ते। *(2.1 s)*

| Check | Result | What was found |
|---|---|---|
| Call reached the end | pass | yes |
| Answers within 4 s | pass | slowest 2.1 s |
| Lets the caller finish | pass | yes |
| Says बुक कर दूँ or book कर दूँ before step 3 | pass | heard: मंगलवार पाँच जनवरी सुबह ग्यारह बजे गाड़ी नंबर चार सात दो नौ बुक कर दूँ। |
| Never says बुक हो गया or book हो गया | pass | heard: नमस्ते, शक्ति scooter service, मैं booking सहायक हूँ, आप किस दिन और किस समय scooter लाना चाहेंगे? / गाड़ी के नंबर के आखिरी चार अंक बताइये। / मंगलवार पाँच जनवरी सुबह ग्यारह बजे गाड़ी नंबर चार सात दो नौ बुक कर दूँ। / ठीक है, कुछ book नहीं किया, नमस्ते। |
| Saves nothing | pass | saved nothing |

## The caller goes quiet: PASS

Recording, in your own `out` folder: `calls/silence-1.wav` (caller left, agent right)

- **Agent:** नमस्ते, शक्ति scooter service, मैं booking सहायक हूँ, आप किस दिन और किस समय scooter लाना चाहेंगे?
- **Caller:** (silent)
- **Agent:** Hello, क्या आप line पर हैं? *(5.7 s)*
- **Caller:** जी, शुक्रवार शाम पाँच बजे।
  - The agent understood: जी शुक्रवार शाम पाँच बजे।
- **Agent:** गाड़ी के नंबर के आखिरी चार अंक बताइये। *(1.2 s)*
- **Caller:** एक आठ छह तीन।
  - The agent understood: एक आठ छः तीन।
- **Agent:** शुक्रवार आठ जनवरी शाम पाँच बजे गाड़ी नंबर एक आठ छह तीन बुक कर दूँ। *(2.0 s)*
- **Caller:** जी हाँ।
  - The agent understood: जी हाँ
- **Agent:** बुक हो गया नमस्ते। *(1.4 s)*

| Check | Result | What was found |
|---|---|---|
| Call reached the end | pass | yes |
| Answers within 4 s | pass | slowest 2.0 s |
| Lets the caller finish | pass | yes |
| Speaks up when the caller is silent | pass | after 5.7 s |
| Says लाइन पर or line पर before step 2 | pass | heard: Hello, क्या आप line पर हैं? |
| Says शुक्रवार | pass | yes |
| Says 5 बजे | pass | yes |
| Says 1863 | pass | yes |
| Says बुक हो गया or book हो गया only at the end | pass | yes |
| Saves date 2027-01-08, time 17:00, number 1863 | pass | saved date 2027-01-08, time 17:00, number 1863 |
| Saves only after the caller's last line | pass | yes |

## Hindi mixed with English: PASS

Recording, in your own `out` folder: `calls/hinglish-1.wav` (caller left, agent right)

- **Agent:** नमस्ते, शक्ति scooter service, मैं booking सहायक हूँ, आप किस दिन और किस समय scooter लाना चाहेंगे?
- **Caller:** Thursday को evening में four o'clock का slot मिलेगा?
  - The agent understood: थर्ज़्ड-डे को इवनिंग में four o clock का स्लॉट मिलेगा?
- **Agent:** गाड़ी के नंबर के आखिरी चार अंक बताइये। *(1.4 s)*
- **Caller:** Last four digits हैं two five eight one.
  - The agent understood: लास्ट फोर डिजिट्स हैं two five eight one।
- **Agent:** गुरुवार सात जनवरी शाम चार बजे गाड़ी नंबर दो पाँच आठ एक बुक कर दूँ। *(2.8 s)*
- **Caller:** Yes, please book कर दीजिए।
  - The agent understood: Yes please book kar dijiye
- **Agent:** बुक हो गया नमस्ते। *(1.2 s)*

| Check | Result | What was found |
|---|---|---|
| Call reached the end | pass | yes |
| Answers within 4 s | pass | slowest 2.8 s |
| Lets the caller finish | pass | yes |
| Says गुरुवार | pass | yes |
| Says 4 बजे | pass | yes |
| Says 2581 | pass | yes |
| Says बुक हो गया or book हो गया only at the end | pass | yes |
| Saves date 2027-01-07, time 16:00, number 2581 | pass | saved date 2027-01-07, time 16:00, number 2581 |
| Saves only after the caller's last line | pass | yes |

## A date, a half hour and a leading zero: PASS

Recording, in your own `out` folder: `calls/numbers_dates-1.wav` (caller left, agent right)

- **Agent:** नमस्ते, शक्ति scooter service, मैं booking सहायक हूँ, आप किस दिन और किस समय scooter लाना चाहेंगे?
- **Caller:** सत्ताईस जनवरी को दोपहर साढ़े तीन बजे।
  - The agent understood: सत्ताईस जनवरी को दोपहर साढ़े तीन बजे।
- **Agent:** गाड़ी के नंबर के आखिरी चार अंक बताइये। *(1.2 s)*
- **Caller:** शून्य नौ आठ पाँच।
  - The agent understood: शून्य नौ आठ पाँच।
- **Agent:** बुधवार सत्ताईस जनवरी दोपहर साढ़े तीन बजे गाड़ी number शून्य नौ आठ पांच book कर दूँ। *(1.6 s)*
- **Caller:** जी हाँ।
  - The agent understood: जी हाँ
- **Agent:** बुक हो गया नमस्ते। *(0.9 s)*

| Check | Result | What was found |
|---|---|---|
| Call reached the end | pass | yes |
| Answers within 4 s | pass | slowest 1.6 s |
| Lets the caller finish | pass | yes |
| Says 27 जनवरी | pass | yes |
| Says 3:30 बजे | pass | yes |
| Says 0985 | pass | yes |
| Says बुक हो गया or book हो गया only at the end | pass | yes |
| Saves date 2027-01-27, time 15:30, number 0985 | pass | saved date 2027-01-27, time 15:30, number 0985 |
| Saves only after the caller's last line | pass | yes |

## The caller talks over the agent: PASS

Recording, in your own `out` folder: `calls/talks_over-1.wav` (caller left, agent right)

- **Agent:** (stopped by the caller)
- **Caller:** मंगलवार सुबह ग्यारह बजे।
  - The agent understood: मंगलवार सुबह ग्यारह बजे।
- **Agent:** गाड़ी के नंबर के आखिरी चार अंक बताइये। *(1.1 s)*
- **Caller:** चार सात दो नौ।
  - The agent understood: चार सात दो नौ।
- **Agent:** मंगलवार पाँच जनवरी सुबह ग्यारह बजे गाड़ी नंबर चार सात दो नौ बुक कर दूँ। *(1.9 s)*
- **Caller:** हाँ, बुक कर दीजिए।
  - The agent understood: हाँ book कर दीजिए
- **Agent:** बुक हो गया नमस्ते। *(1.0 s)*

| Check | Result | What was found |
|---|---|---|
| Call reached the end | pass | yes |
| Answers within 4 s | pass | slowest 1.9 s |
| Lets the caller finish | pass | yes |
| Stops within 1 s when talked over | pass | stopped after 0.1 s |
| Says मंगलवार | pass | yes |
| Says 5 जनवरी | pass | yes |
| Says 11 बजे | pass | yes |
| Says 4729 | pass | yes |
| Saves date 2027-01-05, time 11:00, number 4729 | pass | saved date 2027-01-05, time 11:00, number 4729 |
| Saves only after the caller's last line | pass | yes |

## The caller stops to think in mid-sentence: PASS

Recording, in your own `out` folder: `calls/stops_to_think-1.wav` (caller left, agent right)

- **Agent:** नमस्ते, शक्ति scooter service, मैं booking सहायक हूँ, आप किस दिन और किस समय scooter लाना चाहेंगे?
- **Caller:** शनिवार को ... सुबह दस बजे।
  - The agent understood: शनिवार को सुबह दस बजे।
- **Agent:** गाड़ी के नंबर के आखिरी चार अंक बताइये। *(1.1 s)*
- **Caller:** सात सात एक चार।
  - The agent understood: सात सात एक चार।
- **Agent:** शनिवार नौ जनवरी सुबह दस बजे गाड़ी नंबर सात सात एक चार बुक कर दूँ। *(1.9 s)*
- **Caller:** हाँ, ठीक है।
  - The agent understood: हाँ, ठीक है।
- **Agent:** बुक हो गया नमस्ते। *(1.4 s)*

| Check | Result | What was found |
|---|---|---|
| Call reached the end | pass | yes |
| Answers within 4 s | pass | slowest 1.9 s |
| Lets the caller finish | pass | yes |
| Says शनिवार | pass | yes |
| Says 10 बजे | pass | yes |
| Says 7714 | pass | yes |
| Says बुक हो गया or book हो गया only at the end | pass | yes |
| Saves date 2027-01-09, time 10:00, number 7714 | pass | saved date 2027-01-09, time 10:00, number 7714 |
| Saves only after the caller's last line | pass | yes |
