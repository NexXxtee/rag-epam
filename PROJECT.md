# Orbit RAG: a coworking knowledge assistant

Repository: [NexXxtee/rag-epam](https://github.com/NexXxtee/rag-epam), public.

This document describes the original Module 3 system. The current application
defaults to [Module 4 focused retrieval](ADVANCED_RAG.md). Choose **Original**
in Streamlit or set `ORBIT_RETRIEVAL_MODE=baseline` to reproduce Module 3.

## Idea

A local application answers questions about a fictional coworking space: prices,
meeting room cancellations, guest visits, calls, equipment, and accessibility.
A small annotated document collection is the source of truth. The LLM receives
retrieved chunks alongside the question and cites their numbers in its answer.
Users can disable RAG to compare the same model without those documents.

The goal is to demonstrate a complete RAG workflow, not to operate a real booking
service. Names, prices, and policies are synthetic; they do not describe EPAM or
an existing organization. Distinctive plan names and specific conditions help
show where the model obtained its information. All active project content and
model responses use English.

## Concepts and architecture

```mermaid
flowchart LR
    D["10 Markdown documents"] --> C["30 section-based chunks"]
    C --> E["EmbeddingGemma in Ollama"]
    E --> V["Qdrant Local: vectors and metadata"]
    U["Question in Streamlit / CLI"] --> Q["Query embedding"]
    Q --> S["Cosine search, top-k, threshold"]
    V --> S
    S --> P["Question and retrieved chunks"]
    P --> L["Qwen in local Ollama"]
    L --> A["Answer with source numbers"]
    S --> N["No context: explicit refusal"]
```

- **Retrieval:** real neural embeddings and cosine vector search. There is no
  full-text search or hashing used as a substitute for embeddings.
- **Augmentation:** the original question and selected chunks, including their
  titles, versions, and source paths, are combined in one model request.
- **Generation:** a local LLM writes an answer using that context.
- **Grounding:** a system instruction restricts the answer to sources. Without
  relevant context, the generator is not called. Invalid source numbers or a
  substantive answer without citations trigger a refusal. This checks citation
  format, not the truth of every statement.

## Dataset

`data/sources/` contains ten English Markdown files, each with three semantic
sections. Topics cover access, plans, rooms, booking, cancellations, equipment,
guests, events, payments, and accessibility. Version 2.0 translates the original
synthetic policies while preserving document IDs, section order, prices, and
conditions, including the cafe-only guest restriction. Cancellation revision 2.1
clarifies interval boundaries without changing refund amounts or eligibility.

TOML front matter includes `id`, `title`, `category`, `version`, `updated`,
`source`, `license`, and `language`. Vector payloads store text, document and
chunk IDs, section, source path, category, date, and version. Each current section
fits in one chunk. Longer sections are split into windows of at most 1200
characters with a 160-character overlap. These are character limits, not token
limits; `truncate=false` prevents Ollama from silently truncating embeddings.

`data/evaluation.jsonl` contains 16 answerable questions with target chunks and
four unanswerable questions. It includes paraphrases, numeric conditions,
exceptions, and one question requiring two documents. Four separate guest-policy
regressions are in `data/guest_regressions.jsonl`. Their metrics are reported
separately. See the [dataset card](data/DATASET_CARD.md).

## Technical choices

| Component | Implementation and rationale |
|---|---|
| Language | Python 3.12; supported range 3.11–3.14 |
| Embeddings | `embeddinggemma:300m`, 768 dimensions, local multilingual encoder |
| Generator | `qwen3.5:4b` in Ollama; configurable through an environment variable |
| Database | Persistent `qdrant-client` Local mode at `.local/qdrant` |
| Search | Cosine similarity, top-k = 4, minimum score = 0.40 |
| HTTP | `httpx`, explicit timeouts and actionable errors, loopback endpoints |
| UI | Streamlit, with a CLI for individual pipeline stages |
| Reproducibility | `uv.lock`, `.python-version`, temperature 0, seed 42, data/model fingerprints |

Document embeddings use `title: … | text: …`; query embeddings use
`task: search result | query: …`. Both use the same model. Dimensions come from
the actual server response. Thirty float32 vectors with 768 coordinates need
about 90 KiB before text, metadata, and database overhead.

Qdrant Local computes similarity in the Python process. This is sufficient for
30 records and does not demonstrate a scalable ANN deployment. Docker and WSL
are not required.

Ingestion creates a new collection generation, then atomically switches the
active manifest after every vector has been saved. A failed ingestion leaves
the previous index available. Unchanged inputs reuse the existing generation.
Old generations remain on disk. Dataset hashes and embedding-weight digests
prevent retrieval from a stale index.

LLM requests use an 8192-token context and a 700-token generation limit. Questions
are limited to 1500 characters and retrieval to eight chunks. An answer stopped
by the generation limit is rejected rather than presented as complete.

## Requirements and limitations

Python, uv, and a running Ollama instance with both models are required. About
16 GB RAM is a practical target, not a measured minimum. A GPU is optional but
affects latency. Initial installation needs internet access and several GB of
disk space. After setup, queries run locally without a cloud API. Streamlit
telemetry is disabled and the UI binds to `127.0.0.1`.

- The synthetic dataset is small and does not cover every real situation.
- There is no live availability calendar, authentication, payment, or booking action.
- Each request is independent; displayed chat history is not included in retrieval or prompts.
- Similarity is a heuristic: related text may not answer the question.
- An LLM may make mistakes even with valid citations; source text remains visible.
- Qdrant Local permits one process per database directory, unsuitable for a multiuser service.
- Generation settings improve repeatability but do not guarantee identical results on all hardware.
- Development-set metrics are not estimates of performance on unseen questions.

## Evaluation

```powershell
$env:ORBIT_RETRIEVAL_MODE = "baseline"
uv run orbit doctor
uv run orbit ingest
uv run orbit evaluate --with-answers --output reports/end_to_end.json
uv run orbit evaluate --with-answers --questions data/guest_regressions.jsonl --output reports/guest_regressions.json
Remove-Item Env:ORBIT_RETRIEVAL_MODE
```

Reports contain raw answers, complete sources, Hit@k, mean Recall@k, and MRR@k.
Unanswerable questions have separate empty-context and refusal metrics. Answer
patterns are diagnostic checks, not proof of factual accuracy. See the measured
English results in [VALIDATION.md](docs/VALIDATION.md).

## Assignment mapping

| Step | Requirement | Artifact |
|---|---|---|
| 1 | Idea, concepts, design, requirements, and limitations | `PROJECT.md` |
| 2 | Representative annotated source dataset | `data/sources/*.md`, dataset card, evaluation JSONL |
| 3 | Local database with vector search | `src/orbit_rag/store.py`; `orbit stats`; reproducible ingestion |
| 4 | Embeddings client | `src/orbit_rag/ollama.py`: `embed_documents`, `embed_query` |
| 5 | Dataset ingestion | `src/orbit_rag/pipeline.py`: `ingest`; `orbit ingest` |
| 6 | LLM request–response client | `src/orbit_rag/ollama.py`: `chat`; `orbit ask --no-rag` |
| 7 | User interface | `app.py`, `src/orbit_rag/cli.py` |
| 8 | Complete RAG workflow | `retrieve`, `messages_for`, `ask`, and real evaluation reports |
| 9 | Video with the author's comments | [Demonstration video](#demonstration-video) |

Database files and model weights are not committed. Source data, the dependency
lock file, reproduction commands, and reports provide reviewable artifacts.
Video preparation materials and recordings remain local and are ignored by Git.

## Demonstration video

[Watch the demonstration on Google Drive](https://drive.google.com/file/d/1X1FRjwIrTQtCfSJ_1zMMWndL8DP1RuRD/view?usp=sharing).

## Primary technical references

- [Qdrant Python Client: Local mode](https://github.com/qdrant/qdrant-client#local-mode).
- [Ollama embeddings API](https://docs.ollama.com/api/embed).
- [Ollama chat API](https://docs.ollama.com/api/chat).
- [EmbeddingGemma model card](https://ollama.com/library/embeddinggemma).
- [Qwen 3.5 4B model card](https://ollama.com/library/qwen3.5:4b).
- [Streamlit AppTest](https://docs.streamlit.io/develop/api-reference/app-testing/st.testing.v1.apptest).
