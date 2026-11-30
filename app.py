from dataclasses import replace

import streamlit as st

from orbit_rag.config import AppError, Settings
from orbit_rag.ollama import OllamaClient
from orbit_rag.pipeline import ask, ingest
from orbit_rag.store import IndexStore

st.set_page_config(page_title="Орбита · Local RAG", page_icon="🪐", layout="wide")

try:
    settings = Settings.from_env()
except AppError as exc:
    st.error(str(exc))
    st.stop()

with st.sidebar:
    st.title("🪐 Орбита")
    st.caption("Локальный справочный помощник")
    use_rag = st.toggle("Подключить базу знаний (RAG)", value=True)
    st.caption("Отключите базу, чтобы сравнить ответ той же модели без документов.")
    with st.expander("Параметры поиска"):
        top_k = st.slider("Число фрагментов", 1, 8, settings.top_k)
        min_score = st.slider("Порог сходства", 0.0, 1.0, settings.min_score, 0.05)
        st.caption("Сходство — не вероятность правильного ответа.")
    settings = replace(settings, top_k=top_k, min_score=min_score)
    with st.expander("Компоненты демонстрации"):
        st.text(
            f"LLM: {settings.chat_model}\nEmbeddings: {settings.embedding_model}\nDB: Qdrant Local"
        )
        if st.button("Проверить Ollama"):
            try:
                with OllamaClient(settings) as client:
                    client.model_digest(settings.chat_model)
                    client.model_digest(settings.embedding_model)
                st.success("Ollama и обе модели доступны")
            except AppError as exc:
                st.error(str(exc))
        if st.button("Подготовить / обновить индекс"):
            try:
                with st.spinner("Создаём embeddings и сохраняем в Qdrant…"):
                    result = ingest(settings)
                st.success(
                    f"Готово: {result['documents']} документов, {result['chunks']} фрагментов"
                )
            except (AppError, OSError) as exc:
                st.error(str(exc))
        if st.button("Показать состояние БД"):
            try:
                with IndexStore(settings.db_path) as store:
                    st.json(store.manifest())
            except (AppError, OSError) as exc:
                st.error(str(exc))
    if st.button("Очистить историю"):
        st.session_state.messages = []
    st.divider()
    st.caption("Без API-ключей · Все модели локально")

st.title("Ответы, которые можно проверить")
st.write("Спросите о тарифах, бронировании и правилах коворкинга «Орбита».")
st.caption(
    "Учебный проект. Все документы и организация вымышлены. "
    "Каждый вопрос независим: история показана для удобства и не передаётся модели."
)

if not use_rag:
    st.warning("Режим без RAG: модель не видит документы коворкинга и может выдумать правила.")

examples = [
    "Сколько стоит Спутник и можно ли заморозить пакет?",
    "Отменяю переговорную за три часа. Сколько вернут?",
    "Кто выиграл чемпионат мира по футболу в 2018 году?",
]
selected = None
for column, example in zip(st.columns(3), examples, strict=True):
    if column.button(example, width="stretch"):
        selected = example


def show_result(result):
    st.markdown(result["answer"])
    st.caption(
        f"{'RAG' if result['mode'] == 'rag' else 'Без RAG'} · "
        f"{result['total_seconds']:.1f} с · источников: {len(result['sources'])}"
    )
    for warning in result["warnings"]:
        st.warning(warning)
    if result["sources"]:
        with st.expander("Источники, переданные модели", expanded=True):
            for source in result["sources"]:
                st.markdown(f"**[{source['citation']}] {source['title']} — {source['section']}**")
                st.caption(
                    f"{source['source']} · версия {source['version']} · "
                    f"cosine {source['score']:.3f}"
                )
                st.write(source["text"])
    if result.get("candidates"):
        with st.expander("Как сработал векторный поиск"):
            st.caption(
                f"Вектор вопроса: {result['dimensions']} чисел. "
                f"Поиск: {result['retrieval_seconds']:.2f} с."
            )
            included = {source["id"] for source in result["sources"]}
            st.dataframe(
                [
                    {
                        "Фрагмент": item["id"],
                        "Раздел": item["section"],
                        "Cosine": round(item["score"], 4),
                        "В контексте": item["id"] in included,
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

typed = st.chat_input("Например: можно ли отменить переговорную за три часа?", max_chars=1500)
question = selected or typed
if question:
    with st.chat_message("user"):
        st.write(question)
    try:
        with st.chat_message("assistant"):
            with st.spinner(
                "Ищем источники и готовим ответ…" if use_rag else "Готовим ответ без базы…"
            ):
                result = ask(question, settings, use_rag=use_rag)
            show_result(result)
        st.session_state.messages.append(result)
    except (AppError, OSError) as exc:
        st.error(str(exc))
