from streamlit.testing.v1 import AppTest

from orbit_rag import pipeline
from orbit_rag.config import ROOT, AppError


def test_ui_renders_result_and_handles_error(monkeypatch):
    def fake_ask(question, settings, use_rag=True):
        return {
            "question": question,
            "answer": "Проверочный ответ [1]",
            "sources": [],
            "candidates": [],
            "warnings": [],
            "mode": "rag",
            "total_seconds": 0.1,
        }

    monkeypatch.setattr(pipeline, "ask", fake_ask)
    app = AppTest.from_file(str(ROOT / "app.py")).run()
    assert not app.exception
    app.chat_input[0].set_value("Сколько стоит визит?").run()
    assert not app.exception
    assert any("Проверочный ответ" in item.value for item in app.markdown)

    def fail(*args, **kwargs):
        raise AppError("Нет связи с Ollama")

    monkeypatch.setattr(pipeline, "ask", fail)
    app.chat_input[0].set_value("Ещё вопрос").run()
    assert not app.exception
    assert any("Нет связи с Ollama" in item.value for item in app.error)
