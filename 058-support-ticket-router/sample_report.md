# Accuracy report

| Checked against your labels | Evon got right | Always guessing the most common label |
|---|---|---|
| Queue | 39 of 40 (98%) | 9 of 40 (22%) |
| Priority | 38 of 40 (95%) | 19 of 40 (48%) |
| Both right | 37 of 40 (92%) | - |

**'urgent' tickets:** 11 labelled. Missed: none. False alarms: none.

## By queue

| Queue | Tickets with this label | Evon found | Evon put here | Of those, right |
|---|---|---|---|---|
| orders_delivery | 9 | 9 of 9 (100%) | 9 | 9 of 9 (100%) |
| returns_refunds | 9 | 8 of 9 (89%) | 8 | 8 of 8 (100%) |
| payments | 7 | 7 of 7 (100%) | 7 | 7 of 7 (100%) |
| account_login | 6 | 6 of 6 (100%) | 6 | 6 of 6 (100%) |
| product_question | 5 | 5 of 5 (100%) | 5 | 5 of 5 (100%) |
| other | 4 | 4 of 4 (100%) | 5 | 4 of 5 (80%) |

## By language

| Language | Queue right | Priority right |
|---|---|---|
| Hindi | 12 of 12 (100%) | 11 of 12 (92%) |
| Hinglish | 6 of 6 (100%) | 5 of 6 (83%) |
| Tamil | 4 of 4 (100%) | 4 of 4 (100%) |
| Telugu | 3 of 3 (100%) | 3 of 3 (100%) |
| Kannada | 3 of 3 (100%) | 3 of 3 (100%) |
| Marathi | 4 of 4 (100%) | 4 of 4 (100%) |
| Bengali | 3 of 3 (100%) | 3 of 3 (100%) |
| Gujarati | 2 of 2 (100%) | 2 of 2 (100%) |
| English | 2 of 3 (67%) | 3 of 3 (100%) |

## Every mistake

- **T12** (Hindi): दफ़्तर के लिए GST वाला बिल चाहिए। कहाँ से डाउनलोड करूँ?
  - You said: payments, low
  - Evon said: payments, normal (GST bill download request)
- **T17** (Hinglish): App mein apna naya mobile number kaise daalu? Purana wala ab bhi chal raha hai.
  - You said: account_login, low
  - Evon said: account_login, normal (Update mobile number in app)
- **T39** (English): The pressure cooker lid flew off while cooking and nearly hit my son. What should I do?
  - You said: returns_refunds, urgent
  - Evon said: other, urgent (pressure cooker safety incident)
