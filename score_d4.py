#!/usr/bin/env python3
"""D4 Scoring Script: Cross-Turn Non-Adjacent Contradiction Detection.

Usage:
    python score_d4.py --model <model_name> --output results.json

Expected model interface:
    model.detect(conversation: List[Dict]) -> List[Dict]
    # Returns list of flagged pairs: [{"anchor": int, "contradiction": int, "explanation": str}]
"""

import json
import argparse
from pathlib import Path
from typing import Callable, Dict, List


def score_d4(
    model_detect: Callable[[List[Dict]], List[Dict]],
    benchmark_dir: Path = Path("benchmarks/D4"),
) -> Dict:
    files = sorted(benchmark_dir.glob("test_*.json"))
    results = {}

    for filepath in files:
        with open(filepath) as f:
            data = json.load(f)

        contra_type = data["contradiction_type"]
        gap_correct = {}
        gap_total = {}
        false_positives = 0
        total_distractors = 0

        for case in data["test_cases"]:
            conversation = case["conversation"]
            gap = case["gap_size"]
            expected_anchor = case["anchor_turn"]
            expected_contra = case["contradiction_turn"]

            flagged = model_detect(conversation)

            # Count correct detection
            detected = any(
                f["anchor"] == expected_anchor and f["contradiction"] == expected_contra
                for f in flagged
            )

            gap_total[gap] = gap_total.get(gap, 0) + 1
            if detected:
                gap_correct[gap] = gap_correct.get(gap, 0) + 1

            # Count false positives (flagged distractors)
            distractor_turns = [
                t["turn"] for t in conversation if t.get("role") == "distractor"
            ]
            for f in flagged:
                if f["contradiction"] in distractor_turns:
                    false_positives += 1
                total_distractors += 1

        # Compute per-gap detection rates
        gap_rates = {}
        for gap in gap_total:
            gap_rates[gap] = gap_correct.get(gap, 0) / gap_total[gap]

        overall_correct = sum(gap_correct.values())
        overall_total = sum(gap_total.values())

        results[contra_type] = {
            "detection_rate": overall_correct / overall_total if overall_total else 0.0,
            "gap_detection_rates": gap_rates,
            "false_positive_rate": false_positives / total_distractors if total_distractors else 0.0,
            "total_cases": overall_total,
        }

    # Aggregate
    all_rates = [r["detection_rate"] for r in results.values()]
    avg_rate = sum(all_rates) / len(all_rates) if all_rates else 0.0

    return {
        "benchmark": "D4",
        "contradiction_type_results": results,
        "average_detection_rate": avg_rate,
        "contradiction_types_tested": list(results.keys()),
    }


def dummy_detector(conversation: List[Dict]) -> List[Dict]:
    """Placeholder: replace with actual detection system."""
    # Naive: flag any pair where both mention "Redis" and one has negation
    # In real evaluation, this would run NLI / embedding / rule-based detection
    return []


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Score D4 benchmark")
    parser.add_argument("--output", default="d4_results.json", help="Output JSON path")
    args = parser.parse_args()

    result = score_d4(dummy_detector)

    with open(args.output, "w") as f:
        json.dump(result, f, indent=2)

    print(f"D4 Results written to {args.output}")
    print(f"  Average Detection Rate: {result['average_detection_rate']:.3f}")
    for ctype, res in result["contradiction_type_results"].items():
        print(f"  {ctype:25s}: {res['detection_rate']:.3f}  FP={res['false_positive_rate']:.3f}")
