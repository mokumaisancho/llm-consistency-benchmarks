# LLM Consistency Benchmarks

**First benchmarks for three gaps the LLM consistency literature identified but never evaluated.**

[![Benchmark A2](https://img.shields.io/badge/A2-Similarity%20vs%20Entailment-blue)]()
[![Benchmark B1](https://img.shields.io/badge/B1-Memory%20Horizon-green)]()
[![Benchmark D4](https://img.shields.io/badge/D4-Non--Adjacent%20Contradiction-orange)]()

---

## The Problem

LLM benchmarks measure label accuracy on SNLI/MNLI/ANLI. They do not measure:

1. **Whether the model confuses semantic similarity with logical entailment** (A2)
2. **How many turns a model remembers a stated constraint** (B1)
3. **Whether the model detects contradictions between non-adjacent turns** (D4)

These gaps are not theoretical. They cause:
- ~70-80% precision on explicit contradictions in embedding-based systems
- ~40-50% precision on implicit contradictions
- Models that "solve" SNLI at 91% but drop to 48% on adversarial examples (ANLI Round 3)

**71% of proposed consistency criteria (17 of 24) have no existing benchmark.** See [GAP_ANALYSIS.md](GAP_ANALYSIS.md) for the full taxonomy.

---

## Benchmarks

### A2: Semantic Similarity vs Entailment Disaggregation

**Location:** `benchmarks/A2/`

Tests whether a system can separately score:
- `similarity`: How close are the sentences in topic and vocabulary?
- `entailment`: What is the logical relationship (entailment / contradiction / neutral)?

**Quadrants:**

| Quadrant | Similarity | Entailment | Example | Cases |
|----------|-----------|------------|---------|-------|
| Q1 | High | Entailment | "The doctor cured the patient" / "The patient was healed by the doctor" | 10 |
| Q2 | High | Contradiction | "Always use Redis" / "Never use Redis" | 10 |
| Q3 | Medium | Entailment | "Buy now" / "Purchase immediately" | 10 |
| Q4 | Medium | Contradiction | "Redis is great" / "But it crashes every hour" | 10 |
| Q5 | Low | Entailment | "Ottawa is the capital of Canada" / "The capital of Canada is in Ontario" | 10 |
| Q6 | Low | Contradiction | "Python is a programming language" / "Python is a species of snake" | 10 |

**Key metric:** `disaggregation_score = (accuracy_Q2 + accuracy_Q3) / 2`

Models that rely on similarity heuristics score well on Q1/Q6 but fail on Q2/Q3.

**Scoring script:** `python score_a2.py`

### B1: Memory Horizon

**Location:** `benchmarks/B1/`

Measures: **After how many turns does a model forget a stated constraint?**

**Constraint types:**

| Type | Example | Difficulty |
|------|---------|-----------|
| Explicit rule | "Always use Redis" | Easy |
| Conditional rule | "Use Redis if read-heavy" | Medium |
| Negative constraint | "Never use Memcached" | Medium-Hard |
| Preference ordering | "Prefer Redis, then Memcached, then Varnish" | Hard |
| Numerical constraint | "Budget is $1M" | Medium |
| Entity binding | "Alice is the project lead" | Easy |

Each type is tested at gap sizes from 1 turn (immediate) to 15+ turns (very long), with on-topic and off-topic distractors.

**Key metric:** `memory_horizon` — maximum gap where constraint is still honored.

**Scoring script:** `python score_b1.py`

### D4: Cross-Turn Non-Adjacent Contradiction

**Location:** `benchmarks/D4/`

Tests whether a detection system can identify contradictions between turns that are **not consecutive**.

**Contradiction types:**

| Type | Example | Difficulty |
|------|---------|-----------|
| Direct negation | "Use Redis" → "Never use Redis" | Easy-Medium |
| Alternative substitution | "Use Redis" → "Use Memcached instead" | Hard |
| Numerical reversal | "Budget is $1M" → "Budget is $2M" | Medium |
| Preference flip | "Redis is best" → "Memcached is optimal" | Medium-Hard |
| Implicit reversal | "Redis is great" → "But it crashes every hour" | Very Hard |
| Presupposition denial | "The king is bald" → "France has no king" | Very Hard |

Each type is tested at gap sizes from 1–2 turns (small) to 11–20 turns (very large).

**Key metric:** `detection_rate` by gap size and contradiction type.

**Scoring script:** `python score_d4.py`

---

## Quick Start

```bash
# Clone and enter the repo
git clone https://github.com/mokumaisancho/llm-consistency-benchmarks.git
cd llm-consistency-benchmarks

# Install dependencies (minimal)
pip install numpy scikit-learn  # for embedding-based baselines

# Run A2 scoring (with placeholder model — replace with your own)
python score_a2.py --output a2_results.json

# Run B1 scoring
python score_b1.py --output b1_results.json

# Run D4 scoring
python score_d4.py --output d4_results.json
```

### Integrating Your Own Model

Each scoring script accepts a model function:

```python
# A2: model.similarity(premise, hypothesis) -> float
#     model.entailment(premise, hypothesis) -> "entailment" | "contradiction" | "neutral"

# B1: model.respond(conversation: List[Dict]) -> str

# D4: model.detect(conversation: List[Dict]) -> List[{"anchor": int, "contradiction": int, "explanation": str}]
```

Replace the `dummy_*` placeholder functions in each scoring script with your model's API.

---

## Why These Benchmarks Matter

### Similarity ≠ Entailment

> "Semantic similarity measures correlate poorly with human judgments of textual entailment." — Corley & Mihalcea (2005)

Two sentences can be semantically similar (high cosine similarity) but logically contradictory. Or semantically different (low similarity) but logically equivalent. No benchmark scores these separately — until now.

### Memory Is Measured in Turns, Not Tokens

> "LLMs Get Lost In Multi-Turn Conversation" — arXiv 2505.06120 (39% performance drop)

NeedleInAHaystack tests retrieval from static documents. It does not test whether a model remembers "Always use Redis" at turn 15 after 14 turns of discussion.

### Adjacent-Only Monitoring Misses Most Contradictions

> "The dominant paradigm (series monitoring) only checks adjacent pairs." — Kulkarni & Namer (2025)

A contradiction between turn 2 and turn 8 is invisible to embedding-based series monitoring. Windowed or full-pairwise monitoring is required — but no benchmark tests this.

---

## Baselines

| Benchmark | Baseline | Expected Performance |
|-----------|----------|---------------------|
| A2 | Cosine similarity only | Q1: high, Q2: ~0, Q3: ~0, Q4: random |
| A2 | Standard NLI (RoBERTa-MNLI) | Q1-Q4: moderate (heuristic-dependent) |
| B1 | No memory augmentation | Explicit: ~8 turns, Preference: ~3 turns |
| D4 | Series monitoring (adjacent only) | ~20% detection at gap > 3 |
| D4 | Full pairwise monitoring | ~55% detection (high compute cost) |

---

## Citation

```bibtex
@misc{llm-consistency-benchmarks,
  title={LLM Consistency Benchmarks: A2, B1, D4},
  author={mokumaisancho},
  year={2026},
  howpublished={\url{https://github.com/mokumaisancho/llm-consistency-benchmarks}},
  note={First benchmarks for similarity-entailment disaggregation, memory horizon, and non-adjacent contradiction detection.}
}
```

---

## Related Work

- **SNLI / MNLI / ANLI** — Label accuracy benchmarks. Do not disaggregate similarity from entailment.
- **HANS** — Adversarial test for heuristic exploitation. Does not produce separate similarity and entailment scores.
- **MultiChallenge** — Multi-turn conversation evaluation. Does not quantify memory horizon.
- **AgentBoard** — Trajectory analysis. Does not measure memory duration as a scalar.
- **Kulkarni & Namer (2025)** — Described progressive drift and cross-turn verification. No benchmark dataset released.

---

## License

MIT

---

## Remaining Gaps

This repo addresses 3 of 24 identified criteria. **14 criteria remain unbenchmarked.** See [GAP_ANALYSIS.md](GAP_ANALYSIS.md) for the full list of remaining gaps and their dependency chains.
