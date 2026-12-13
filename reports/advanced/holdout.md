# Orbit retrieval | holdout

Measured 2026-12-13T12:06:24+00:00. [Raw observations](holdout.json).

30 single, 12 compound and 8 unsupported questions. Each query has equal weight.

| k | Floor | Passes | Policy | Precision | Relative gain | Recall | Compound complete | Empty on unsupported | Chunks | Median ms | Unstable |
|---:|---:|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 4 | 0.40 | 3 | baseline | 60.52% | — | 98.81% | 91.67% | 37.50% | 2.64 | 148.5 | 0 |
| 4 | 0.40 | 3 | focused | 88.29% | +45.9% | 100.00% | 100.00% | 37.50% | 1.60 | 166.0 | 0 |
| 2 | 0.40 | 1 | baseline | 76.19% | — | 98.81% | 91.67% | 37.50% | 1.74 | 142.5 | 0 |
| 2 | 0.40 | 1 | focused | 91.67% | +20.3% | 100.00% | 100.00% | 37.50% | 1.45 | 157.0 | 0 |
| 6 | 0.40 | 1 | baseline | 57.78% | — | 98.81% | 91.67% | 37.50% | 3.07 | 147.5 | 0 |
| 6 | 0.40 | 1 | focused | 88.17% | +52.6% | 100.00% | 100.00% | 37.50% | 1.62 | 157.5 | 0 |
| 4 | 0.50 | 1 | baseline | 71.03% | — | 84.52% | 66.67% | 75.00% | 1.60 | 143.5 | 0 |
| 4 | 0.50 | 1 | focused | 84.92% | +19.6% | 86.90% | 75.00% | 75.00% | 1.26 | 155.5 | 0 |

Precision, recall and context size use answerable queries. Empty-context rate uses unsupported questions. Median retrieval time includes all requests, excluding generation. Unstable counts questions with different ordered context IDs across passes. Single-pass profiles cannot estimate stability.

## Primary comparison

- **focused** changes precision by +27.78 percentage points and recall by +1.19 points. Relative precision gain is +45.90% (paired 95% interval +26.95% to +70.00%).

## Evidence by question

The table shows selected chunk IDs for the first pass at default settings. The raw file records every pass, cosine score and retrieval time.

