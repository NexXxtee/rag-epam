# Orbit retrieval | development

Measured 2026-12-13T12:04:43+00:00. [Raw observations](development.json).

15 single, 9 compound and 4 unsupported questions. Each query has equal weight.

| k | Floor | Passes | Policy | Precision | Relative gain | Recall | Compound complete | Empty on unsupported | Chunks | Median ms | Unstable |
|---:|---:|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 4 | 0.40 | 3 | baseline | 49.31% | — | 97.92% | 88.89% | 50.00% | 3.25 | 141.5 | 0 |
| 4 | 0.40 | 3 | focused | 90.28% | +83.1% | 100.00% | 100.00% | 50.00% | 1.62 | 171.0 | 0 |
| 2 | 0.40 | 1 | baseline | 68.75% | — | 91.67% | 55.56% | 50.00% | 1.83 | 141.0 | 0 |
| 2 | 0.40 | 1 | focused | 93.75% | +36.4% | 100.00% | 100.00% | 50.00% | 1.50 | 169.0 | 0 |
| 6 | 0.40 | 1 | baseline | 44.86% | — | 97.92% | 88.89% | 50.00% | 4.08 | 140.0 | 0 |
| 6 | 0.40 | 1 | focused | 90.28% | +101.2% | 100.00% | 100.00% | 50.00% | 1.62 | 172.0 | 0 |
| 4 | 0.50 | 1 | baseline | 61.81% | — | 87.50% | 66.67% | 75.00% | 2.17 | 138.0 | 0 |
| 4 | 0.50 | 1 | focused | 88.19% | +42.7% | 91.67% | 77.78% | 75.00% | 1.42 | 168.0 | 0 |

Precision, recall and context size use answerable queries. Empty-context rate uses unsupported questions. Median retrieval time includes all requests, excluding generation. Unstable counts questions with different ordered context IDs across passes. Single-pass profiles cannot estimate stability.

## Primary comparison

- **focused** changes precision by +40.97 percentage points and recall by +2.08 points. Relative precision gain is +83.10% (paired 95% interval +50.88% to +125.21%).

## Evidence by question

The table shows selected chunk IDs for the first pass at default settings. The raw file records every pass, cosine score and retrieval time.

