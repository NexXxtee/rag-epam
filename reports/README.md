# Real model evaluation reports

These reports come from actual requests to local Ollama and persistent Qdrant,
not unit-test mocks. `end_to_end.json` is the current English evaluation of the
20-question development set. `guest_regressions.json` separately covers four
guest-policy cases, including the cafe-only restriction. `english_initial.json`
preserves the first English run, where Q05 misapplied the cancellation interval;
it is historical evidence, not the current result.

Each report records settings, model digests, dataset hash, system-prompt hash,
question-set hash, complete retrieved sources, similarity scores, raw answers,
warnings, and per-question latency. See [validation notes](../docs/VALIDATION.md).

Retrieval metrics use the 16 answerable questions. The four unanswerable cases
are scored separately. Answer patterns only check selected words or numbers;
they do not prove that every statement is correct. This is a development set,
not independent evidence of generalization.

Reproduce the current reports:

```powershell
uv run orbit ingest
uv run orbit evaluate --with-answers --output reports/end_to_end.json
uv run orbit evaluate --with-answers --questions data/guest_regressions.jsonl --output reports/guest_regressions.json
```

Previous Russian evaluation reports are not current English evidence. They were
archived unchanged under the ignored local directory
`.local/reports-before-english-20261130/` and remain available in Git history.
Raw model outputs were not translated or relabeled as new executions.
