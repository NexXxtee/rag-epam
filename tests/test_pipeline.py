import pytest

from orbit_rag import pipeline
from orbit_rag.config import AppError, Settings
from orbit_rag.dataset import load_dataset


def retrieval(sources=None):
    return {
        "question": "test",
        "sources": sources or [],
        "candidates": [],
        "retrieval_seconds": 0.01,
        "dimensions": 2,
    }


def test_no_context_does_not_call_generator(monkeypatch):
    monkeypatch.setattr(pipeline, "retrieve", lambda *_: retrieval())

    def forbidden(*_):
        raise AssertionError("Generator must not run without context")

    monkeypatch.setattr(pipeline, "OllamaClient", forbidden)
    assert pipeline.ask("Тест", Settings())["answer"] == pipeline.ABSTENTION


@pytest.mark.parametrize("reply", ["Цена — 50 [99].", "Цена — 50."])
def test_invalid_or_missing_citation_is_rejected(monkeypatch, reply):
    chunks, _, _ = load_dataset(Settings().data_dir)
    sources = [{**chunks[0].payload(), "citation": 1, "score": 0.9}]
    monkeypatch.setattr(pipeline, "retrieve", lambda *_: retrieval(sources))

    class FakeOllama:
        def __init__(self, *_):
            pass

        def __enter__(self):
            return self

        def __exit__(self, *_):
            pass

        def chat(self, messages):
            assert "08:00" in messages[1]["content"]
            assert "Тест" in messages[1]["content"]
            return reply

    monkeypatch.setattr(pipeline, "OllamaClient", FakeOllama)
    result = pipeline.ask("Тест", Settings())
    assert result["answer"] == pipeline.ABSTENTION
    assert result["warnings"]


@pytest.mark.parametrize("question", ["  ", "x" * 1501])
def test_invalid_questions_are_rejected(question):
    with pytest.raises(AppError):
        pipeline.ask(question, Settings())
