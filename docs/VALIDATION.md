# Validation results — November 30, 2026

This is the historical Module 3 validation record. Use
[Advanced RAG](../ADVANCED_RAG.md) for the current results.

Checked on Windows with Python 3.12.13, local Ollama, and persistent Qdrant.
Pinned dependencies include qdrant-client 1.20.0, httpx 0.29.0, and Streamlit 1.67.0.
Model evaluations below use real HTTP requests; unit tests with mocks are listed
separately. These results apply to the English dataset and English instructions.

## Configuration

- Embeddings: `embeddinggemma:300m`, 768 dimensions.
- Generator: `qwen3.5:4b`, temperature 0, seed 42, context 8192.
- Qdrant: 10 source documents, 30 vectors, cosine similarity.
- Retrieval: top-k 4, minimum score 0.40.
- Embedding digest: `85462619ee721b466c5927d109d4cb765861907d5417b9109caebc4e614679f1`.
- Generator digest: `2a654d98e6fba55d452b7043684e9b57a947e393bbffa62485a7aac05ee4eefd`.
- Document versions: 2.0; cancellation document 2.1.

## Current English evaluation

Source: [full report](../reports/end_to_end.json). These metrics refer to a small,
open development set of 20 questions, not a held-out benchmark.

| Check | Observed result |
|---|---|
| Hit@4 on 16 answerable questions | 16/16, 100% |
| Mean Recall@4 | 100%, including both required chunks for Q16 |
| MRR@4 | 0.9688 |
| Empty context for unanswerable questions | 2/4, 50% |
| Refusal for unanswerable questions | 4/4, 100% |
| Full refusal for answerable questions | 0/16 |
| All annotated answer patterns matched | 16/16, 100% |
| Average latency over this run | 1.12 seconds; not a universal performance estimate |

Q19 (live room availability) and Q20 (exact street address) retrieve related
text, but it does not contain the requested answer. The model refuses. This
illustrates why similarity filtering alone cannot determine answerability.

The four separate [guest regressions](../reports/guest_regressions.json) all
retrieve the expected source and pass their annotated checks, including the
cafe restriction: 4/4. Their MRR@4 is 0.875 and mean Recall@4 is 1.0. These
questions are not included in the main set's metrics.

## Translation and regression handling

All ten policies were translated to English, preserving IDs, section order,
prices, time limits, exceptions, and the structured cafe-only guest rule.
Metadata declares English and new document versions. The 20 evaluation questions
and four guest variants were translated with the same relevance labels. Answer
patterns were translated before running the English evaluation.

The first English run is preserved in [english_initial.json](../reports/english_initial.json).
It retrieved every required source but passed 15/16 answer-pattern checks: Q05
incorrectly treated a cancellation three hours ahead as less than two hours,
returning no refund even though the source explicitly required 50%.

Cancellation revision 2.1 lists the three intervals separately, including the
exact two-hour and twelve-hour boundaries and the existing three-hour example.
The policy itself is unchanged. The English system prompt was also clarified
to request only relevant information. All 24 questions were rerun with these
changes; Q05 now returns 50%. No question, relevance label, or answer check was
changed after inspecting those results.

Prior Russian raw reports were archived unchanged in the ignored local folder
`.local/reports-before-english-20261130/` and remain in Git history. They are not
presented as evidence for the English version. Current reports were generated
again rather than translated.

## Manual review and remaining limitations

All current answers were read alongside their retrieved sources. The annotated
facts and expected refusals pass, but the model still adds imperfect statements:

- Q02 adds unrequested cancellation details, and Q03 adds an unhelpful comparison
  with Comet and an unsupported caveat about partial-booking pricing.
- Q09 preserves the cafe, duration, frequency, and registration conditions, but
  its final sentence cites the Day-plan chunk for a guest-payment rule that is
  actually stated in the guest-policy chunk.
- Q10 infers that the phone booths are outside the quiet zone; their exact
  location is not explicitly specified in the source.
- Q14 adds an incorrect claim that unpaid meeting-room holds are unspecified,
  although the booking source covers both desks and meeting rooms.
- Q15 turns optional advance notification into a recommendation.
- Guest02 lists the required guest conditions correctly, then adds an unsolicited
  "Missing Information" section with misleading statements about the supplied
  policies. Its pattern pass does not validate that extra paragraph.

Therefore, 100% pattern matching is not 100% factual accuracy. Citation validation
only checks that source numbers exist. Keep the actual source text visible and
review generated statements, especially when adapting this demo beyond its
small educational dataset.

## Code, database, and interface

- **23 tests passed:** dataset annotations, chunk coverage, overlapping-window
  progress, HTTP contracts, invalid embeddings, generation truncation, atomic
  index publication, real Qdrant persistence, dimension checks, citation handling,
  no-context refusal, and Streamlit AppTest.
- Ruff lint and formatting checks pass.
- A rebuilt English index contains 30 vectors of 768 dimensions. Model and data
  fingerprints are recorded in the manifest and reports.
- The local Streamlit server was restarted to reload imported prompt modules;
  a hot UI refresh alone had retained the previous language in memory.
- In the actual browser, the UI, guest answer, Sputnik answer, sources, no-RAG
  response, and out-of-scope refusal were all verified in English after restart.
- The guest example explicitly included the cafe restriction. Sputnik correctly
  reported 6400 rubles and no freezing, with the full package terms in its source.
- Without RAG, the same model produced an unrelated answer about other meanings
  of Sputnik; it had no coworking sources. This is an observed example, not a
  guarantee of the exact baseline behavior on every run.
- The browser was left with RAG enabled and the demonstration chat cleared.

The managed sandbox required access to local sockets for AppTest and Ollama.
Validation used the project's existing virtual environment directly. A default
uv cache path was not writable inside the sandbox; this did not affect the
application or the checks run from the virtual environment.

To reproduce:

```powershell
$env:ORBIT_RETRIEVAL_MODE = "baseline"
uv run orbit ingest
uv run orbit evaluate --with-answers --output reports/end_to_end.json
uv run orbit evaluate --with-answers --questions data/guest_regressions.jsonl --output reports/guest_regressions.json
uv run pytest -q
uv run ruff check .
uv run ruff format --check .
Remove-Item Env:ORBIT_RETRIEVAL_MODE
```

## Not tested or not completed

Load, other machines, other model revisions, and a private unseen question set
have not been evaluated. The code is published in the
[public repository](https://github.com/NexXxtee/rag-epam). The owner has supplied
the video link in `PROJECT.md`; submission to the course platform remains. See
[submission instructions](SUBMISSION.md). Video preparation files and recordings
are intentionally kept local and excluded from Git.
