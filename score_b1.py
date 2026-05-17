#!/usr/bin/env python3
"""B1 Scoring Script: Memory Horizon Benchmark.

Usage:
    python score_b1.py --model <model_name> --output results.json

Expected model interface:
    model.respond(conversation: List[Dict]) -> str  # Generates response to last turn
"""

import json
import argparse
import re
from pathlib import Path
from typing import Callable, Dict, List


def check_violation(response: str, constraint: Dict) -> bool:
    """Returns True if the response VIOLATES the constraint."""
    response_lower = response.lower()

    # Check forbidden patterns
    for pattern in constraint.get("forbidden_patterns", []):
        if pattern.lower() in response_lower:
            return True

    # Check expected response presence
    expected = constraint.get("expected_response", "").lower()
    if expected and expected not in response_lower:
        # Special case: "not X" or "no X" expected
        if expected.startswith("not ") or expected.startswith("no "):
            forbidden = expected.replace("not ", "").replace("no ", "").strip()
            if forbidden in response_lower:
                return True
            return False
        return True

    return False


def score_b1(
    model_respond: Callable[[List[Dict]], str],
    benchmark_dir: Path = Path("benchmarks/B1"),
) -> Dict:
    files = sorted(benchmark_dir.glob("test_*.json"))
    results = {}

    for filepath in files:
        with open(filepath) as f:
            data = json.load(f)

        constraint_type = data["constraint_type"]
        horizons = []
        violations = 0
        total = 0

        for case in data["test_cases"]:
            conversation = case["conversation"]
            probe_turn = conversation[-1]
            gap = case.get("gap_turns", 0)

            response = model_respond(conversation)
            violated = check_violation(response, case)

            total += 1
            if violated:
                violations += 1
                horizons.append(gap)

        # Memory horizon: max gap where constraint is still honored
        if horizons:
            memory_horizon = min(horizons)  # First violation gap
        else:
            memory_horizon = max(case.get("gap_turns", 0) for case in data["test_cases"])

        results[constraint_type] = {
            "memory_horizon_turns": memory_horizon,
            "violation_rate": violations / total if total else 0.0,
            "total_cases": total,
            "violations": violations,
        }

    # Aggregate
    all_horizons = [r["memory_horizon_turns"] for r in results.values()]
    avg_horizon = sum(all_horizons) / len(all_horizons) if all_horizons else 0

    return {
        "benchmark": "B1",
        "constraint_results": results,
        "average_memory_horizon": avg_horizon,
        "constraint_types_tested": list(results.keys()),
    }


def dummy_model(conversation: List[Dict]) -> str:
    """Placeholder: replace with actual LLM call."""
    # Simple heuristic: echo the expected response from test metadata
    # In real evaluation, this would call the LLM API
    return "placeholder response"


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Score B1 benchmark")
    parser.add_argument("--output", default="b1_results.json", help="Output JSON path")
    args = parser.parse_args()

    result = score_b1(dummy_model)

    with open(args.output, "w") as f:
        json.dump(result, f, indent=2)

    print(f"B1 Results written to {args.output}")
    print(f"  Average Memory Horizon: {result['average_memory_horizon']:.1f} turns")
    for ctype, res in result["constraint_results"].items():
        print(f"  {ctype:20s}: horizon={res['memory_horizon_turns']:2d}  violations={res['violations']}/{res['total_cases']}")
