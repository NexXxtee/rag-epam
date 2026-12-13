"""Paired evaluation of the context that the live Orbit pipeline sends to Qwen."""

import argparse
import hashlib
import json
import random
import statistics
import sys
from collections import Counter
from dataclasses import replace
from datetime import UTC, datetime
from pathlib import Path

from orbit_rag.config import ROOT, AppError, Settings
from orbit_rag.dataset import load_dataset
from orbit_rag.pipeline import retrieve
from orbit_rag.store import IndexStore

SPLITS = {
    "development": ("evaluation.jsonl", "advanced/development.jsonl"),
    "holdout": ("advanced/holdout.jsonl",),
    "replication": ("advanced/replication.jsonl",),
}
# The first profile is the pre-registered primary comparison.
PROFILES = [(4, 0.40, 3), (2, 0.40, 1), (6, 0.40, 1), (4, 0.50, 1)]
POLICIES = ("baseline", "focused")
SEED = 42
DRAWS = 10_000


def read_cases(split, data_dir):
    valid = {c.id for c in load_dataset(data_dir)[0]}
    cases = []
    for name in SPLITS[split]:
        for line in (ROOT / "data" / name).read_text(encoding="utf-8").splitlines():
            case = json.loads(line)
            gold = case["expected_chunks"]
            kind = ("unsupported", "single", "compound")[min(len(gold), 2)]
            if (
                len(set(gold)) != len(gold)
                or not set(gold) <= valid
                or bool(gold) != case["answerable"]
                or case.get("kind", kind) != kind
            ):
                raise AppError(f"Invalid evidence labels for {case['id']}")
            cases.append(
                {k: case[k] for k in ("id", "question", "expected_chunks")} | {"kind": kind}
            )
    for key in ("id", "question"):
        if len({case[key] for case in cases}) != len(cases):
            raise AppError(f"Duplicate benchmark {key}")
    return cases


def score(gold, selected):
    """A missed answerable query contributes zero to both macro averages."""
    expected, found = set(gold), set(selected)
    if not expected:
        raise ValueError("Unsupported queries have a separate empty-context measure")
    overlap = len(expected & found)
    return {
        "precision": overlap / len(found) if found else 0.0,
        "recall": overlap / len(expected),
        "complete": float(expected <= found),
    }


def per_query(case, runs):
    values = [score(case["expected_chunks"], run["ids"]) for run in runs]
    return {k: statistics.mean(row[k] for row in values) for k in values[0]}


def summarize(cases, observations, policy):
    rows = []
    times, negative, sizes, unstable = [], [], [], []
    for case in cases:
        case_runs = observations[case["id"]][policy]
        times.extend(run["ms"] for run in case_runs)
        unstable.append(len({tuple(run["ids"]) for run in case_runs}) > 1)
        if case["kind"] == "unsupported":
            negative.extend(not run["ids"] for run in case_runs)
        else:
            sizes.extend(len(run["ids"]) for run in case_runs)
            rows.append({"kind": case["kind"], **per_query(case, case_runs)})
    return {
        "precision": statistics.mean(row["precision"] for row in rows),
        "recall": statistics.mean(row["recall"] for row in rows),
        "compound_complete": statistics.mean(
            row["complete"] for row in rows if row["kind"] == "compound"
        ),
        "empty_negative": statistics.mean(negative),
        "chunks": statistics.mean(sizes),
        "median_ms": statistics.median(times),
        "unstable_queries": sum(unstable),
    }


def paired_interval(cases, observations, policy):
    """Sample question pairs within each stratum, never individual repeated passes."""
    strata = {"single": [], "compound": []}
    for case in cases:
        if case["kind"] in strata:
            groups = observations[case["id"]]
            strata[case["kind"]].append(
                tuple(per_query(case, groups[p])["precision"] for p in ("baseline", policy))
            )
    rng = random.Random(SEED)
    increases = []
    for _ in range(DRAWS):
        before = after = 0.0
        for pairs in strata.values():
            for first, second in rng.choices(pairs, k=len(pairs)):
                before += first
                after += second
        if before == 0:
            raise AppError("Relative gain is undefined for a zero bootstrap baseline")
        increases.append(after / before - 1)
    increases.sort()
    return [increases[int(DRAWS * q)] for q in (0.025, 0.975)]


def measure(settings, cases, policies, profile):
    k, floor, repeats = profile
    observations = {case["id"]: {p: [] for p in policies} for case in cases}
    for turn in range(repeats):
        for index, case in enumerate(cases):
            # Alternate order to reduce warm-cache and execution-order bias.
            order = policies if (turn + index) % 2 == 0 else policies[::-1]
            for policy in order:
                arm = replace(settings, top_k=k, min_score=floor, retrieval_mode=policy)
                result = retrieve(case["question"], arm)
                observations[case["id"]][policy].append(
                    {
                        "ids": [item["id"] for item in result["sources"]],
                        "scores": [round(item["score"], 6) for item in result["sources"]],
                        "ms": round(result["retrieval_seconds"] * 1000, 2),
                    }
                )
        print(f"k={k} floor={floor:.2f} pass {turn + 1}/{repeats} done", flush=True)
    metrics = {p: summarize(cases, observations, p) for p in policies}
    base = metrics["baseline"]
    for name, row in metrics.items():
        if name != "baseline":
            row["relative_gain"] = row["precision"] / base["precision"] - 1
            row["precision_change"] = row["precision"] - base["precision"]
            row["recall_change"] = row["recall"] - base["recall"]
            if profile == PROFILES[0]:
                row["gain_interval"] = paired_interval(cases, observations, name)
    return {"k": k, "floor": floor, "passes": repeats, "metrics": metrics, "runs": observations}


