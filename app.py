from dataclasses import replace

import streamlit as st

from orbit_rag.config import AppError, Settings
from orbit_rag.ollama import OllamaClient
from orbit_rag.pipeline import ask, ingest
from orbit_rag.store import IndexStore

st.set_page_config(page_title="Orbit · Local RAG", page_icon="🪐", layout="wide")

try:
    settings = Settings.from_env()
except AppError as exc:
    st.error(str(exc))
    st.stop()

with st.sidebar:
    st.title("🪐 Orbit")
    st.caption("Local knowledge assistant")
    use_rag = st.toggle("Enable knowledge base (RAG)", value=True)
    st.caption("Disable retrieval to compare the same model without documents.")
    policy = st.radio(
        "Retrieval strategy",
        ["focused", "baseline"],
        index=0 if settings.retrieval_mode == "focused" else 1,
        format_func={"focused": "Focused", "baseline": "Original"}.get,
        horizontal=True,
        disabled=not use_rag,
    )
    if use_rag:
        st.caption(
            "Search each question and keep close matches within one context budget."
            if policy == "focused"
            else "Search the entire question once and keep matches at or above the threshold."
        )
    with st.expander("Search settings"):
        top_k = st.slider("Maximum context chunks", 1, 8, settings.top_k)
        min_score = st.slider("Similarity threshold", 0.0, 1.0, settings.min_score, 0.05)
        st.caption("Similarity is not the probability of a correct answer.")
    settings = replace(settings, top_k=top_k, min_score=min_score, retrieval_mode=policy)
    with st.expander("Demo components"):
        st.text(
            f"LLM: {settings.chat_model}\nEmbeddings: {settings.embedding_model}\nDB: Qdrant Local"
        )
        if st.button("Check Ollama"):
            try:
                with OllamaClient(settings) as client:
                    client.model_digest(settings.chat_model)
                    client.model_digest(settings.embedding_model)
                st.success("Ollama and both models are available")
            except AppError as exc:
                st.error(str(exc))
        if st.button("Build / update index"):
            try:
                with st.spinner("Creating embeddings and saving them to Qdrant…"):
                    result = ingest(settings)
                st.success(f"Ready: {result['documents']} documents, {result['chunks']} chunks")
            except (AppError, OSError) as exc:
                st.error(str(exc))
        if st.button("Show database status"):
            try:
                with IndexStore(settings.db_path) as store:
                    st.json(store.manifest())
            except (AppError, OSError) as exc:
                st.error(str(exc))
    if st.button("Clear history"):
        st.session_state.messages = []
    st.divider()
    st.caption("No API keys · All models run locally")

st.title("Answers you can verify")
st.write("Ask about plans, bookings, and policies at Orbit coworking.")
st.caption(
    "Educational project. All documents and the organization are fictional. "
    "Each question is independent: the displayed history is not sent to the model."
)

if not use_rag:
    st.warning("Without RAG, the model cannot see the coworking documents and may invent policies.")

examples = [
    "How much does Sputnik cost, and can I freeze the package?",
    "How much is black-and-white printing? Can I pay with cash?",
    "Who won the 2018 FIFA World Cup?",
]
selected = None
for column, example in zip(st.columns(3), examples, strict=True):
    if column.button(example, width="stretch"):
        selected = example


def show_result(result):
    st.markdown(result["answer"])
    mode = "Without RAG"
    if result["mode"] == "rag":
        mode = "Focused RAG" if result.get("retrieval_mode") == "focused" else "Original RAG"
    st.caption(f"{mode} · {result['total_seconds']:.1f} s · sources: {len(result['sources'])}")
    for warning in result["warnings"]:
        st.warning(warning)
    if result["sources"]:
        with st.expander("Sources passed to the model", expanded=True):
            for source in result["sources"]:
                st.markdown(f"**[{source['citation']}] {source['title']} — {source['section']}**")
                st.caption(
                    f"{source['source']} · version {source['version']} · "
                    f"cosine {source['score']:.3f}"
                )
                st.write(source["text"])
    if result.get("candidates"):
        with st.expander("Vector search details"):
            st.caption(
                f"Query vector: {result['dimensions']} dimensions. "
                f"Retrieval: {result['retrieval_seconds']:.2f} s."
            )
            queries = result.get("queries", [result["question"]])
            if len(queries) > 1:
                st.caption("Each score is the best cosine similarity across these searches.")
                for number, query in enumerate(queries, 1):
                    st.text(f"{number}. {query}")
            included = {source["id"] for source in result["sources"]}
            st.dataframe(
                [
                    {
                        "Chunk": item["id"],
                        "Section": item["section"],
                        "Cosine": round(item["score"], 4),
                        "Best query": item.get("query_index", 0) + 1,
                        "In context": item["id"] in included,
                    }
                    for item in result["candidates"]
                ],
                hide_index=True,
                width="stretch",
            )


if "messages" not in st.session_state:
    st.session_state.messages = []
for message in st.session_state.messages:
    with st.chat_message("user"):
        st.write(message["question"])
    with st.chat_message("assistant"):
        show_result(message)

typed = st.chat_input("For example: can I cancel a meeting room three hours ahead?", max_chars=1500)
question = selected or typed
if question:
    with st.chat_message("user"):
        st.write(question)
    try:
        with st.chat_message("assistant"):
            with st.spinner(
                "Retrieving sources and generating an answer…"
                if use_rag
                else "Generating an answer without retrieval…"
            ):
                result = ask(question, settings, use_rag=use_rag)
            show_result(result)
        st.session_state.messages.append(result)
    except (AppError, OSError) as exc:
        st.error(str(exc))
