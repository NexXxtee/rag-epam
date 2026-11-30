import hashlib
import json
import re
import sys
from dataclasses import asdict
from datetime import UTC, datetime
from pathlib import Path

from orbit_rag.config import ROOT, Settings
from orbit_rag.ollama import OllamaClient
from orbit_rag.pipeline import ABSTENTION, SYSTEM, ask, retrieve
from orbit_rag.store import IndexStore


def evaluate(settings: Settings, questions_path: Path, with_answers: bool = False) -> dict:
    with IndexStore(settings.db_path) as store:
        index = store.manifest()
    with OllamaClient(settings) as ollama:
        chat_digest = ollama.model_digest(settings.chat_model) if with_answers else None
    cases = [
        json.loads(line)
        for line in questions_path.read_text(encoding="utf-8").splitlines()
        if line.strip()
    ]
    rows = []
    for case in cases:
        result = (
            ask(case["question"], settings)
            if with_answers
            else retrieve(case["question"], settings)
        )
        found = [item["id"] for item in result["sources"]]
        expected = set(case["expected_chunks"])
        relevant_ranks = [index for index, value in enumerate(found, 1) if value in expected]
        row = {
            **case,
            "retrieved_chunks": found,
            "scores": [round(item["score"], 4) for item in result["sources"]],
            "sources": result["sources"],
            "candidates": [
                {"id": item["id"], "score": item["score"]} for item in result["candidates"]
            ],
            "seconds": result.get("total_seconds", result["retrieval_seconds"]),
            "recall_at_k": len(expected.intersection(found)) / len(expected) if expected else None,
            "hit_at_k": bool(relevant_ranks) if expected else None,
            "reciprocal_rank": 1 / min(relevant_ranks) if relevant_ranks else 0,
            "no_context": not found,
        }
        if with_answers:
            answer = result["answer"]
            row.update(
                answer=answer,
                warnings=result["warnings"],
                abstained=ABSTENTION.casefold() in answer.casefold(),
                answer_patterns_matched=all(
                    re.search(pattern, answer, re.IGNORECASE) for pattern in case["answer_patterns"]
                )
                if case["answerable"]
                else None,
            )
        rows.append(row)
        print(f"{case['id']}: completed", file=sys.stderr, flush=True)
    positives = [row for row in rows if row["answerable"]]
    negatives = [row for row in rows if not row["answerable"]]

    def average(values):
        return round(sum(values) / len(values), 4) if values else None

    metrics = {
        "hit_at_k": average([row["hit_at_k"] for row in positives]),
        "mean_recall_at_k": average([row["recall_at_k"] for row in positives]),
        "mrr_at_k": average([row["reciprocal_rank"] for row in positives]),
        "negative_no_context_rate": average([row["no_context"] for row in negatives]),
    }
    if with_answers:
        metrics.update(
            positive_answer_pattern_rate=average(
                [row["answer_patterns_matched"] for row in positives]
            ),
            negative_abstention_rate=average([row["abstained"] for row in negatives]),
            positive_abstention_rate=average([row["abstained"] for row in positives]),
        )
    return {
        "created_at": datetime.now(UTC).isoformat(),
        "settings": {
            key: str(value.relative_to(ROOT) if value.is_relative_to(ROOT) else value)
            if isinstance(value, Path)
            else value
            for key, value in asdict(settings).items()
        },
        "index": index,
        "chat_digest": chat_digest,
        "prompt_hash": hashlib.sha256(SYSTEM.encode()).hexdigest(),
        "evaluation_hash": hashlib.sha256(questions_path.read_bytes()).hexdigest(),
        "with_answers": with_answers,
        "metrics": metrics,
        "cases": rows,
        "note": "Small development/demo set, not a held-out benchmark. "
        "Answer pattern checks do not prove factual correctness.",
    }
