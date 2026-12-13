# Orbit retrieval | replication

Measured 2026-12-13T12:09:56+00:00. [Raw observations](replication.json).

60 single, 24 compound and 16 unsupported questions. Each query has equal weight.

| k | Floor | Passes | Policy | Precision | Relative gain | Recall | Compound complete | Empty on unsupported | Chunks | Median ms | Unstable |
|---:|---:|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 4 | 0.40 | 3 | baseline | 51.49% | — | 95.24% | 83.33% | 68.75% | 2.93 | 151.0 | 0 |
| 4 | 0.40 | 3 | focused | 86.51% | +68.0% | 93.45% | 79.17% | 68.75% | 1.51 | 154.0 | 0 |

Precision, recall and context size use answerable queries. Empty-context rate uses unsupported questions. Median retrieval time includes all requests, excluding generation. Unstable counts questions with different ordered context IDs across passes. Single-pass profiles cannot estimate stability.

## Primary comparison

- **focused** changes precision by +35.02 percentage points and recall by -1.79 points. Relative precision gain is +68.02% (paired 95% interval +49.39% to +90.34%).

## Evidence by question

The table shows selected chunk IDs for the first pass at default settings. The raw file records every pass, cosine score and retrieval time.

| ID | Question | Required | baseline | focused |
|---|---|---|---|---|
| r001 | When does Orbit open on a regular Monday? | hours:1:1 | hours:1:1, hours:3:1, tariffs:2:1, hours:2:1 | hours:1:1 |
| r002 | Is there a 24-hour access option with any coworking plan? | hours:1:1 | hours:1:1, tariffs:1:1, tariffs:2:1, accessibility:1:1 | hours:1:1, tariffs:1:1, tariffs:2:1 |
| r003 | Can my teammate use my personal QR access pass for a day? | hours:2:1 | hours:2:1, tariffs:2:1 | hours:2:1 |
| r004 | Is there a fee if reception has to replace my QR code? | hours:2:1 | hours:2:1 | hours:2:1 |
| r005 | What is the last admission time on a Saturday? | hours:3:1 | hours:3:1 | hours:3:1 |
| r006 | Can I stay past closing to use the rest of my prepaid hours? | hours:3:1 | hours:3:1 | hours:3:1 |
| r007 | What does a four-hour Start visit cost at Orbit? | tariffs:1:1 | tariffs:1:1, tariffs:3:1, tariffs:2:1, hours:2:1 | tariffs:1:1 |
| r008 | Does a basic Start visit include drinking water and wireless internet? | tariffs:1:1 | tariffs:1:1, guests:1:1 | tariffs:1:1 |
| r009 | Can I get tea and coffee with the Day plan? | tariffs:2:1 | tariffs:2:1 | tariffs:2:1 |
| r010 | When does a Day pass expire if I check in at noon? | tariffs:2:1 | tariffs:2:1 | tariffs:2:1 |
| r011 | How many visits are included in the Sputnik bundle? | tariffs:3:1 | tariffs:3:1, guests:1:1, cancellation:1:1, tariffs:1:1 | tariffs:3:1 |
| r012 | Will a two-hour stay use up a whole Sputnik visit? | tariffs:3:1 | tariffs:3:1, cancellation:1:1, booking:2:1, guests:1:1 | tariffs:3:1, cancellation:1:1, booking:2:1, guests:1:1 |
| r013 | How many power sockets are in the Luna room? | rooms:1:1 | rooms:1:1, rooms:2:1, rooms:3:1, cancellation:2:1 | rooms:1:1 |
| r014 | Do participants need a second day ticket just to attend my Luna meeting? | rooms:1:1 | rooms:1:1, rooms:3:1, cancellation:2:1, rooms:2:1 | rooms:1:1, rooms:3:1 |
| r015 | Which camera is provided in the Mars meeting room? | rooms:2:1 | rooms:2:1, rooms:1:1, rooms:3:1, cancellation:2:1 | rooms:2:1 |
| r016 | Does paying for Mars give attendees a desk outside the room? | rooms:2:1 | rooms:2:1, rooms:1:1, rooms:3:1, cancellation:2:1 | rooms:2:1 |
| r017 | How much would a ninety-minute meeting in Mars cost? | rooms:3:1 | rooms:2:1, rooms:3:1, rooms:1:1, cancellation:2:1 | rooms:2:1, rooms:3:1 |
| r018 | After booking a room for an hour, can I extend it by thirty minutes? | rooms:3:1 | booking:3:1, rooms:3:1, booking:2:1, cancellation:2:1 | booking:3:1 |
| r019 | How do I confirm a desk reservation after submitting a request? | booking:1:1 | booking:1:1, booking:2:1, cancellation:1:1, booking:3:1 | booking:1:1 |
| r020 | Can I arrange a meeting room through reception instead of using the portal? | booking:1:1 | booking:1:1, booking:3:1 | booking:1:1, booking:3:1 |
| r021 | Will I lose a Sputnik visit if I miss my desk reservation without notice? | booking:2:1 | cancellation:1:1, booking:2:1, tariffs:3:1, booking:1:1 | cancellation:1:1, booking:2:1 |
| r022 | What happens to the price of a single visit after a desk no-show? | booking:2:1 | booking:2:1, cancellation:1:1, booking:3:1, accessibility:2:1 | booking:2:1 |
| r023 | We arrived late for our meeting room. Can we get a lower price? | booking:3:1 | booking:3:1, booking:2:1, cancellation:2:1, rooms:3:1 | booking:3:1 |
| r024 | Under what conditions can a late group extend its room booking? | booking:3:1 | booking:3:1, booking:2:1, booking:1:1 | booking:3:1 |
| r025 | Can I get a refund for cancelling my desk five hours in advance? | cancellation:1:1 | cancellation:1:1, booking:2:1, cancellation:2:1, cancellation:3:1 | cancellation:1:1 |
| r026 | Will my package expiry date change when a cancelled desk visit is credited back? | cancellation:1:1 | cancellation:1:1, booking:2:1, booking:3:1 | cancellation:1:1 |
| r027 | Is the full meeting room price refunded if I cancel twelve hours in advance? | cancellation:2:1 | cancellation:2:1, events:3:1, cancellation:1:1, booking:3:1 | cancellation:2:1 |
| r028 | What happens if I cancel my Luna reservation ninety minutes before the meeting? | cancellation:2:1 | cancellation:2:1, rooms:3:1, rooms:1:1, cancellation:1:1 | cancellation:2:1 |
| r029 | How do I request a cancellation and what booking details should I have ready? | cancellation:3:1 | cancellation:3:1, cancellation:1:1, booking:1:1, cancellation:2:1 | cancellation:3:1, cancellation:1:1, booking:1:1 |
| r030 | Can I get a cash refund after paying for a reservation by card? | cancellation:3:1 | cancellation:3:1, cancellation:1:1, cancellation:2:1 | cancellation:3:1 |
| r031 | Is an HDMI cable supplied with a rental monitor? | equipment:1:1 | equipment:1:1 | equipment:1:1 |
| r032 | Can I rent a laptop at Orbit for the day? | equipment:1:1 | equipment:1:1, tariffs:2:1, hours:1:1, tariffs:1:1 | equipment:1:1 |
| r033 | Can the front desk print a photo or an A3 document? | equipment:2:1 | equipment:2:1 | equipment:2:1 |
| r034 | What is the fee for printing one side of A4 in black and white? | equipment:2:1 | equipment:2:1 | equipment:2:1 |
| r035 | What is the name of the wireless network for paying visitors? | equipment:3:1 | equipment:3:1, guests:1:1 | equipment:3:1, guests:1:1 |
| r036 | Who should I contact if my Wi-Fi connection fails? | equipment:3:1 | equipment:3:1 | equipment:3:1 |
| r037 | How often may I have a free guest meeting if I use Sputnik? | guests:1:1 | guests:1:1, tariffs:3:1, cancellation:1:1, booking:2:1 | guests:1:1 |
| r038 | Can my friend stay for a free meeting for an hour in the cafe? | guests:1:1 | guests:1:1, booking:2:1, guests:3:1, booking:3:1 | guests:1:1 |
| r039 | How many booths are available for private phone conversations? | guests:2:1 | guests:2:1 | guests:2:1 |
| r040 | Is there a charge for using a phone booth for fifteen minutes? | guests:2:1 | guests:2:1 | guests:2:1 |
| r041 | Can I bring a closed bottle of water to my workstation? | guests:3:1 | guests:3:1 | guests:3:1 |
| r042 | Are electronic cigarettes allowed inside the coworking space? | guests:3:1 | guests:3:1, tariffs:2:1, hours:1:1, tariffs:1:1 | guests:3:1 |
| r043 | How many participants can the Comet training hall accommodate? | events:1:1 | events:1:1, events:2:1, events:3:1 | events:1:1 |
| r044 | Does hiring Comet include workstations outside the hall? | events:1:1 | events:1:1, events:2:1, events:3:1 | events:1:1 |
| r045 | Which details should accompany a request to rent Comet? | events:2:1 | events:2:1, events:1:1, events:3:1 | events:2:1 |
| r046 | When do I have to pay the remaining balance for a training event? | events:2:1 | events:3:1 | events:3:1 |
| r047 | Can I recover my advance payment by cancelling Comet exactly 72 hours in advance? | events:3:1 | events:3:1, cancellation:2:1, events:2:1, cancellation:1:1 | events:3:1 |
| r048 | Do ordinary meeting room cancellation terms apply to the Comet event hall? | events:3:1 | events:3:1, events:1:1, cancellation:2:1, events:2:1 | events:3:1 |
| r049 | Can Orbit accept payment in cryptocurrency? | payments:1:1 | payments:1:1, hours:1:1, tariffs:2:1, tariffs:3:1 | payments:1:1 |
| r050 | How is the payment receipt delivered to a visitor? | payments:1:1 | payments:2:1 | payments:2:1 |
| r051 | How soon will a business client receive a service acceptance certificate? | payments:2:1 | payments:2:1 | payments:2:1 |
| r052 | Can our company pay later under a deferred-payment contract? | payments:2:1 | payments:2:1 | payments:2:1 |
| r053 | Which proof of student status do I need for the reduced Day rate? | payments:3:1 | payments:3:1 | payments:3:1 |
| r054 | Can students get a discount on Sputnik or equipment rental? | payments:3:1 | payments:3:1, tariffs:3:1, equipment:1:1, events:2:1 | payments:3:1 |
| r055 | Is an accessible restroom available on the premises? | accessibility:1:1 | accessibility:1:1 | accessibility:1:1 |
| r056 | What floor is the Orbit coworking space on? | accessibility:1:1 | accessibility:1:1, hours:1:1, tariffs:2:1, tariffs:1:1 | accessibility:1:1, hours:1:1, tariffs:2:1 |
| r057 | Do visitors have to pay for a locker during a paid visit? | accessibility:2:1 | accessibility:2:1, guests:1:1, booking:2:1 | accessibility:2:1 |
| r058 | Who takes the locker key when I leave? | accessibility:2:1 | accessibility:2:1 | accessibility:2:1 |
| r059 | How do I prove that a found item belongs to me? | accessibility:3:1 | accessibility:3:1 | accessibility:3:1 |
| r060 | Can Orbit deliver my forgotten belongings to my home? | accessibility:3:1 | hours:2:1, accessibility:3:1 | hours:2:1, accessibility:3:1 |
| r061 | What time does Orbit close on weekdays, and what is the last weekday entry time? | hours:1:1, hours:3:1 | hours:3:1, hours:1:1, tariffs:2:1, hours:2:1 | hours:3:1 |
| r062 | How much is the Start plan? How many day visits do I get with Sputnik? | tariffs:1:1, tariffs:3:1 | tariffs:3:1, tariffs:1:1, guests:1:1, payments:3:1 | tariffs:3:1, tariffs:1:1 |
| r063 | How much is a rental monitor per day, and what does color printing cost per side? | equipment:1:1, equipment:2:1 | equipment:1:1, equipment:2:1 | equipment:1:1, equipment:2:1 |
| r064 | How long does a company invoice take? Which payment methods does Orbit accept? | payments:2:1, payments:1:1 | payments:1:1, payments:2:1, hours:3:1, tariffs:1:1 | payments:1:1, payments:2:1 |
| r065 | What refund do I get for cancelling a room five hours ahead, and how fast is the money returned? | cancellation:2:1, cancellation:3:1 | cancellation:3:1, cancellation:1:1, cancellation:2:1, events:3:1 | cancellation:3:1 |
| r066 | How long can I use a phone booth for free? Does the Mars room have a video camera? | guests:2:1, rooms:2:1 | rooms:2:1, rooms:3:1, guests:2:1, rooms:1:1 | rooms:2:1, rooms:1:1, rooms:3:1, guests:2:1 |
| r067 | Does the Day plan include coffee, and when does Orbit open on weekdays? | tariffs:2:1, hours:1:1 | tariffs:2:1, hours:1:1, tariffs:1:1, hours:3:1 | hours:1:1, tariffs:2:1 |
| r068 | Does the entrance have a ramp? Can I bring my guide dog inside? | accessibility:1:1, guests:3:1 | accessibility:1:1, guests:3:1 | accessibility:1:1, guests:3:1 |
| r069 | How many people fit in Comet, and what advance payment confirms an event? | events:1:1, events:2:1 | events:2:1, events:3:1, events:1:1 | events:2:1, events:3:1, events:1:1 |
| r070 | How long is an unpaid desk request held? How late can I arrive for a paid desk? | booking:1:1, booking:2:1 | booking:2:1, booking:1:1, booking:3:1, cancellation:1:1 | booking:2:1 |
| r071 | How many people fit in Luna, and what is the minimum meeting room duration? | rooms:1:1, rooms:3:1 | rooms:1:1, rooms:3:1, rooms:2:1, cancellation:2:1 | rooms:1:1, rooms:3:1 |
| r072 | Can a student use a discount on Sputnik? How long does the Sputnik package last? | payments:3:1, tariffs:3:1 | payments:3:1, tariffs:3:1, cancellation:1:1 | payments:3:1, tariffs:3:1 |
| r073 | What happens if I lose my locker key, and how do I claim lost property? | accessibility:2:1, accessibility:3:1 | accessibility:2:1, accessibility:3:1 | accessibility:2:1, accessibility:3:1 |
| r074 | Does my meeting room booking move if I arrive late? How much is the Mars room per hour? | booking:3:1, rooms:2:1 | rooms:3:1, rooms:2:1, cancellation:2:1, booking:3:1 | booking:3:1, rooms:2:1, rooms:3:1 |
| r075 | Can a visitor on Start invite a guest for free, and which plan has a student discount? | guests:1:1, payments:3:1 | guests:1:1, payments:3:1, tariffs:1:1 | guests:1:1, payments:3:1 |
| r076 | What should I bring on my first visit? How can I book a desk before I arrive? | hours:2:1, booking:1:1 | booking:1:1, booking:2:1, hours:2:1, cancellation:1:1 | booking:1:1, hours:2:1 |
| r077 | How do I get online with the guest Wi-Fi, and can I re-enter on my Day pass? | equipment:3:1, tariffs:2:1 | equipment:3:1, guests:1:1 | equipment:3:1, guests:1:1, hours:2:1 |
| r078 | What is the desk cancellation deadline for a full refund? What happens if I miss my desk booking without notice? | cancellation:1:1, booking:2:1 | cancellation:1:1, booking:2:1, booking:1:1, cancellation:2:1 | cancellation:1:1, booking:2:1 |
| r079 | Can I work at Orbit on Sundays, and where can I take calls in the quiet zone? | hours:1:1, guests:2:1 | hours:1:1, hours:3:1, accessibility:1:1, guests:2:1 | hours:1:1, guests:2:1 |
| r080 | When can I cancel Comet and recover my deposit? Do you take cash payments? | events:3:1, payments:1:1 | events:3:1, events:2:1, cancellation:2:1 | events:3:1, payments:1:1 |
| r081 | What display does Luna provide, and how much is the deposit on a rental monitor? | rooms:1:1, equipment:1:1 | equipment:1:1, rooms:1:1, rooms:3:1, rooms:2:1 | equipment:1:1, rooms:1:1 |
| r082 | How many hours are included in Start? Is a locker included for paying visitors? | tariffs:1:1, accessibility:2:1 | tariffs:1:1, accessibility:2:1, guests:1:1, tariffs:3:1 | accessibility:2:1, tariffs:1:1 |
| r083 | Where can I eat at Orbit, and what does a page of color A4 printing cost? | guests:3:1, equipment:2:1 | equipment:2:1, tariffs:2:1, tariffs:1:1, hours:1:1 | equipment:2:1, hours:1:1, tariffs:2:1, tariffs:1:1 |
| r084 | When is the last Saturday admission? What refund applies if I cancel Mars 24 hours in advance? | hours:3:1, cancellation:2:1 | cancellation:2:1, events:3:1, cancellation:1:1 | cancellation:2:1, hours:3:1 |
| r085 | Which restaurants near Orbit serve breakfast? | — | hours:1:1, hours:3:1 | hours:1:1, hours:3:1 |
| r086 | What is the exact street number of the entrance? | — | — | — |
| r087 | How many monitors are available at reception this minute? | — | equipment:1:1 | equipment:1:1 |
| r088 | Is the Comet hall already booked for next Saturday? | — | events:1:1, events:3:1, events:2:1 | events:1:1 |
| r089 | Who is the chief executive of Orbit? | — | hours:1:1 | hours:1:1 |
| r090 | How much is a long-term private office lease? | — | — | — |
| r091 | What is the current exchange rate for rubles? | — | — | — |
| r092 | Is a particular blue umbrella in lost property right now? | — | — | — |
| r093 | Who holds the marathon world record? | — | — | — |
| r094 | What is the exact download speed of the Wi-Fi right now? | — | — | — |
| r095 | Does the building have a rooftop terrace? | — | — | — |
| r096 | Which employee is covering reception tomorrow morning? | — | — | — |
| r097 | When will the next version of Python be released? | — | — | — |
| r098 | Where is the nearest public charging station for electric cars? | — | — | — |
| r099 | How many people are in the quiet zone at this moment? | — | guests:2:1 | guests:2:1 |
| r100 | What is the name of the cafe manager? | — | — | — |
