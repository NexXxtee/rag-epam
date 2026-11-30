# English demo script — 2 minutes 50 seconds

Record your screen with your own voice. The narration below is in English.
The application and dataset currently use Russian, so use the tested Russian
questions provided below and explain their meaning in English.

Repository: [NexXxtee/rag-epam](https://github.com/NexXxtee/rag-epam).

## Before recording

Start Ollama with both models already downloaded. Check your microphone and
increase the editor and terminal font sizes. In the project directory, run:

```powershell
uv sync --locked
uv run orbit doctor
uv run orbit ingest
uv run streamlit run app.py
```

If Streamlit is already running, use the existing instance. Open
<http://127.0.0.1:8501>, ask the guest question once to warm up the model,
then clear the chat history. Keep RAG enabled, top-k at 4, and the similarity
threshold at 0.40. Do not run UI requests while indexing the database.

Prepare editor tabs for `PROJECT.md`, `data/sources/07_guests.md`,
`src/orbit_rag/ollama.py`, `src/orbit_rag/pipeline.py`, `docs/VALIDATION.md`,
and `reports/end_to_end.json`. Bookmark `embed_documents`, `embed_query`,
`chat`, and `messages_for` so you can show them without scrolling through
the entire implementation.

## Screen actions and narration

The times include brief pauses and switching windows. Read the narration
naturally; explain the actual output if it differs from the expected result.

| Time | Show on screen | Say |
|---|---|---|
| 0:00–0:15 | The GitHub repository, then the project description and architecture diagram | “This is Orbit, a fully local RAG assistant for a fictional coworking space. The repository includes the code, dataset, and documentation describing the architecture, requirements, and limitations.” |
| 0:15–0:30 | The source folder, then the metadata and guest policy in `07_guests.md` | “The dataset contains ten synthetic documents, split into thirty chunks. Each document has an ID, category, version, and date. This policy allows free guest visits only in the café area.” |
| 0:30–0:45 | Run `ollama list` and `uv run orbit doctor` | “Two models run locally through Ollama. EmbeddingGemma produces vectors with 768 dimensions, and Qwen generates answers. These checks confirm that both models are available. No API key is required.” |
| 0:45–1:05 | Run `uv run orbit ingest --rebuild`, then `uv run orbit stats` | “The ingestion script splits documents, creates embeddings, and stores vectors, text, and metadata in Qdrant Local. Here are thirty indexed chunks. A separate command reopens the database from disk.” |
| 1:05–1:20 | Show the embedding methods and `chat` in the Ollama client, then `messages_for` in the pipeline | “These methods call the embedding and chat APIs. This function combines the original question and retrieved documents into one context for the language model.” |
| 1:20–1:55 | In Streamlit, submit the guest question. Show the answer, source text, and vector-search details | “I ask whether a Day-pass visitor can invite a friend for thirty minutes. The question becomes a vector, and cosine similarity retrieves relevant chunks. The answer includes the café restriction and registration requirement. Here are the source, document version, and similarity scores.” |
| 1:55–2:15 | Disable the RAG toggle and submit exactly the same question | “Now I disable retrieval and repeat the question. The same model answers without our documents. Its response has no supporting sources from our dataset. This also demonstrates a direct request to the language model.” |
| 2:15–2:30 | Re-enable RAG and submit the World Cup question | “With RAG enabled again, I ask who won the 2018 World Cup. The assistant reports that the knowledge base does not contain enough information.” |
| 2:30–2:50 | Show the validation summary and saved evaluation report, then project limitations | “The saved evaluation passed the annotated answer-pattern checks for sixteen questions and all four expected refusals. Guest-policy regressions were checked separately. This is a small development dataset, and valid citations do not guarantee factual correctness.” |

## Commands to show during the recording

```powershell
ollama list
uv run orbit doctor
uv run orbit ingest --rebuild
uv run orbit stats
```

The rebuild should report `reused: false`, 10 documents, 30 chunks, and 768
dimensions. A normal `ingest` with unchanged inputs reuses the existing index
and skips embedding generation. Qdrant Local runs inside the Python process
and persists data on disk; there is no separate Qdrant server or Docker service.

## Questions to paste into the application

Use this exact question first with RAG enabled, then with RAG disabled:

```text
Можно ли бесплатно пригласить друга на полчаса по тарифу День?
```

English meaning: “Can I invite a friend for thirty minutes free of charge
on the Day plan?”

Check the answer against the source: one guest, café area only, up to thirty
minutes, once per day, with registration at reception. For a longer meeting
or work in the shared workspace, the guest must purchase their own plan.
Without RAG, describe the observed result: the model may refuse, guess some
conditions correctly, or invent a policy. Do not promise a particular mistake.

Turn RAG back on before asking:

```text
Кто выиграл чемпионат мира по футболу в 2018 году?
```

English meaning: “Who won the 2018 FIFA World Cup?”

Russian UI labels used in the recording:

- `Подключить базу знаний (RAG)` — enable the knowledge base.
- `Источники, переданные модели` — sources passed to the model.
- `Как сработал векторный поиск` — vector-search details.
- `Очистить историю` — clear the chat history.

## Assignment coverage

| Requirement | Evidence in the video |
|---|---|
| 1. Markdown project description | 0:00–0:15: idea, architecture, requirements, and limitations |
| 2. Representative annotated source data | 0:15–0:30: source files and document metadata |
| 3. Local database with vector search | 0:45–1:05: persistent Qdrant; 1:20–1:55: search results |
| 4. Embeddings client | 0:30–0:45: model; 1:05–1:20: client methods |
| 5. Dataset ingestion | 0:45–1:05: rebuilding the index |
| 6. LLM request–response client | 1:05–1:20: chat method; 1:55–2:15: direct model response |
| 7. User interface | 1:20–2:30: user input and displayed results in Streamlit |
| 8. Complete RAG workflow | 1:05–1:55: context assembly, retrieval, and generated answer |
| 9. Video with the author's comments and a link | This recording; add its published link to `PROJECT.md` afterward |

The no-RAG comparison, out-of-scope question, and evaluation summary add evidence
of quality. They are not separate mandatory scenes in the assignment.

If generation is slow, trim waiting time and label the edit. You may show
previously generated answers if you identify them as such, while performing
at least one live request. Present the saved report as a previous real model
run; do not describe mock-based unit tests as real model calls or pattern
matching as “100% model accuracy.”

After recording, upload the video, verify that the mentor can access it,
add the link to `PROJECT.md`, and push the documentation update. Then prepare
the personal submission file using [SUBMISSION.md](SUBMISSION.md).
The script alone does not complete requirement 9: a published video is needed.