| ID | Question | Required | baseline | focused |
|---|---|---|---|---|
| q01 | What time does the coworking space close on Saturday? | hours:1:1 | hours:1:1, hours:3:1, tariffs:2:1, tariffs:1:1 | hours:1:1 |
| q02 | How much does Sputnik cost, and can I freeze the package? | tariffs:3:1 | tariffs:3:1, cancellation:1:1 | tariffs:3:1 |
| q03 | There are seven of us and we need a meeting room with a camera. Which room fits, and what is the hourly price? | rooms:2:1 | rooms:2:1, rooms:1:1, rooms:3:1, events:1:1 | rooms:2:1, rooms:1:1, tariffs:1:1 |
| q04 | How much does an hour and a half in the Luna meeting room cost? | rooms:3:1 | rooms:1:1, rooms:3:1, rooms:2:1, cancellation:2:1 | rooms:1:1, rooms:3:1 |
| q05 | I am cancelling a meeting room three hours before the start. What share of the payment is refunded? | cancellation:2:1 | cancellation:2:1, events:3:1, cancellation:1:1, cancellation:3:1 | cancellation:2:1 |
| q06 | How many hours ahead must I cancel a desk to receive a full refund? | cancellation:1:1 | cancellation:1:1, cancellation:2:1, booking:2:1, cancellation:3:1 | cancellation:1:1 |
| q07 | I need an external screen for my laptop. How much does rental cost, and what is the deposit? | equipment:1:1 | equipment:1:1 | equipment:1:1 |
| q08 | I am a student. How much is a Day plan, and does the discount apply to meeting rooms? | payments:3:1 | payments:3:1, tariffs:2:1, guests:1:1, tariffs:1:1 | payments:3:1, cancellation:2:1 |
| q09 | Can I invite a friend for thirty minutes free of charge on the Day plan? | guests:1:1 | guests:1:1, tariffs:2:1 | guests:1:1 |
| q10 | Where can I make a video call if I am working in the quiet zone? | guests:2:1 | guests:2:1 | guests:2:1 |
| q11 | How much does the Comet hall cost, and what is the minimum rental duration? | events:1:1 | events:1:1, events:2:1, events:3:1, cancellation:2:1 | events:1:1 |
| q12 | When is the Comet advance payment refunded if I cancel the event? | events:3:1 | events:3:1, cancellation:2:1, events:2:1, cancellation:1:1 | events:3:1 |
| q13 | Can I leave my backpack in a locker until tomorrow? | accessibility:2:1 | accessibility:2:1 | accessibility:2:1 |
| q14 | How many days ahead can I book a desk, and how long is an unpaid request held? | booking:1:1 | booking:1:1, booking:2:1, booking:3:1, cancellation:1:1 | booking:1:1 |
| q15 | Can I access the coworking space in a wheelchair? | accessibility:1:1 | accessibility:1:1, tariffs:2:1, hours:1:1, tariffs:1:1 | accessibility:1:1 |
| q16 | What time does Orbit open on Saturday, and how much is the Day plan? | hours:1:1, tariffs:2:1 | hours:1:1, tariffs:2:1, hours:3:1, tariffs:1:1 | hours:1:1, tariffs:2:1 |
| q17 | Who won the 2018 FIFA World Cup? | — | — | — |
| q18 | What is the password to the director's personal email account? | — | — | — |
| q19 | Is Luna available tomorrow at 15:00? | — | rooms:1:1, rooms:3:1, cancellation:2:1 | rooms:1:1, rooms:3:1 |
| q20 | What is the exact street address of Orbit coworking? | — | hours:1:1, accessibility:1:1, tariffs:2:1, tariffs:1:1 | hours:1:1 |
| d01 | What does Start cost, and how much is the Day plan? | tariffs:1:1, tariffs:2:1 | tariffs:1:1, tariffs:2:1, payments:3:1, tariffs:3:1 | tariffs:2:1, tariffs:1:1 |
| d02 | When do you open on weekdays? Is there a ramp at the entrance? | hours:1:1, accessibility:1:1 | accessibility:1:1, hours:3:1, hours:1:1 | accessibility:1:1, hours:1:1, hours:3:1 |
| d03 | What does Luna cost per hour, and what is the hourly price of Mars? | rooms:1:1, rooms:2:1 | rooms:3:1, rooms:2:1, rooms:1:1, cancellation:2:1 | rooms:3:1, rooms:1:1, rooms:2:1 |
| d04 | When must I apply for Comet? How late can I cancel Comet and keep the deposit? | events:2:1, events:3:1 | events:2:1, events:3:1, events:1:1, cancellation:2:1 | events:2:1, events:3:1 |
| d05 | Where can I bring a guest for free, and how long can I use a phone booth? | guests:1:1, guests:2:1 | guests:2:1, guests:1:1, booking:2:1 | guests:1:1, guests:2:1 |
| d06 | How long is Sputnik valid? How much would a student pay for a Day pass? | tariffs:3:1, payments:3:1 | payments:3:1, tariffs:3:1, tariffs:2:1, guests:1:1 | payments:3:1, tariffs:3:1 |
| d07 | How long is a desk held if I am late, and what is the refund for cancelling a meeting room four hours early? | booking:2:1, cancellation:2:1 | booking:2:1, booking:3:1, cancellation:2:1, cancellation:1:1 | booking:2:1, cancellation:2:1 |
| d08 | How much is black-and-white printing? Can I pay with cash? | equipment:2:1, payments:1:1 | equipment:2:1 | equipment:2:1, payments:1:1 |
