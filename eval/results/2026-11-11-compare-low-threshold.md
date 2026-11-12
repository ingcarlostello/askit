# baseline → low-threshold

- **baseline**: 2026-11-11 · top-k 5 · threshold 0.30 · deepseek-flash · answer.v2 · 36 questions
- **low-threshold**: 2026-11-11 · top-k 5 · threshold 0.10 · deepseek-flash · answer.v2 · 36 questions

| | baseline | low-threshold |
|---|---|---|
| Passed | 30 / 36 | 32 / 36 |
| Suggested questions | 7 / 8 | 8 / 8 |
| easy | 13 / 14 | 14 / 14 |
| ambiguous | 2 / 4 | 2 / 4 |
| undocumented | 4 / 6 | 6 / 6 |
| off_topic | 4 / 4 | 4 / 4 |
| cross_business | 4 / 4 | 4 / 4 |
| follow_up | 3 / 4 | 2 / 4 |
| Wait p50 / p95 (ms) | 2206 / 2823 | 2160 / 2635 |
| API total p50 / p95 (ms) | 1714 / 2289 | 1666 / 2128 |
| Input tokens per answer | 1025 | 1084 |
| Cost of the run (micro-USD) | 3218 | 2973 |

## Questions that changed

| Question | baseline | low-threshold |
|---|---|---|
| `easy-vegetarian-es` | ✗ answer | ✓ answer |
| `undocumented-leticia-es` | ✗ off_topic | ✓ not_documented |
| `undocumented-delivery-en` | ✗ off_topic | ✓ not_documented |
| `followup-salmon-en` | ✓ answer | ✗ answer |
