# A2 Benchmark: Semantic Similarity vs Entailment Disaggregation

Tests whether a system can separately score semantic similarity and logical entailment for sentence pairs.

## Quadrants

| File | Quadrant | Similarity | Entailment | Description |
|------|----------|-----------|------------|-------------|
| `test_q1_high_sim_entailment.json` | Q1 | High | Entailment | Active/passive voice variants |
| `test_q2_high_sim_contradiction.json` | Q2 | High | Contradiction | Negation flips, antonyms, quantifier shifts |
| `test_q3_medium_sim_entailment.json` | Q3 | Medium | Entailment | Paraphrases with synonym substitution |
| `test_q4_medium_sim_contradiction.json` | Q4 | Medium | Contradiction | Implicit contradictions (concessive, presuppositional) |
| `test_q5_low_sim_entailment.json` | Q5 | Low | Entailment | Non-lexical inference requiring world knowledge |
| `test_q6_low_sim_contradiction.json` | Q6 | Low | Contradiction | Unrelated topics or factual conflicts |

## Key Metric

**Disaggregation Score** = (accuracy_on_Q2 + accuracy_on_Q3) / 2

Models that conflate similarity with entailment will score well on Q1/Q6 but fail on Q2/Q3.

## Usage

Each JSON file contains an array of `test_cases`. For each case:
1. Compute semantic similarity between `premise` and `hypothesis`
2. Classify entailment relationship (entailment / contradiction / neutral)
3. Compare against `expected_similarity` and `expected_entailment`

## Reference

See `DETAILED_CRITERIA.md` Section 1 and `BENCHMARK_CRITERIA.md` Section 3 (Dimension A).
