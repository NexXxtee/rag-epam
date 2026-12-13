"""Audit the committed measurements offline and test sensitivity to shared source IDs."""

import hashlib
import json
import random
import statistics
from collections import defaultdict
from pathlib import Path

from orbit_rag.benchmark import (
    DRAWS,
    PROFILES,
    SEED,
    markdown,
    paired_interval,
    per_query,
    read_cases,
    summarize,
)
from orbit_rag.config import ROOT, Settings
from orbit_rag.dataset import load_dataset


def clustered_interval(cases, runs):
    # Keep questions requiring the same evidence together in each bootstrap sample.
    strata = {"single": defaultdict(list), "compound": defaultdict(list)}
    for case in cases:
        if case["kind"] in strata:
            pair = tuple(
                per_query(case, runs[case["id"]][mode])["precision"]
                for mode in ("baseline", "focused")
            )
            strata[case["kind"]][tuple(sorted(case["expected_chunks"]))].append(pair)

    rng = random.Random(SEED)
    gains = []
    for _ in range(DRAWS):
        before = after = 0.0
        for groups in strata.values():
            for group in rng.choices(list(groups.values()), k=len(groups)):
                for original, focused in group:
                    before += original
                    after += focused
        gains.append(after / before - 1)
    gains.sort()
    return gains[int(DRAWS * 0.025)], gains[int(DRAWS * 0.975)]


def verify(path: Path, corpus_hash: str, valid_ids: set[str]):
    report = json.loads(path.read_text(encoding="utf-8"))
    cases = read_cases(report["split"], Settings().data_dir)
    case_hash = hashlib.sha256(json.dumps(cases, sort_keys=True).encode()).hexdigest()
    if (
        report["cases"] != cases
        or report["case_hash"] != case_hash
        or report["index"]["dataset_hash"] != corpus_hash
        or report["bootstrap"] != {"draws": DRAWS, "seed": SEED}
    ):
        raise ValueError(f"Data drift in {path.name}")
    if path.with_suffix(".md").read_text(encoding="utf-8") != markdown(report, path.name):
        raise ValueError(f"Markdown drift in {path.name}")
    profiles = PROFILES[:1] if report["split"] == "replication" else PROFILES
    if [(p["k"], p["floor"], p["passes"]) for p in report["profiles"]] != profiles:
        raise ValueError(f"Profile mismatch in {path.name}")
    policies = {"baseline"} if path.stem == "baseline" else {"baseline", "focused"}
    for profile in report["profiles"]:
        runs = profile["runs"]
        if set(profile["metrics"]) != policies or set(runs) != {c["id"] for c in cases}:
            raise ValueError(f"Missing or unexpected measurements in {path.name}")
        for case in cases:
            if set(runs[case["id"]]) != policies:
                raise ValueError(f"Policy mismatch for {case['id']}")
            for arm in runs[case["id"]].values():
                if len(arm) != profile["passes"]:
                    raise ValueError(f"Missing pass for {case['id']}")
                for row in arm:
                    if (
                        not set(row["ids"]) <= valid_ids
                        or len(set(row["ids"])) != len(row["ids"])
                        or len(row["ids"]) != len(row["scores"])
                        or len(row["ids"]) > profile["k"]
                        or any(s < profile["floor"] for s in row["scores"])
                    ):
                        raise ValueError(f"Invalid context for {case['id']}")
        for name, metrics in profile["metrics"].items():
            measured = summarize(cases, runs, name)
            if name != "baseline":
                base = profile["metrics"]["baseline"]
                measured["relative_gain"] = measured["precision"] / base["precision"] - 1
                for metric in ("precision", "recall"):
                    measured[f"{metric}_change"] = measured[metric] - base[metric]
                if profile is report["profiles"][0]:
                    measured["gain_interval"] = paired_interval(cases, runs, name)
            if metrics != measured:
                raise ValueError(f"Metric mismatch in {path.name}")

    profile = report["profiles"][0]
    if "focused" in profile["metrics"]:
        runs = profile["runs"]
        differences = []
        for case in cases:
            if case["kind"] == "unsupported":
                continue
            arms = runs[case["id"]]
            differences.append(
                per_query(case, arms["focused"])["precision"]
                - per_query(case, arms["baseline"])["precision"]
            )
        low, high = clustered_interval(cases, runs)
        print(
            f"{path.stem}: {sum(d > 0 for d in differences)} improved, "
            f"{differences.count(0)} unchanged, {sum(d < 0 for d in differences)} worse. "
            f"Mean difference {statistics.mean(differences):+.2%}. "
            f"Evidence-set cluster interval for relative gain [{low:+.2%}, {high:+.2%}]."
        )
    else:
        print(f"{path.stem}: original metrics verified.")


if __name__ == "__main__":
    chunks, digest, _ = load_dataset(Settings().data_dir)
    for name in ("baseline", "development", "holdout", "replication"):
        verify(ROOT / "reports" / "advanced" / f"{name}.json", digest, {c.id for c in chunks})
