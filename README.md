# Orbit — fully local RAG

An educational assistant for a **fictional** coworking space. Built with Python,
Qdrant Local, Ollama (EmbeddingGemma + Qwen), Streamlit, and a CLI. After installing
dependencies and downloading models, all requests run locally without API keys.
The interface, dataset, model instructions, and project documentation are in English.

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
uv run orbit ask "How much does Sputnik cost, and can I freeze the package?"
uv run orbit search "Can I cancel a meeting room three hours ahead?"
uv run orbit ask "How much does Sputnik cost at Orbit coworking?" --no-rag
uv run orbit stats
uv run orbit evaluate --output reports/retrieval.json
uv run orbit evaluate --with-answers --output reports/end_to_end.json
uv run orbit evaluate --with-answers --questions data/guest_regressions.jsonl --output reports/guest_regressions.json
uv run pytest
uv run ruff check .
```

## Project artifacts

- [Project description and assignment mapping](PROJECT.md).
- [Dataset card](data/DATASET_CARD.md) and [source documents](data/sources).
- [Validation results](docs/VALIDATION.md) and [real model reports](reports/README.md).
- [Submission instructions](docs/SUBMISSION.md).

The code is published in the [public repository](https://github.com/NexXxtee/rag-epam).
The demonstration video is linked in `PROJECT.md`. Follow the submission
instructions to upload the personal TXT file to the course platform. Video scripts, recording
guides, and recordings are kept locally and excluded from Git.

## Configuration

Environment variables are read at startup; `.env` is not loaded automatically.

| Variable | Default | Purpose |
|---|---|---|
| `ORBIT_OLLAMA_URL` | `http://127.0.0.1:11434` | Local Ollama URL |
| `ORBIT_EMBED_MODEL` | `embeddinggemma:300m` | Embedding model |
| `ORBIT_CHAT_MODEL` | `qwen3.5:4b` | Answer generation model |
| `ORBIT_TOP_K` | `4` | Candidate count, from 1 to 8 |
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
