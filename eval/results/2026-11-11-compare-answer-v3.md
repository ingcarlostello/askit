# calibrated → answer-v3

- **calibrated**: 2026-11-11 · top-k 8 · threshold 0.18 · deepseek-flash · answer.v2 · 36 questions
- **answer-v3**: 2026-11-11 · top-k 8 · threshold 0.18 · deepseek-flash · answer.v3 · 36 questions

| | calibrated | answer-v3 |
|---|---|---|
| Passed | 34 / 36 | 35 / 36 |
| Suggested questions | 8 / 8 | 8 / 8 |
| easy | 14 / 14 | 14 / 14 |
| ambiguous | 3 / 4 | 4 / 4 |
| undocumented | 6 / 6 | 6 / 6 |
| off_topic | 4 / 4 | 4 / 4 |
| cross_business | 4 / 4 | 4 / 4 |
| follow_up | 3 / 4 | 3 / 4 |
| Wait p50 / p95 (ms) | 2114 / 2710 | 2200 / 2868 |
| API total p50 / p95 (ms) | 1621 / 2216 | 1713 / 2350 |
| Input tokens per answer | 1304 | 1516 |
| Cost of the run (micro-USD) | 2970 | 5947 |

## Questions that changed

| Question | calibrated | answer-v3 |
|---|---|---|
| `ambiguous-cheapest-en` | ✗ answer | ✓ not_documented |
