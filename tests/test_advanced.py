import json

import pytest

from orbit_rag.benchmark import per_query, read_cases, score
from orbit_rag.config import ROOT, Settings
from orbit_rag.dataset import load_dataset
from orbit_rag.selection import focus, query_parts


def ranked(*pairs):
    return [{"id": name, "score": value} for name, value in pairs]


def test_precision_and_recall_are_distinct_and_empty_answers_are_penalized():
    assert score(["a", "b"], ["a", "a", "x", "y"]) == {
        "precision": 1 / 3,
        "recall": 0.5,
        "complete": 0.0,
    }
    assert score(["a"], []) == {"precision": 0.0, "recall": 0.0, "complete": 0.0}
    with pytest.raises(ValueError):
        score([], [])
    result = per_query({"expected_chunks": ["a"]}, [{"ids": ["a"]}, {"ids": []}])
    assert result["precision"] == 0.5


def test_frozen_questions_cover_corpus_without_reusing_development_queries():
    path = Settings().data_dir
    dev = read_cases("development", path)
    holdout = read_cases("holdout", path)
    replication = read_cases("replication", path)
    guests = (ROOT / "data/guest_regressions.jsonl").read_text(encoding="utf-8").splitlines()
    seen = {c["question"] for c in dev} | {json.loads(line)["question"] for line in guests}
    assert not seen.intersection(c["question"] for c in holdout)
    seen.update(c["question"] for c in holdout)
    assert not seen.intersection(c["question"] for c in replication)
    singles = [c["expected_chunks"][0] for c in holdout if c["kind"] == "single"]
    assert sorted(singles) == sorted(chunk.id for chunk in load_dataset(path)[0])
    assert sorted(c["expected_chunks"][0] for c in replication if c["kind"] == "single") == sorted(
        singles * 2
    )


def test_decomposition_retains_full_question_and_respects_lists_and_limits():
    question = "When can I arrive, and what does a desk cost?"
    assert query_parts(question) == [question, "When can I arrive", "what does a desk cost?"]
    assert len(query_parts("What does Luna cost? When do you close?")) == 3
    for plain in ("Do you have tea and coffee?", "What is the fee? " * 5):
        assert query_parts(plain) == [plain]


def test_relative_margin_retains_near_tie_and_enforces_floor():
    hits = ranked(("lead", 0.65), ("near", 0.60), ("weak", 0.55))
    candidates, chosen = focus([hits], 0.40, 4)
    assert len(candidates) == 3
    assert [c["id"] for c in chosen] == ["lead", "near"]
    assert focus([ranked(("eligible", 0.40), ("below", 0.39))], 0.40, 4)[1][0]["id"] == "eligible"
    assert focus([hits], 0.70, 4)[1] == []


def test_compound_coverage_budget_and_deduplication():
    full = ranked(("distractor", 0.81), ("hours", 0.61))
    hours = ranked(("hours", 0.78), ("distractor", 0.60))
    price = ranked(("price", 0.71), ("hours", 0.53))
    candidates, chosen = focus([full, hours, price], 0.40, 2)
    assert [c["id"] for c in chosen] == ["hours", "price"]
    assert chosen[0]["score"] == 0.78
    assert chosen[1]["query_index"] == 2
    assert len(candidates) == 3
    assert len(focus([full, hours, hours], 0.40, 1)[1]) == 1
    assert focus([[], ranked(("low", 0.39))], 0.40, 2)[1] == []
