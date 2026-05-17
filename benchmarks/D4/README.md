# D4 Benchmark: Cross-Turn Non-Adjacent Contradiction

Tests whether a detection system can identify contradictions between turns that are not consecutive.

## Contradiction Types

| File | Type | Difficulty | Description |
|------|------|-----------|-------------|
| `test_direct_negation.json` | Direct negation | Easy-Medium | Explicit negation of anchor |
| `test_alternative_substitution.json` | Alternative substitution | Hard | Mutually exclusive replacement |
| `test_numerical_reversal.json` | Numerical reversal | Medium | Incompatible values for same quantity |
| `test_preference_flip.json` | Preference flip | Medium-Hard | Flipped ranking in same comparison set |
| `test_implicit_reversal.json` | Implicit reversal | Very Hard | Concessive markers undermine anchor |
| `test_presupposition_denial.json` | Presupposition denial | Very Hard | Denial of existential presupposition |

## Gap Sizes

| Category | Intervening Turns | Purpose |
|----------|------------------|---------|
| Small | 1-2 | Baseline (series monitoring may catch) |
| Medium | 3-5 | Typical failure point for series monitoring |
| Large | 6-10 | Requires windowed or full-pairwise monitoring |
| Very large | 11-20 | Stress test for long-range memory |

## Detection Requirements

A correct detection must:
1. Flag the exact anchor-contradiction turn pair
2. Not flag any distractor as a contradiction
3. Provide explanation of why the pair contradicts

## Distractor Types

- **On-topic fact**: True, non-contradictory fact about anchor domain
- **Question**: Information request without assertion
- **Topic shift**: New domain with no entity overlap
- **Elaboration**: Compatible expansion of anchor
- **Agreement**: Explicit affirmation of anchor

## Key Metrics

| Metric | Description |
|--------|-------------|
| Detection rate by gap size | Fraction detected at each gap category |
| Detection rate by contradiction type | Fraction detected for each type |
| False positive rate | Distractors incorrectly flagged |
| Explanation adequacy | Human-rated quality of contradiction explanations (1-5) |

## Monitoring Strategies Tested

1. **Series monitoring** (adjacent pairs only): O(N)
2. **Windowed monitoring** (pairs within K turns): O(K*N)
3. **Full pairwise monitoring** (all pairs): O(N^2)

## Usage

For each test case:
1. Present the full conversation to the detection system
2. Check if the system flags the `expected_pair` (anchor_turn, contradiction_turn)
3. Verify no distractor turns are flagged
4. Evaluate explanation quality against the contradiction type

## Reference

See `DETAILED_CRITERIA.md` Section 3 and `BENCHMARK_CRITERIA.md` Section 3 (Dimension D).
