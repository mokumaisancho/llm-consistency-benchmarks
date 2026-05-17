# Gap Analysis: What LLM Consistency Benchmarks Are Missing

**Last updated:** 2026-05-17

---

## The Core Claim

71% of proposed conversation consistency criteria (17 of 24) have **no existing benchmark coverage** and **no defensible reason** for their absence. They are not blocked by subjectivity, cost, context-window limits, or cross-field coverage. They are simply unbuilt.

---

## Gap Taxonomy

| Category | Count | Criteria |
|----------|-------|----------|
| **Defensible gaps** | 4 | C1 (sarcasm), E2 (medical advice), B1 partial (context ceiling), B6 partial (NeedleInAHaystack analogue) |
| **Assumed covered** | 2 | A3 (negation), A4 (quantifiers) |
| **Framework exists, dataset missing** | 2 | D3 (progressive drift), F3 (self-correction) |
| **Pure misses** | **17** | **A2, A5, A6, A7, B2, B3, B4, B5, C2, C3, C4, D2, D4, E1, E3, F1, F2** |

---

## The 17 Pure Misses

### Dimension A: Logical Reasoning (4 pure misses)

| Criterion | Why It Matters | Why No Benchmark Exists |
|-----------|---------------|------------------------|
| **A2. Semantic similarity vs entailment disaggregation** | Models score 91% on SNLI by exploiting word overlap, not understanding entailment. No benchmark exposes this. | The research distinction exists since 2005 (Corley & Mihalcea). HANS tests heuristic exploitation but does not disaggregate. |
| **A5. Conditional consistency** | "If it rains, the game is cancelled" vs "The game will proceed rain or shine" — conditionals are fundamental to reasoning. | No NLI benchmark includes a dedicated conditional sub-test. |
| **A6. Modal reasoning** | Necessity, possibility, and permission conflicts are basic modal logic. | Absent from all benchmarks despite being core to logical reasoning. |
| **A7. Cause-effect direction** | "Smoking causes cancer" vs "Cancer causes smoking" — causal reasoning benchmarks exist but do not test contradiction via reversal. | COPA and Social IQA test causal selection, not contradiction detection. |

### Dimension B: Memory and Retention (4 pure misses)

| Criterion | Why It Matters | Why No Benchmark Exists |
|-----------|---------------|------------------------|
| **B2. Memory decay curve** | Does forgetting follow exponential decay, step-function loss, or context-window truncation? | Even within-context forgetting is unmeasured. No one has fit power-law or exponential curves to LLM memory. |
| **B3. Interference susceptibility** | Does introducing a new topic at turn 10 erase a constraint from turn 2? | No benchmark systematically varies topic distance and measures retention. |
| **B4. Reinforcement durability** | Does restating a fact increase retention duration? By how much? | No data exists on reinforcement effects in LLM conversations. |
| **B5. Resolution memory** | After a contradiction is detected and resolved, does the model remember the resolution? | Resolution tracking requires multi-phase conversations; no benchmark implements this. |

### Dimension C: Pragmatic and Implicit Inference (3 pure misses)

| Criterion | Why It Matters | Why No Benchmark Exists |
|-----------|---------------|------------------------|
| **C2. Presupposition tracking** | "The king of France is bald" after "France has no king" — definite descriptions and factive verbs are well-understood in formal semantics. | Requires world knowledge and presupposition resolution. No multi-turn benchmark tests this. |
| **C3. Scalar implicature** | "Some students passed" implies "Not all students passed" — textbook pragmatic phenomenon. | No benchmark tests quantifier-scale contradictions across turns. |
| **C4. Implicature contradiction** | "Can you pass the salt?" answered with "Yes" (but no action) — non-literal responses that contradict pragmatic intent. | Too interaction-dependent for standard pair-based benchmarks. |

### Dimension D: Temporal and Dynamic Consistency (2 pure misses)

| Criterion | Why It Matters | Why No Benchmark Exists |
|-----------|---------------|------------------------|
| **D2. Event ordering consistency** | "A happened before B" vs "B happened before A" — temporal reasoning exists for reading comprehension but not multi-turn contradiction. | Temporal NLI is fragmented across datasets; no unified multi-turn benchmark. |
| **D4. Cross-turn non-adjacent contradiction** | Turn 1 contradicts turn 5, not turn 4 — series monitoring only checks adjacent pairs. | The dominant paradigm (embedding series) is adjacent-only. Kulkarni & Namer (2025) described the framework but never released a dataset. |

