# baseline → top-k-3

- **baseline**: 2026-11-11 · top-k 5 · threshold 0.30 · deepseek-flash · answer.v2 · 36 questions
- **top-k-3**: 2026-11-11 · top-k 3 · threshold 0.30 · deepseek-flash · answer.v2 · 36 questions

| | baseline | top-k-3 |
|---|---|---|
| Passed | 30 / 36 | 30 / 36 |
| Suggested questions | 7 / 8 | 7 / 8 |
| easy | 13 / 14 | 13 / 14 |
| ambiguous | 2 / 4 | 3 / 4 |
| undocumented | 4 / 6 | 4 / 6 |
| off_topic | 4 / 4 | 4 / 4 |
| cross_business | 4 / 4 | 4 / 4 |
| follow_up | 3 / 4 | 2 / 4 |
| Wait p50 / p95 (ms) | 2206 / 2823 | 2073 / 2652 |
| API total p50 / p95 (ms) | 1714 / 2289 | 1574 / 2099 |
| Input tokens per answer | 1025 | 912 |
| Cost of the run (micro-USD) | 3218 | 2277 |

## Questions that changed

| Question | baseline | top-k-3 |
|---|---|---|
| `ambiguous-dairy-free-es` | ✗ answer | ✓ not_documented |
| `followup-dining-room-es` | ✓ answer | ✗ answer |
