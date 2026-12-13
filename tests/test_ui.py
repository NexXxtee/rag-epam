from streamlit.testing.v1 import AppTest

from orbit_rag import pipeline
from orbit_rag.config import ROOT, AppError


def test_ui_renders_result_and_handles_error(monkeypatch):
    modes = []

    def fake_ask(question, settings, use_rag=True):
        modes.append(settings.retrieval_mode)
        return {
            "question": question,
            "answer": "Test answer [1]",
            "sources": [],
            "candidates": [],
            "warnings": [],
            "mode": "rag",
            "retrieval_mode": settings.retrieval_mode,
            "total_seconds": 0.1,
        }

    monkeypatch.setattr(pipeline, "ask", fake_ask)
    monkeypatch.delenv("ORBIT_RETRIEVAL_MODE", raising=False)
    app = AppTest.from_file(str(ROOT / "app.py")).run()
    assert not app.exception
    app.chat_input[0].set_value("How much does a visit cost?").run()
    assert not app.exception
    assert any("Test answer" in item.value for item in app.markdown)
    app.radio[0].set_value("baseline").run()
    app.chat_input[0].set_value("Same question with original retrieval").run()
    assert modes == ["focused", "baseline"]
    assert any("Original RAG" in item.value for item in app.caption)
    assert any("Focused RAG" in item.value for item in app.caption)

    def fail(*args, **kwargs):
        raise AppError("Cannot connect to Ollama")

    monkeypatch.setattr(pipeline, "ask", fail)
    app.chat_input[0].set_value("Another question").run()
    assert not app.exception
    assert any("Cannot connect to Ollama" in item.value for item in app.error)