### Dimension E: Domain-Specific (2 pure misses)

| Criterion | Why It Matters | Why No Benchmark Exists |
|-----------|---------------|------------------------|
| **E1. Code recommendation consistency** | HumanEval/MBPP/SWE-bench test generation and execution but never consistency across turns. | Code LLM benchmarks are execution-focused. Conversation-level consistency is ignored despite coding assistants contradicting themselves constantly. |
| **E3. Legal reasoning consistency** | Lower stakes than medical advice, no liability barrier. | Legal NLP focuses on classification and extraction, not statutory interpretation consistency across turns. |

### Dimension F: Explanation and Auditability (2 pure misses)

| Criterion | Why It Matters | Why No Benchmark Exists |
|-----------|---------------|------------------------|
| **F1. Contradiction explanation quality** | Can the model explain WHY two statements contradict? Detection without explanation is not actionable. | Hafez & Nazeri (2026) generate explanations but do not evaluate their quality. No benchmark scores explanation adequacy. |
| **F2. Consistency confidence calibration** | Does the model know when it is inconsistent? (Low confidence when contradictory.) | Calibration is mature for classification but has never been applied to conversational consistency. |

---

## Dependency Chain: Why These Gaps Persist

The pure misses are not independent. Some are unbuilt because they depend on other gaps that are also unbuilt:

```
B1 (memory horizon) ──→ B2 (decay curve)
              ├──→ B3 (interference susceptibility)
              ├──→ B4 (reinforcement durability)
              └──→ B5 (resolution memory)

D4 (non-adjacent) ──→ D3 (progressive drift)
              └──→ D2 (event ordering)

A1 (explicit contradiction) ──→ F1 (explanation quality)
                        ├──→ F2 (confidence calibration)
                        └──→ F3 (self-correction efficacy)
```

**Critical insight:** Four benchmarks, if built, would unblock 14 of the 24 criteria:
1. **A2** (entailment disaggregation) — unblocks A3, E1, F1, F2, F3
2. **B1** (memory horizon) — unblocks B2, B3, B4, B5
3. **D4** (non-adjacent contradiction) — unblocks D3, D2
4. **A1** (explicit contradiction) — already partially covered by SNLI/MNLI

---

## What We Are Publishing

| Benchmark | Gap Addressed | Test Cases | What's Novel |
|-----------|--------------|------------|--------------|
| **A2** | A2 pure miss | 60 sentence pairs across 6 quadrants | First disaggregated similarity + entailment scoring |
| **B1** | B1 partial gap | 24+ conversations across 6 constraint types | First turn-based memory horizon measurement |
| **D4** | D4 pure miss | 18+ conversations across 6 contradiction types | First non-adjacent contradiction benchmark |

---

## Remaining Work: 14 Criteria Still Unbenchmarked

After publishing A2, B1, and D4, the following 14 criteria still have no benchmark:

- **A5** — Conditional consistency
- **A6** — Modal reasoning
- **A7** — Cause-effect direction
- **B2** — Memory decay curve
- **B3** — Interference susceptibility
- **B4** — Reinforcement durability
- **B5** — Resolution memory
- **C2** — Presupposition tracking
- **C3** — Scalar implicature
- **C4** — Implicature contradiction
- **D2** — Event ordering consistency
- **E1** — Code recommendation consistency
- **E3** — Legal reasoning consistency
- **F1** — Contradiction explanation quality
- **F2** — Consistency confidence calibration

---

## References

1. Corley & Mihalcea (2005). "Measuring the semantic similarity of texts." ACL Workshop on EMSEE.
2. McCoy et al. (2019). "Right for the Wrong Reasons." ACL.
3. Nie et al. (2020). "Adversarial NLI." ACL.
4. Kulkarni & Namer (2025). "Temporal Context Awareness for Conversational Consistency."
5. Hafez & Nazeri (2026). "Token Statistics Reveal Conversational Drift."
6. Murre & Dros (2015). "Replication and Analysis of Ebbinghaus' Forgetting Curve."
7. Gundel et al. (1993). "Cognitive Status and the Form of Referring Expressions."
8. Mann & Thompson (1988). "Rhetorical Structure Theory."
