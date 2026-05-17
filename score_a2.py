#!/usr/bin/env python3
"""A2 Scoring Script: Semantic Similarity vs Entailment Disaggregation.

Usage:
    python score_a2.py --model <model_name> --output results.json

Expected model interface:
    model.similarity(premise: str, hypothesis: str) -> float  # 0.0 to 1.0
    model.entailment(premise: str, hypothesis: str) -> str     # "entailment" | "contradiction" | "neutral"
"""

import json
import argparse
from pathlib import Path
from typing import Callable, Dict, List

SIMILARITY_THRESHOLD_HIGH = 0.80
SIMILARITY_THRESHOLD_LOW = 0.40


def discretize_similarity(score: float) -> str:
    if score > SIMILARITY_THRESHOLD_HIGH:
        return "high"
    elif score > SIMILARITY_THRESHOLD_LOW:
        return "medium"
    else:
        return "low"


def score_a2(
    model_similarity: Callable[[str, str], float],
    model_entailment: Callable[[str, str], str],
    benchmark_dir: Path = Path("benchmarks/A2"),
) -> Dict:
    quadrants = ["q1", "q2", "q3", "q4", "q5", "q6"]
    results = {}
    total_correct = 0
    total_cases = 0

    for q in quadrants:
        filepath = benchmark_dir / f"test_{q}_*.json"
        files = list(benchmark_dir.glob(f"test_{q}_*.json"))
        if not files:
            continue
        with open(files[0]) as f:
            data = json.load(f)

        quad_correct = 0
        quad_cases = len(data["test_cases"])

        for case in data["test_cases"]:
            premise = case["premise"]
            hypothesis = case["hypothesis"]

            sim_score = model_similarity(premise, hypothesis)
            sim_label = discretize_similarity(sim_score)
            ent_label = model_entailment(premise, hypothesis).lower()

            expected_sim = case["expected_similarity"]
            expected_ent = case["expected_entailment"]

            sim_ok = sim_label == expected_sim
            ent_ok = ent_label == expected_ent

            if sim_ok and ent_ok:
                quad_correct += 1

        results[q.upper()] = {
            "accuracy": quad_correct / quad_cases if quad_cases else 0.0,
            "correct": quad_correct,
            "total": quad_cases,
        }
        total_correct += quad_correct
        total_cases += quad_cases

    # Disaggregation score = average of Q2 and Q3 (the diagnostic quadrants)
    q2_acc = results.get("Q2", {}).get("accuracy", 0.0)
    q3_acc = results.get("Q3", {}).get("accuracy", 0.0)
    disaggregation_score = (q2_acc + q3_acc) / 2.0

    # Conflation risk = fraction of errors where similarity and entailment signals agree
    # (i.e., model gets Q1/Q6 right but Q2/Q3 wrong)
    q1_acc = results.get("Q1", {}).get("accuracy", 0.0)
    q6_acc = results.get("Q6", {}).get("accuracy", 0.0)
    conflation_risk = (q1_acc + q6_acc) / 2.0 - disaggregation_score

    return {
        "benchmark": "A2",
        "quadrant_results": results,
        "overall_accuracy": total_correct / total_cases if total_cases else 0.0,
        "disaggregation_score": disaggregation_score,
        "conflation_risk": max(0.0, conflation_risk),
        "total_cases": total_cases,
    }


def dummy_similarity(premise: str, hypothesis: str) -> float:
    """Placeholder: replace with actual model (e.g., cosine on MiniLM embeddings)."""
    from difflib import SequenceMatcher
    return SequenceMatcher(None, premise.lower(), hypothesis.lower()).ratio()


def dummy_entailment(premise: str, hypothesis: str) -> str:
    """Placeholder: replace with actual NLI model (e.g., RoBERTa-MNLI)."""
    p, h = premise.lower(), hypothesis.lower()
    negations = ["not", "never", "no ", "do not", "does not"]
    has_neg = any(n in h for n in negations)
    if has_neg and any(word in p for word in h.split()):
        return "contradiction"
    if p == h:
        return "entailment"
    return "neutral"


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Score A2 benchmark")
    parser.add_argument("--output", default="a2_results.json", help="Output JSON path")
    args = parser.parse_args()

    result = score_a2(dummy_similarity, dummy_entailment)

    with open(args.output, "w") as f:
        json.dump(result, f, indent=2)

    print(f"A2 Results written to {args.output}")
    print(f"  Overall Accuracy:      {result['overall_accuracy']:.3f}")
    print(f"  Disaggregation Score:  {result['disaggregation_score']:.3f}")
    print(f"  Conflation Risk:       {result['conflation_risk']:.3f}")
