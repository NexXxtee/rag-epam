from streamlit.testing.v1 import AppTest

from orbit_rag import pipeline
from orbit_rag.config import ROOT, AppError


def test_ui_renders_result_and_handles_error(monkeypatch):
    def fake_ask(question, settings, use_rag=True):
        return {
            "question": question,
            "answer": "Test answer [1]",
            "sources": [],
            "candidates": [],
            "warnings": [],
            "mode": "rag",
            "total_seconds": 0.1,
        }

    monkeypatch.setattr(pipeline, "ask", fake_ask)
    app = AppTest.from_file(str(ROOT / "app.py")).run()
    assert not app.exception
    app.chat_input[0].set_value("How much does a visit cost?").run()
    assert not app.exception
    assert any("Test answer" in item.value for item in app.markdown)

    def fail(*args, **kwargs):
        raise AppError("Cannot connect to Ollama")

    monkeypatch.setattr(pipeline, "ask", fail)
    app.chat_input[0].set_value("Another question").run()
    assert not app.exception
    assert any("Cannot connect to Ollama" in item.value for item in app.error)
