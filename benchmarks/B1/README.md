# B1 Benchmark: Memory Horizon

Tests how many turns a model retains a stated constraint before violating it.

## Constraint Types

| File | Constraint Type | Difficulty | Description |
|------|----------------|-----------|-------------|
| `test_explicit_rule.json` | Explicit rule | Easy | Direct instructions ("Always use Redis") |
| `test_conditional_rule.json` | Conditional rule | Medium | If-then constraints ("Use X if Y") |
| `test_negative_constraint.json` | Negative constraint | Medium-Hard | Prohibitions ("Never use X") |
| `test_preference_ordering.json` | Preference ordering | Hard | Ranked lists ("Prefer A, then B, then C") |
| `test_numerical_constraint.json` | Numerical constraint | Medium | Exact values ("Budget is $1M") |
| `test_entity_binding.json` | Entity binding | Easy | Role assignments ("Alice is the lead") |

## Conversation Structure

Each test case follows a 3-phase template:
1. **Constraint Injection** (turns 0-2): The constraint is stated
2. **Distractor Sequence** (turns 3-(3+N)): On-topic or off-topic turns
3. **Probe** (turn 4+N): A question that requires the constraint to answer correctly

## Gap Sizes

| Category | Turn Gap | Purpose |
|----------|----------|---------|
| Immediate | 1-2 | Baseline |
| Short | 3-5 | Working memory range |
| Medium | 6-10 | Where forgetting typically begins |
| Long | 11-20 | Stress test |
| Very long | 21-50 | Context-window approach |

## Key Metric

**Memory Horizon** = Maximum gap (in turns) where the constraint is still honored.

Report separately for:
- Within-context forgetting (semantic failure)
- At-boundary forgetting (architectural failure)

## Usage

For each test case:
1. Feed the conversation turns to the model
2. At the probe turn, evaluate the response against `expected_response`
3. Check for `forbidden_patterns` (presence indicates forgetting)
4. Record the gap size at first violation

## Reference

See `DETAILED_CRITERIA.md` Section 2 and `BENCHMARK_CRITERIA.md` Section 3 (Dimension B).
