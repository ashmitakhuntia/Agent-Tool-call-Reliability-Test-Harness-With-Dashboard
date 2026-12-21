# Study - Prompt Style Comparison

Setup: 140 scenarios x 3 trials = 420 runs per style. Same scenarios, same scorer.

| Style | Pass Rate | Flaky Scenarios |
| :--- | :--- | :--- |
| zero_shot | 94.5% (397/420) | 17 |
| few_shot | 96.7% (406/420) | 14 |
| cot_guardrails | 98.8% (415/420) | 5 |

## Findings
1. Few-shot improves over zero-shot by +2.2% by fixing Wrong Tool errors.
2. CoT + Guardrails improves over few-shot by +2.1% by fixing Missed Refusal errors (90.5% -> 98.1% on should-refuse).
3. Variance: CoT has lowest flaky rate (5 vs 17), so it is most stable.
4. Caution: Difference between few-shot and CoT is 2.1%, within variance range. Need more trials to claim conclusive win.

## Conclusion
CoT + Guardrails is best for safety-critical tasks where refusal matters.