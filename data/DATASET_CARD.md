# Dataset card: Orbit Policies v2.0

**Type:** synthetic English knowledge base for a fictional coworking space.
**Created and translated:** November 30, 2026, with LLM assistance for this course project.
**Document versions:** 2.0, except cancellation 2.1; updated 2026-11-30, with
`language = "en"` in every source.
**Size:** 10 documents, 30 semantic sections, 20 evaluation questions, and four
additional guest-policy regression questions.
**Dataset text license:** CC0-1.0. Model and library licenses apply separately.

## Provenance and purpose

The content was created from scratch and is not copied from company documents.
It contains no real personal information, passwords, or payment credentials.
Prices, deadlines, and exceptions simulate a small policy handbook. The names
Luna, Mars, Comet, and Sputnik share a theme but have distinct rules, which makes
retrieval errors visible. These are not EPAM policies or a real commercial offer.

Version 2.0 translates the earlier Russian dataset into English. Document IDs,
section order, amounts, time limits, and exceptions are preserved. The structured
guest policy retains all conditions, including the cafe-only restriction.
Cancellation revision 2.1 lists refund intervals and their boundaries explicitly
without changing the original policy. Evaluation questions and regex checks
are translated; retrieval relevance labels
are unchanged. English results must be measured again rather than inferred from
previous-language reports.

## Contents

| ID | Topic | Example facts |
|---|---|---|
| hours | Opening hours and access | Saturday 10:00–18:00; last entry 30 minutes before closing |
| tariffs | Plans | Start 700 rubles; Day 1200; Sputnik 6400 for eight visits |
| rooms | Meeting rooms | Luna: four seats, 500/hour; Mars: eight seats, 900/hour |
| booking | Reservations | 14 days ahead; unpaid request held for 20 minutes |
| cancellation | Refunds | Desk: six-hour boundary; rooms: 12-hour and two-hour boundaries |
| equipment | Equipment and printing | Monitor 200/day, refundable deposit 1000 |
| guests | Guest visits and calls | Guest in cafe for 30 minutes; phone booth for 20 minutes |
| events | Events | Comet 2500/hour; advance-payment refund at least 72 hours ahead |
| payments | Payment and discounts | Student discount only on Day: 15%, price 1020 |
| accessibility | Facilities | Ramp, lockers until closing, lost property kept for 14 days |

## Annotations

Every document begins with TOML front matter between `+++` lines:

```toml
id = "rooms"
title = "Luna and Mars meeting rooms"
category = "rooms"
version = "2.0"
updated = "2026-11-30"
source = "synthetic"
license = "CC0-1.0"
language = "en"
```

Document IDs are unique and stable. Dates are ISO 8601 strings. Level-two headings
mark semantic sections. Chunk IDs follow `document_id:section_number:part_number`,
for example `rooms:2:1`. Reordering sections changes IDs; update the evaluation
`expected_chunks` if the document structure changes.

## Quality control and evaluation

- Validation requires metadata, unique IDs, valid dates, and nonempty sections.
  Tests check every evaluation question's source references.
- Prices, capacities, and deadlines are consistent across documents. Policies
  distinguish desk bookings, meeting rooms, and the event hall.
- Sixteen answerable questions include `expected_chunks` and `answer_patterns`.
- Four unanswerable questions cover outside knowledge, a private password,
  live room availability, and an unpublished exact street address.
- Q16 combines opening hours and the Day price from two documents.
- The four guest regressions separately check the cafe restriction, Sputnik
  eligibility, and paid access for guests working in the shared workspace.
- Retrieval metrics use sources after filtering: top-k = 4, cosine >= 0.40.
- This is an open development set, also used for tuning. It is not a held-out benchmark.
- Pattern checks can miss incorrect negation, contradictions, extra claims, or
  omitted conditions. Manual comparison with sources remains necessary.

Real materials would require separate review of usage rights, currency, and
personal information. They are not needed for this synthetic demonstration.

## Module 4 retrieval evaluation

The [Advanced RAG experiment](../ADVANCED_RAG.md) keeps the 30 source sections
unchanged. Files under [advanced](advanced) are evaluation inputs and never
enter the vector index. Each JSON line has an ID, question, answerability,
question kind and the IDs of the sections needed to answer it.

| File | Single | Compound | Unsupported | Role |
|---|---:|---:|---:|---|
| [development.jsonl](advanced/development.jsonl) | 0 | 8 | 0 | Extends the original 20 development requests |
| [holdout.jsonl](advanced/holdout.jsonl) | 30 | 12 | 8 | Initial confirmation after selecting the method |
| [replication.jsonl](advanced/replication.jsonl) | 60 | 24 | 16 | Additional test of the same frozen method |

The synthetic English questions reuse topics and policies. The holdout and
replication contain distinct question texts. A single-source label identifies
the section with the requested fact. A compound question needs two distinct
sections. An unsupported question has an empty list of evidence IDs.
