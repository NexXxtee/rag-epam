# Real model evaluation reports

See [Advanced RAG](../ADVANCED_RAG.md) for the current focused retrieval system.
The [holdout](advanced/holdout.md) and [replication](advanced/replication.md)
compare its context with the original system. [Answers](advanced/answers.json)
and [guest checks](advanced/guests.json) contain focused Qwen responses.
Run `uv run python scripts/verify_benchmark.py` to check all four measurement
reports against their saved observations without starting Ollama.

## Module 3 archive

These reports come from actual requests to local Ollama and persistent Qdrant.
`end_to_end.json` records the original English evaluation of the
20-question development set. `guest_regressions.json` separately covers four
guest-policy cases, including the cafe-only restriction. `english_initial.json`
preserves the first English run, where Q05 misapplied the cancellation interval.

Each report records settings, model digests, dataset hash, system-prompt hash,
question-set hash, complete retrieved sources, similarity scores, raw answers,
warnings, and per-question latency. See [validation notes](../docs/VALIDATION.md).

Retrieval metrics use the 16 answerable questions. The four unanswerable cases
are scored separately. Answer patterns only check selected words or numbers.
Reviewers should also check claims against the handbook. These questions were
used during development.

To reproduce the original reports, run the following in PowerShell.

```powershell
$env:ORBIT_RETRIEVAL_MODE = "baseline"
uv run orbit ingest
uv run orbit evaluate --with-answers --output reports/end_to_end.json
uv run orbit evaluate --with-answers --questions data/guest_regressions.jsonl --output reports/guest_regressions.json
Remove-Item Env:ORBIT_RETRIEVAL_MODE
```

Previous Russian evaluation reports are not current English evidence. They were
archived unchanged under the ignored local directory
`.local/reports-before-english-20261130/` and remain available in Git history.
Raw model outputs were not translated or relabeled as new executions.
