"""Replay two cheaper context policies on the original development retrieval traces."""

import json

from orbit_rag.benchmark import summarize
from orbit_rag.config import ROOT


def main():
    report = json.loads((ROOT / "reports/advanced/baseline.json").read_text(encoding="utf-8"))
    runs = report["profiles"][0]["runs"]
    for variants in runs.values():
        variants.update(top1=[], margin=[])
        for run in variants["baseline"]:
            ids, scores = run["ids"], run["scores"]
            close = [
                key for key, score in zip(ids, scores, strict=True) if score >= scores[0] - 0.06
            ]
            for name, selection in (("top1", ids[:1]), ("margin", close)):
                variants[name].append({"ids": selection, "ms": run["ms"]})
    for mode in ("baseline", "top1", "margin"):
        metrics = summarize(report["cases"], runs, mode)
        print(
            f"{mode}: precision {metrics['precision']:.2%}, "
            f"recall {metrics['recall']:.2%}, "
            f"complete compound evidence {metrics['compound_complete']:.2%}"
        )


if __name__ == "__main__":
    main()