| ID | Question | Required | baseline | focused |
|---|---|---|---|---|
| s01 | Can I use a desk on Sunday, or stay overnight with a membership? | hours:1:1 | hours:1:1, booking:2:1, guests:1:1, booking:3:1 | hours:1:1, booking:2:1, guests:1:1, booking:3:1 |
| s02 | What do I need to show at reception to get my first access pass? | hours:2:1 | hours:2:1 | hours:2:1 |
| s03 | How late can I enter on a weekday evening? | hours:3:1 | hours:3:1, booking:3:1 | hours:3:1 |
| s04 | If I stay an extra hour on Start, what will the extension cost? | tariffs:1:1 | tariffs:1:1, booking:3:1 | tariffs:1:1, booking:3:1 |
| s05 | Can I step out for lunch and come back on my Day pass? | tariffs:2:1 | tariffs:2:1 | tariffs:2:1 |
| s06 | Can two coworkers split the eight visits on one Sputnik package? | tariffs:3:1 | tariffs:3:1, cancellation:1:1, guests:1:1, booking:2:1 | tariffs:3:1 |
| s07 | Does Luna have an HDMI television or a video conferencing camera? | rooms:1:1 | rooms:1:1, rooms:2:1 | rooms:1:1 |
| s08 | What equipment is included when I rent the Mars room? | rooms:2:1 | rooms:2:1, rooms:1:1, rooms:3:1, cancellation:2:1 | rooms:2:1 |
| s09 | What is the longest continuous meeting room reservation I can make? | rooms:3:1 | rooms:3:1, booking:1:1, booking:3:1, cancellation:2:1 | rooms:3:1, booking:1:1, booking:3:1 |
| s10 | Which details do I need to submit when reserving a desk through the portal? | booking:1:1 | booking:1:1, booking:2:1, cancellation:1:1, booking:3:1 | booking:1:1 |
| s11 | How long will you hold my paid desk if I arrive late? | booking:2:1 | booking:2:1, booking:3:1, booking:1:1, cancellation:1:1 | booking:2:1 |
| s12 | If our meeting starts late, will the booked time shift automatically? | booking:3:1 | booking:3:1, booking:2:1, booking:1:1, cancellation:2:1 | booking:3:1 |
| s13 | Do I get my Sputnik visit back if I cancel my desk exactly six hours ahead? | cancellation:1:1 | cancellation:1:1, booking:2:1, tariffs:3:1, booking:1:1 | cancellation:1:1 |
| s14 | What percentage do I get back for cancelling Mars exactly two hours ahead? | cancellation:2:1 | cancellation:2:1, cancellation:1:1, rooms:3:1, rooms:2:1 | cancellation:2:1 |
| s15 | Can my refund go to a different card, and how many business days will it take? | cancellation:3:1 | cancellation:3:1 | cancellation:3:1, payments:2:1 |
| s16 | Do I need to bring a USB-C adapter when renting a monitor? | equipment:1:1 | equipment:1:1 | equipment:1:1 |
| s17 | How many pages can I scan to PDF for free each day? | equipment:2:1 | equipment:2:1 | equipment:2:1 |
| s18 | Where do visitors get the Wi-Fi password and how often does it change? | equipment:3:1 | equipment:3:1, hours:2:1 | equipment:3:1 |
| s19 | Does the Start plan include a complimentary guest visit? | guests:1:1 | guests:1:1, tariffs:1:1, tariffs:3:1 | guests:1:1, tariffs:1:1 |
| s20 | Can I book a phone booth in advance for a short call? | guests:2:1 | guests:2:1, booking:1:1 | guests:2:1 |
| s21 | Are guide dogs an exception to the pet policy? | guests:3:1 | guests:3:1 | guests:3:1 |
| s22 | Which days and times can I rent Comet for a training session? | events:1:1 | events:2:1, events:1:1, events:3:1 | events:2:1, events:1:1 |
| s23 | How far in advance must I apply for the event hall and what deposit confirms it? | events:2:1 | events:2:1, events:3:1, booking:1:1, cancellation:2:1 | events:2:1, events:3:1 |
| s24 | Do I lose my Comet deposit if I cancel only two days before the event? | events:3:1 | events:3:1, events:2:1, cancellation:2:1, cancellation:1:1 | events:3:1 |
| s25 | Do you accept cash or QR payments, and how do I get a receipt? | payments:1:1 | payments:1:1 | payments:1:1 |
| s26 | What does our company need to provide to get an invoice? | payments:2:1 | payments:2:1 | payments:2:1 |
| s27 | Can I combine the student discount with other promotions? | payments:3:1 | payments:3:1 | payments:3:1 |
| s28 | Are there steps between the cafe and meeting rooms, and is there an accessible toilet? | accessibility:1:1 | accessibility:1:1, guests:3:1 | accessibility:1:1 |
| s29 | What is the charge for losing a locker key? | accessibility:2:1 | accessibility:2:1 | accessibility:2:1 |
| s30 | How long do you keep lost items, and can you send them to me? | accessibility:3:1 | accessibility:3:1, accessibility:2:1 | accessibility:3:1 |
| m01 | When does Orbit close on weekdays, and how much is a Start visit? | hours:1:1, tariffs:1:1 | tariffs:1:1, hours:1:1, hours:3:1, tariffs:2:1 | hours:1:1, hours:3:1, tariffs:1:1 |
| m02 | How many people can Luna seat? How many people can Mars seat? | rooms:1:1, rooms:2:1 | rooms:2:1, rooms:1:1, rooms:3:1, cancellation:2:1 | rooms:1:1, rooms:2:1, rooms:3:1 |
| m03 | What does the Day plan cost, and where may I meet a free guest? | guests:1:1, tariffs:2:1 | guests:1:1, tariffs:2:1, payments:3:1, tariffs:1:1 | guests:1:1, tariffs:2:1 |
| m04 | How much does a lost locker key cost? What deposit is needed to rent a monitor? | accessibility:2:1, equipment:1:1 | equipment:1:1, accessibility:2:1 | equipment:1:1, accessibility:2:1 |
| m05 | What is the hourly price of Comet, and when can I cancel Comet for a full refund? | events:1:1, events:3:1 | events:3:1, events:1:1, cancellation:2:1, events:2:1 | events:3:1, events:1:1 |
| m06 | Can I pay by bank card, and what student discount is available? | payments:1:1, payments:3:1 | payments:3:1, payments:1:1 | payments:3:1, payments:1:1 |
| m07 | How far ahead can I reserve a desk? When must I cancel a desk for a full refund? | booking:1:1, cancellation:1:1 | cancellation:1:1, booking:1:1, booking:2:1, cancellation:2:1 | cancellation:1:1, booking:1:1 |
| m08 | How do I replace a lost QR pass, and where can I get the Wi-Fi password? | hours:2:1, equipment:3:1 | hours:2:1 | hours:2:1, equipment:3:1 |
| m09 | Are video calls permitted in the quiet zone? Where am I allowed to eat lunch? | guests:2:1, guests:3:1 | guests:2:1, guests:3:1 | guests:2:1, guests:3:1 |
| m10 | How much is color A4 printing, and how long are lost items kept? | equipment:2:1, accessibility:3:1 | equipment:2:1, accessibility:3:1 | equipment:2:1, accessibility:3:1 |
| m11 | How much is Mars per hour? What refund applies if I cancel a meeting room one hour ahead? | rooms:2:1, cancellation:2:1 | cancellation:2:1, rooms:2:1, rooms:3:1, rooms:1:1 | cancellation:2:1, rooms:2:1 |
| m12 | When do unused Sputnik visits expire, and what is the last entry time on Saturday? | tariffs:3:1, hours:3:1 | tariffs:3:1, hours:3:1, cancellation:1:1, guests:1:1 | hours:3:1, tariffs:3:1, cancellation:1:1 |
| n01 | What is the current weather in Paris? | — | — | — |
| n02 | Who painted the Mona Lisa? | — | — | — |
| n03 | Which bus stops closest to Orbit? | — | hours:1:1, hours:3:1, accessibility:1:1, payments:1:1 | hours:1:1, hours:3:1, accessibility:1:1, payments:1:1 |
| n04 | Is there an empty desk right now? | — | booking:2:1, booking:1:1 | booking:2:1, booking:1:1 |
| n05 | What is the administrator's mobile number? | — | — | — |
| n06 | What is the exact Wi-Fi password today? | — | equipment:3:1 | equipment:3:1 |
| n07 | Can you tell me the price of an Orbit monthly parking permit? | — | tariffs:3:1, tariffs:1:1, tariffs:2:1, hours:2:1 | tariffs:3:1, tariffs:1:1, tariffs:2:1, hours:2:1 |
| n08 | What is the next available slot for the Mars meeting room? | — | rooms:2:1, rooms:3:1, rooms:1:1, cancellation:2:1 | rooms:2:1, rooms:3:1 |
