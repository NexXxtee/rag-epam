"""Select a compact context while preserving evidence from separate questions."""

import re

SCORE_MARGIN = 0.06
# Split only clear English question boundaries. Ordinary noun lists stay together.
BOUNDARY = re.compile(
    r"(?<=\?)\s+|(?:,\s*|\s+)and\s+"
    r"(?=(?:what|when|where|which|who|how|can|does|do|is|are|will|would)\b)",
    re.IGNORECASE,
)


def query_parts(question: str) -> list[str]:
    parts = [part.strip() for part in BOUNDARY.split(question)]
    # Bound work on long inputs. Retain the full question for shared context.
    if not 2 <= len(parts) <= 3 or any(len(p.split()) < 3 for p in parts):
        return [question]
    return [question, *dict.fromkeys(parts)]


def focus(rankings: list[list[dict]], floor: float, limit: int):
    """Reserve a place per clause, then retain near ties from the full question."""
    full, *clauses = rankings
    best = {}
    for index, ranking in enumerate(rankings):
        for hit in ranking:
            previous = best.get(hit["id"])
            if previous is None or hit["score"] > previous["score"]:
                best[hit["id"]] = {**hit, "query_index": index}
    candidates = sorted(best.values(), key=lambda item: item["score"], reverse=True)

    selected = {}
    for ranking in clauses:
        if ranking and ranking[0]["score"] >= floor:
            selected[ranking[0]["id"]] = None
    if full:
        cutoff = max(floor, full[0]["score"] - SCORE_MARGIN)
        for hit in full:
            if hit["score"] >= cutoff:
                selected[hit["id"]] = None

    # Prioritize distinct clause winners when the context budget is tight.
    keep = set(list(selected)[:limit])
    return candidates, [hit for hit in candidates if hit["id"] in keep]