def markdown(report, raw_name):
    counts = Counter(case["kind"] for case in report["cases"])
    lines = [
        f"# Orbit retrieval | {report['split']}",
        "",
        f"Measured {report['utc']}. [Raw observations]({raw_name}).",
        "",
        f"{counts['single']} single, {counts['compound']} compound and "
        f"{counts['unsupported']} unsupported questions. Each query has equal weight.",
        "",
        "| k | Floor | Passes | Policy | Precision | Relative gain | Recall | "
        "Compound complete | Empty on unsupported | Chunks | Median ms | Unstable |",
        "|---:|---:|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for result in report["profiles"]:
        for policy, m in result["metrics"].items():
            lift = f"{m['relative_gain']:+.1%}" if "relative_gain" in m else "—"
            lines.append(
                f"| {result['k']} | {result['floor']:.2f} | {result['passes']} | {policy} "
                f"| {m['precision']:.2%} | {lift} | {m['recall']:.2%} "
                f"| {m['compound_complete']:.2%} | {m['empty_negative']:.2%} "
                f"| {m['chunks']:.2f} | {m['median_ms']:.1f} | {m['unstable_queries']} |"
            )
    primary = report["profiles"][0]
    lines += [
        "",
        "Precision, recall and context size use answerable queries. Empty-context rate uses "
        "unsupported questions. Median retrieval time includes all requests, excluding generation. "
        "Unstable counts questions with different ordered context IDs across passes. "
        "Single-pass profiles cannot estimate stability.",
        "",
        "## Primary comparison",
        "",
    ]
    for policy, m in primary["metrics"].items():
        if "gain_interval" in m:
            low, high = m["gain_interval"]
            lines += [
                f"- **{policy}** changes precision by {100 * m['precision_change']:+.2f} "
                f"percentage points and recall by {100 * m['recall_change']:+.2f} points. "
                f"Relative precision gain is {m['relative_gain']:+.2%} "
                f"(paired 95% interval {low:+.2%} to {high:+.2%})."
            ]
    if len(primary["metrics"]) == 1:
        lines.append("Baseline only. The comparison requires a second policy.")
    lines += [
        "",
        "## Evidence by question",
        "",
        "The table shows selected chunk IDs for the first pass at default settings. "
        "The raw file records every pass, cosine score and retrieval time.",
        "",
        "| ID | Question | Required | " + " | ".join(primary["metrics"]) + " |",
        "|---|---|---|" + "---|" * len(primary["metrics"]),
    ]
    for case in report["cases"]:
        cells = [case["id"], case["question"], ", ".join(case["expected_chunks"]) or "—"]
        for runs in primary["runs"][case["id"]].values():
            cells.append(", ".join(runs[0]["ids"]) or "—")
        lines.append("| " + " | ".join(cells) + " |")
    return "\n".join(lines) + "\n"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--split", choices=SPLITS, required=True)
    parser.add_argument("--policies", choices=POLICIES, nargs="+", default=POLICIES)
    parser.add_argument("--output", type=Path, required=True, help="Report path without extension")
    args = parser.parse_args()
    if args.policies[0] != "baseline" or len(set(args.policies)) != len(args.policies):
        parser.error("Specify baseline first, followed by unique alternatives")
    settings = Settings.from_env()
    cases = read_cases(args.split, settings.data_dir)
    with IndexStore(settings.db_path) as store:
        index = store.manifest()
    profiles = PROFILES[:1] if args.split == "replication" else PROFILES
    report = {
        "split": args.split,
        "utc": datetime.now(UTC).isoformat(timespec="seconds"),
        "index": index,
        "case_hash": hashlib.sha256(json.dumps(cases, sort_keys=True).encode()).hexdigest(),
        "bootstrap": {"draws": DRAWS, "seed": SEED},
        "cases": cases,
        "profiles": [measure(settings, cases, args.policies, profile) for profile in profiles],
    }
    with IndexStore(settings.db_path) as store:
        if store.manifest() != index:
            raise AppError("Index changed during evaluation. Repeat the benchmark.")
    raw = args.output.with_suffix(".json")
    raw.parent.mkdir(parents=True, exist_ok=True)
    raw.write_text(json.dumps(report, separators=(",", ":")) + "\n", encoding="utf-8")
    summary = markdown(report, raw.name)
    args.output.with_suffix(".md").write_text(summary, encoding="utf-8")
    print(summary.split("## Evidence")[0])


if __name__ == "__main__":
    try:
        main()
    except (AppError, OSError) as exc:
        sys.exit(str(exc))
