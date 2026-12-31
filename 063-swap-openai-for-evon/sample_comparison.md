# Side by side

| | Evon (`evon-v3.5`) | OpenAI |
|---|---|---|
| Questions answered | 12 of 12 | **not run** |
| In the right script | 12 of 12 | not run |
| Has the expected words | 12 of 12 | not run |
| Has no wrong words | 2 of 2 | not run |
| Not empty or cut short | 12 of 12 | not run |

These are simple checks, not a verdict. Ask someone who speaks the language which answer is better.

## P01 Hindi

**Question:** मेरी बस रात 9 बजे की है। शाम 6 बजे टिकट रद्द करूँ तो कितना पैसा कटेगा?

| Evon | OpenAI |
|---|---|
| आपकी बस रात 9 बजे की है और आप शाम 6 बजे रद्द कर रहे हैं, जो 3 घंटे का अंतर है। चूंकि यह 4 घंटे से कम है, इसलिए 50% पैसा कटेगा। | *not run* |
| right script, expected words found, 0.7 s | not run |

## P02 Hinglish

**Question:** Kal ticket cancel kiya tha. Refund kitne din mein aayega?

| Evon | OpenAI |
|---|---|
| Refund 5 working days mein aayega. | *not run* |
| right script, expected words found, 0.3 s | not run |

## P03 Tamil

**Question:** என் பையின் எடை 22 கிலோ. கூடுதல் கட்டணம் எவ்வளவு?

| Evon | OpenAI |
|---|---|
| உங்கள் பையின் எடை 22 கிலோ, இது 15 கிலோ வரம்பை மீறுவதால் கூடுதல் கட்டணம் ₹100. | *not run* |
| right script, expected words found, 0.3 s | not run |

## P04 Telugu

**Question:** మా పాపకు మూడేళ్లు. తనకి టికెట్ కొనాలా?

| Evon | OpenAI |
|---|---|
| మీ పాపకు మూడేళ్లు కాబట్టి, టికెట్ కొనాల్సిన అవసరం లేదు. | *not run* |
| right script, expected words found, 0.3 s | not run |

## P05 Kannada

**Question:** ನನ್ನ ಬಸ್ ರಾತ್ರಿ 10 ಗಂಟೆಗೆ. ಮಧ್ಯಾಹ್ನ 2 ಗಂಟೆಗೆ ರದ್ದು ಮಾಡಿದರೆ ಪೂರ್ತಿ ಹಣ ವಾಪಸ್ ಬರುತ್ತದಾ?

| Evon | OpenAI |
|---|---|
| ಹೌದು, ಬಸ್ ರಾತ್ರಿ 10 ಗಂಟೆಗೆ ಮತ್ತು ರದ್ದು ಮಧ್ಯಾಹ್ನ 2 ಗಂಟೆಗೆ ಮಾಡಿದರೆ 8 ಗಂಟೆಗಳ ಅಂತರವಿರುತ್ತದೆ, ಇದು 4 ಗಂಟೆಗಳಿಗಿಂತ ಹೆಚ್ಚು. ಆದ್ದರಿಂದ ಪೂರ್ತಿ ಹಣ ವಾಪಸ್ ಬರುತ್ತದೆ. | *not run* |
| right script, expected words found, 0.4 s | not run |

## P06 Marathi

**Question:** रात्री 12 वाजता हेल्पलाइनवर कोणी बोलेल का?

| Evon | OpenAI |
|---|---|
| हेल्पलाइन सकाळी ६ ते रात्री ११ पर्यंत खुली असते, त्यामुळे रात्री १२ वाजता कोणीही बोलेल नाही. हेल्पलाइन नंबर: १८००-०००-००००. | *not run* |
| right script, expected words found, 0.6 s | not run |

## P07 Bengali

**Question:** আমার দুটো ব্যাগ আছে, প্রতিটা ১০ কেজি। বাড়তি কত টাকা লাগবে?

| Evon | OpenAI |
|---|---|
| আপনার দুটো ব্যাগের জন্য বাড়তি ১০০ টাকা লাগবে। | *not run* |
| right script, expected words found, 0.3 s | not run |

## P08 Gujarati

**Question:** મારું રિફંડ હજુ બેંકમાં આવ્યું નથી. કેટલા દિવસ રાહ જોવી?

| Evon | OpenAI |
|---|---|
| રિફંડ બેંકમાં આવવામાં 5 કાર્યદિવસ લાગે છે. | *not run* |
| right script, expected words found, 0.2 s | not run |

## P09 Malayalam

**Question:** ബസിൽ വളർത്തുനായയെ കൊണ്ടുവരാമോ?

| Evon | OpenAI |
|---|---|
| വളർത്തുനായയെ ബസ്സിൽ കൊണ്ടുവരാൻ സാധിക്കുമോ എന്നതിനെക്കുറിച്ചുള്ള വിവരങ്ങൾ എന്റെ പക്കലില്ല. കൂടുതൽ സഹായത്തിനായി ഹെൽപ്പ്ലൈൻ 1800-000-0000 ബന്ധപ്പെടുക. | *not run* |
| right script, expected words found, 0.5 s | not run |

## P10 Punjabi

**Question:** ਕੀ ਬੱਸ ਵਿੱਚ ਵਾਈ-ਫਾਈ ਮਿਲੇਗਾ?

| Evon | OpenAI |
|---|---|
| ਮੈਂ ਇਸ ਬਾਰੇ ਜਾਣਕਾਰੀ ਨਹੀਂ ਰੱਖਦਾ, ਕਿਰਪਾ ਕਰਕੇ ਸਾਡੇ ਹੈਲਪਲਾਈਨ ਨੰਬਰ 1800-000-0000 'ਤੇ ਸੰਪਰਕ ਕਰੋ। | *not run* |
| right script, expected words found, 0.6 s | not run |

## P11 Odia

**Question:** ଟିକେଟ ବାତିଲ କଲେ ଟଙ୍କା କେତେ ଦିନରେ ଫେରିବ?

| Evon | OpenAI |
|---|---|
| ଟିକେଟ ବାତିଲ କରିବା ପରେ ରିଫଣ୍ଡ 5 କାର୍ଯ୍ୟଦିନ ମଧ୍ୟରେ ବ୍ୟାଙ୍କ ଆକାଉଣ୍ଟରେ ପହଞ୍ଚିଯାଏ। | *not run* |
| right script, expected words found, 1.0 s | not run |

## P12 English

**Question:** Can I change my travel date after booking?

| Evon | OpenAI |
|---|---|
| I don't know if you can change your travel date after booking. For help, contact the helpline at 1800-000-0000. | *not run* |
| right script, expected words found, 0.3 s | not run |
