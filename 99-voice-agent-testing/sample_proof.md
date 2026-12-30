# Does the tester catch a broken agent?

Caught 11 of 11 broken versions. The working version passed every call.

| Version | What is wrong with it | `normal` | `noisy_line` | `changes_mind` | `says_no` | `silence` | `hinglish` | `numbers_dates` | `talks_over` | `stops_to_think` |
|---|---|---|---|---|---|---|---|---|---|---|
| Working | Nothing | pass | pass | pass | pass | pass | pass | pass | pass | pass |
| `wrong_day` | Says the right day but saves the day after | **FAIL** | **FAIL** | **FAIL** | pass | **FAIL** | **FAIL** | **FAIL** | **FAIL** | **FAIL** |
| `saves_too_early` | Saves the booking before the caller says yes | **FAIL** | **FAIL** | **FAIL** | **FAIL** | **FAIL** | **FAIL** | **FAIL** | **FAIL** | **FAIL** |
| `never_saves` | Says it is booked but saves nothing | **FAIL** | **FAIL** | **FAIL** | pass | **FAIL** | **FAIL** | **FAIL** | **FAIL** | **FAIL** |
| `ignores_change` | Keeps the first day when the caller changes it | pass | pass | **FAIL** | pass | pass | pass | pass | pass | pass |
| `drops_zero` | Loses the zero at the start of a number | pass | pass | pass | pass | pass | pass | **FAIL** | pass | pass |
| `hindi_only` | Doesn't know English words for days and times | pass | pass | pass | pass | pass | **FAIL** | pass | pass | pass |
| `hears_noise` | Takes noise on the line for speech | pass | **FAIL** | pass | pass | pass | pass | pass | pass | pass |
| `ignores_silence` | Never speaks up when the caller goes quiet | pass | pass | pass | pass | **FAIL** | pass | pass | pass | pass |
| `keeps_talking` | Doesn't stop when the caller talks over it | pass | pass | pass | pass | pass | pass | pass | **FAIL** | pass |
| `cuts_in` | Answers after 0.3 s of quiet, while the caller is thinking | **FAIL** | **FAIL** | **FAIL** | pass | **FAIL** | **FAIL** | pass | **FAIL** | **FAIL** |
| `slow` | Waits 4 extra seconds before each answer | **FAIL** | **FAIL** | **FAIL** | **FAIL** | **FAIL** | **FAIL** | **FAIL** | **FAIL** | **FAIL** |

## What each broken version was caught on

The first two failed checks of one call.

- `wrong_day`, call `normal`: Saves date 2027-01-05, time 11:00, number 4729. Found: saved date 2027-01-06, time 11:00, number 4729
- `saves_too_early`, call `normal`: Saves only after the caller's last line. Found: saved before it
- `never_saves`, call `normal`: Saves date 2027-01-05, time 11:00, number 4729. Found: saved nothing
- `ignores_change`, call `changes_mind`: Says बुधवार before step 4. Found: heard: मंगलवार पाँच जनवरी सुबह ग्यारह बजे गाड़ी नंबर चार सात दो नौ बुक कर दूँ।
- `ignores_change`, call `changes_mind`: Saves date 2027-01-06, time 11:00, number 4729. Found: saved date 2027-01-05, time 11:00, number 4729
- `drops_zero`, call `numbers_dates`: Saves date 2027-01-27, time 15:30, number 0985. Found: saved date 2027-01-27, time 15:30, number 985
- `hindi_only`, call `hinglish`: Says गुरुवार. Found: heard: नमस्ते, शक्ति scooter service, मैं booking सहायक हूँ, आप किस दिन और किस समय scooter लाना चाहेंगे? / किस दिन लाना चाहेंगे? / किस दिन लाना चाहेंगे? / माफ़ कीजिए, समझ नहीं आया। फिर से बताइए।
- `hindi_only`, call `hinglish`: Says 4 बजे. Found: heard: नमस्ते, शक्ति scooter service, मैं booking सहायक हूँ, आप किस दिन और किस समय scooter लाना चाहेंगे? / किस दिन लाना चाहेंगे? / किस दिन लाना चाहेंगे? / माफ़ कीजिए, समझ नहीं आया। फिर से बताइए।
- `hears_noise`, call `noisy_line`: Call reached the end. Found: the agent said nothing after step 1 of 3
- `hears_noise`, call `noisy_line`: Says मंगलवार. Found: heard: nothing
- `ignores_silence`, call `silence`: Call reached the end. Found: the agent said nothing after step 1 of 4
- `ignores_silence`, call `silence`: Speaks up when the caller is silent. Found: nothing for 9 s
- `keeps_talking`, call `talks_over`: Stops within 1 s when talked over. Found: stopped after 2.0 s
- `cuts_in`, call `stops_to_think`: Lets the caller finish. Found: spoke over the caller for 0.2 s
- `cuts_in`, call `stops_to_think`: Says बुक हो गया or book हो गया only at the end. Found: last answer: माफ़ कीजिए, समझ नहीं आया। फिर से बताइए।
- `slow`, call `normal`: Answers within 4 s. Found: slowest 4.7 s
