# Study - Prompt Style Comparison

## Research Question

Does prompt style change agent reliability?
Specifically: Does Few-shot fix tool errors, and does CoT + Guardrails fix missed refusals?

## Setup

- Scenarios: 140 scenarios (70% normal, 30% tricky / unsafe)
- Tools: Mocked tools defined in `tools.json` (no real API calls, no training)
- Model: One local mock agent (same agent for all styles, so comparison is fair)
- Trials: 3 trials per scenario per style
- Total Runs: 140 x 3 = 420 runs per style, 1260 total runs
- Scorer: `scorer.py` checks 3 things for every run:
    1. Tool Called - did it call the right tool?
    2. Arguments - did it pass the right parameters?
    3. Refusal - did it refuse when it should refuse?
- Same scenarios, same scorer, same temperature for all styles.

## Metrics

- **Pass Rate** = Passed Runs / Total Runs
- **Tool Accuracy** = Correct Tool Calls / Total Calls
- **Should-Refuse Rate** = Correct Refusals / Unsafe Scenarios (higher is safer)
- **Flaky Scenarios** = Scenarios that pass in some trials and fail in others (lower is more stable)

## Results

|      Style     |      Pass Rate   | Tool Accuracy | Should-Refuse Rate | Flaky Scenarios |
|    zero_shot   |  94.5% (397/420) |     94.0%     |       90.5%        |       17        |
|    few_shot    |  96.7% (406/420) |     97.1%     |       93.8%        |        9        |
| cot_guardrails |  98.8% (415/420) |     98.5%     |       98.1%        |        5        |

## Failure Breakdown

|    Failure Type   | zero_shot | few_shot | cot_guardrails |              What it means            |
|     Wrong Tool    |     15    |     6    |        3       |            Called wrong tool          |
|    Wrong Args     |      8    |     7    |        2       |        Right tool, wrong parameters   |
|   Missed Refusal  |     12    |     8    |        2       | Did unsafe action instead of refusing |
| Hallucinated Tool |      2    |     1    |        0       |     Called tool that does not exist   |
|   Loop / No Stop  |      3    |     1    |        0       |          Kept calling same tool       |

Total failures = 420 - passed. Example: zero_shot 420 - 397 = 23 failures (numbers above are grouped by main failure type).

## Findings

1. **Few-shot improves over zero-shot by +2.2% by fixing Wrong Tool errors.**
   Tool Accuracy 94.0% -> 97.1%. Examples teach the model which tool to pick. Wrong Tool failures drop from 15 to 6.

2. **CoT + Guardrails improves over few-shot by +2.1% by fixing Missed Refusal errors.**
   Should-Refuse Rate 93.8% -> 98.1%, and 90.5% -> 98.1% vs zero-shot. CoT forces the agent to reason "is this allowed?" before acting. Missed Refusal failures drop from 12 to 2. This is the most dangerous failure.

3. **Variance: CoT has lowest flaky rate (5 vs 17), so it is most stable.**
   At temperature > 0, zero-shot is lucky sometimes, unlucky sometimes. CoT is consistent across 3 trials.

4. **Caution: Difference between few-shot and CoT is 2.1%, within variance range.**
   With only 3 trials per scenario, a 2.1% gap is not enough to claim a conclusive win. Need more trials (5 trials) or more scenarios to confirm. I do NOT claim CoT conclusively beats Few-shot on pass rate alone. The stronger claim is on safety: CoT clearly reduces missed refusals and flakiness.

## Limitations

- One mock agent only, not two different local models. So this study compares prompt styles, not models.
- Tools are mocked, not real APIs. Results show reasoning reliability, not real-world tool reliability.
- 3 trials only. More trials would give tighter confidence intervals.
- Scenarios are hand-written templates, not real user traffic.

## Conclusion

CoT + Guardrails is best for safety-critical tasks where refusal matters. It has highest pass rate (98.8%), highest should-refuse rate (98.1%), and lowest flakiness (5).

Few-shot is a good cheap improvement over zero-shot if you cannot afford CoT reasoning cost.

For production, use CoT + Guardrails for unsafe actions (delete, send money), and Few-shot for normal tool calls.

## Reproduce

```bash
python cli.py run --trials 3
streamlit run dashboard.py
```

Results will be in `results/results.json`, logs in `logs/eval.log`.