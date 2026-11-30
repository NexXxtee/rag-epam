# English demo script — 90 seconds

A short technology overview followed by two live questions in the local app.
Narrate in English and use the tested Russian prompts below: the dataset and
application currently use Russian.

**Duration note:** task step 9 allows 1–3 minutes, but the submission instructions
ask for 2–3 minutes. A 90-second recording meets the first range only. Use the
optional 30-second ending below to meet both stated ranges.

## Prepare before recording

Start Ollama with both models installed. In the project directory, run:

```powershell
uv run orbit doctor
uv run orbit ingest --rebuild
uv run orbit stats
uv run streamlit run app.py
```

Use the existing Streamlit instance if it is already running. Open
<http://127.0.0.1:8501> and keep its local address visible. Warm up the model,
then clear the chat. Leave RAG enabled, top-k at 4, and the threshold at 0.40.
Do not query the app while indexing.

Prepare the project architecture, one source document with metadata, the actual
terminal output from indexing, and the embedding/chat methods in the editor.
The rebuild output should show 10 documents, 30 chunks, 768 dimensions, and
`reused: false`. Show this completed run briefly; there is no need to repeat
installation or model downloads in the recording.

Streamlit and Ollama run local servers. Qdrant Local is embedded in the Python
process and persists its data on disk; it is not a separate database server.

## 90-second recording

| Time | Show on screen | Say |
|---|---|---|
| 0:00–0:15 | Project architecture and one annotated source document | “This is Orbit, a local RAG assistant built with Python and Streamlit. Ollama runs EmbeddingGemma and Qwen, while Qdrant stores the vectors.” |
| 0:15–0:30 | Completed indexing output and database stats; briefly show `embed_documents`, `embed_query`, and `chat` | “Ten annotated documents become thirty chunks with 768-dimensional embeddings. This script fills the database; these methods handle embeddings and chat.” |
| 0:30–0:55 | Local Streamlit app: submit the guest question below and expand its source | “First, can a Day-pass visitor invite a friend for thirty minutes? The answer allows one guest in the café only, with registration, once per day. We can inspect the source below.” |
| 0:55–1:20 | Submit the Sputnik question below; show the answer and its source | “Next, I ask about the Sputnik package. It costs 6,400 rubles for eight visits over thirty days, with no freezing. Again, the answer links to the source.” |
| 1:20–1:30 | Expand vector-search details, then finish on the repository page | “The question and retrieved chunks go to Qwen together. Everything runs locally; the code and dataset are on GitHub.” |

Use the timing as a rehearsal target. Submit both questions live and describe
what actually appears. If generation takes longer, keep the real wait or trim
it with a visible edit; do not present a saved answer as a live request.

## Questions to paste

First example — “Can a Day-pass visitor invite a friend for thirty minutes free?”

```text
Можно ли бесплатно пригласить друга на полчаса по тарифу День?
```

Second example — “How much is Sputnik, and can I freeze the package?”

```text
Сколько стоит Спутник и можно ли заморозить пакет?
```

## Optional 30-second ending: total 2 minutes

At 1:30, return to the app, disable RAG, and repeat the Sputnik question.
Show the actual result and then the saved validation summary.

Say: “For comparison, I now ask the same question without retrieval. The model
has no access to our coworking policies, so this response has no supporting
sources from the dataset. The saved evaluation also checks expected facts and
refusals. This remains a small educational dataset, and generated answers can
still be wrong.”

Do not promise a specific error without RAG: the model may guess or refuse.
Allow a few seconds for the response; finish at or just after 2:00 to satisfy
the submission instructions as well.

## Evidence and submission

The opening shows the project description and annotated data. The terminal and
client methods show database ingestion and embeddings/LLM clients. The live
examples show the UI, vector search, retrieved context, and generated responses.
This is a brief overview; the repository contains the implementation details.

Repository: [NexXxtee/rag-epam](https://github.com/NexXxtee/rag-epam).
After recording, publish the video, check the mentor's access, add its link to
`PROJECT.md`, and push the update. Follow [SUBMISSION.md](SUBMISSION.md) for the
personal submission file. A script alone does not complete the video requirement.
