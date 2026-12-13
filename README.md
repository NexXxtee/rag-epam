# Orbit — fully local RAG

An educational assistant for a **fictional** coworking space. Built with Python,
Qdrant Local, Ollama (EmbeddingGemma + Qwen), Streamlit, and a CLI. After installing
dependencies and downloading models, all requests run locally without API keys.
The interface, dataset, model instructions, and project documentation are in English.

## Module 4 | Advanced RAG

Use the [advanced-rag branch](https://github.com/NexXxtee/rag-epam/tree/advanced-rag)
for Module 4. The [main branch](https://github.com/NexXxtee/rag-epam/tree/main)
contains the original Module 3 submission. In an existing clone, run
`git fetch origin` followed by `git switch advanced-rag` before the quick start.

Read the [experiment report](ADVANCED_RAG.md) for the research question,
predefined metrics, baseline, rejected approaches and measured results.
The default **Focused** strategy searches separate question clauses and trims
weak matches from the combined context. Select **Original** in the sidebar
to replay the Module 3 policy with the same models. Disabling RAG bypasses
retrieval altogether.

On the [50-question holdout](reports/advanced/holdout.md) context precision
rose from 60.52% to 88.29%. On the [100-question replication](reports/advanced/replication.md)
it rose from 51.49% to 86.51%, with a 1.79 percentage point loss in evidence
recall. Both studies measure retrieved sources. See the report for uncertainty,
failure cases and the separate answer checks.

## Quick start (PowerShell)

Install Python 3.11–3.14, [uv](https://docs.astral.sh/uv/getting-started/installation/),
and [Ollama](https://ollama.com/download). Start the Ollama application.

```powershell
uv sync --locked
ollama pull embeddinggemma:300m
ollama pull qwen3.5:4b
uv run orbit doctor
uv run orbit ingest
uv run streamlit run app.py
```

Open <http://127.0.0.1:8501>. Downloading models may take some time on the first
run. Already installed models do not need to be downloaded again.

The CLI also works independently of Streamlit:

```powershell
uv run orbit compare "How much is black-and-white printing? Can I pay with cash?"
uv run orbit ask "How much does Sputnik cost, and can I freeze the package?"
uv run orbit search "Can I cancel a meeting room three hours ahead?"
uv run orbit ask "How much does Sputnik cost at Orbit coworking?" --no-rag
uv run orbit stats
uv run orbit evaluate --output reports/retrieval.json
uv run orbit evaluate --with-answers --output .local/current-answers.json
uv run orbit evaluate --with-answers --questions data/guest_regressions.jsonl --output .local/current-guests.json
uv run python -m orbit_rag.benchmark --split holdout --output .local/current-holdout
uv run python scripts/verify_benchmark.py
uv run pytest
uv run ruff check .
```

## Project artifacts

- [Module 4 experiment](ADVANCED_RAG.md) and [paired measurements](reports/advanced/holdout.md).
- [Module 3 project description and assignment mapping](PROJECT.md).
- [Dataset card](data/DATASET_CARD.md) and [source documents](data/sources).
- [Validation results](docs/VALIDATION.md) and [real model reports](reports/README.md).
- [Submission instructions](docs/SUBMISSION.md).

The [Module 4 code and reports](https://github.com/NexXxtee/rag-epam/tree/advanced-rag) are public.
The Module 3 demonstration video is linked in `PROJECT.md`. Follow the submission
instructions to upload the personal TXT file to the course platform. Video scripts, recording
guides, and recordings are kept locally and excluded from Git.

## Configuration

Environment variables are read at startup; `.env` is not loaded automatically.

| Variable | Default | Purpose |
|---|---|---|
| `ORBIT_OLLAMA_URL` | `http://127.0.0.1:11434` | Local Ollama URL |
| `ORBIT_EMBED_MODEL` | `embeddinggemma:300m` | Embedding model |
| `ORBIT_CHAT_MODEL` | `qwen3.5:4b` | Answer generation model |
| `ORBIT_RETRIEVAL_MODE` | `focused` | Use `baseline` for the original whole-query search |
| `ORBIT_TOP_K` | `4` | Candidates per search and maximum total context chunks, from 1 to 8 |
| `ORBIT_MIN_SCORE` | `0.40` | Minimum cosine similarity |
| `ORBIT_TIMEOUT` | `180` | Timeout per HTTP request, in seconds |
| `ORBIT_DATA_DIR` | Project `data/sources` | Source Markdown documents |
| `ORBIT_DB_PATH` | Project `.local/qdrant` | Persistent database directory |

To use another already installed generator:

```powershell
$env:ORBIT_CHAT_MODEL = "qwen2.5:7b-instruct"
uv run orbit ask "What student discount is available?"
```

Changing the generator does not require reindexing. Changing source documents or
the embedding model requires `uv run orbit ingest`. This command reuses an
unchanged index. `--rebuild` creates a new collection generation and switches
the active index only after all vectors have been saved successfully. Previous
generations remain on disk.

## Troubleshooting

- **Cannot connect to Ollama:** start the application or run `ollama serve` in a
  separate terminal. `ollama list` should show both models.
- **Missing model:** run the `ollama pull` command shown in the error.
- **Missing or stale index:** run `uv run orbit ingest`.
- **Old response language after updating:** restart the Streamlit server and clear
  the chat history so imported model instructions are reloaded.
- **Database busy:** wait for the current request or indexing operation. Qdrant
  Local allows one process per database directory. An idle UI does not hold the
  database open. Use Qdrant Server for multiple simultaneous processes.
- **Slow generation:** warm up the model, increase `ORBIT_TIMEOUT`, or select a
  smaller compatible model. A GPU helps but is not required.
- **No retrieved context:** inspect sources and scores with `orbit search`.
  The threshold is a heuristic, not a probability that an answer is correct.

The database, model weights, virtual environment, and logs are excluded from Git.
`uv.lock` pins Python dependencies. The index records the embedding model digest;
updated weights require reindexing. Ollama tags can change, so results may differ
on another machine or model revision.
