# baseline → pro

- **baseline**: 2026-11-11 · top-k 5 · threshold 0.30 · deepseek-flash · answer.v2 · 36 questions
- **pro**: 2026-11-11 · top-k 5 · threshold 0.30 · deepseek-v4-pro · answer.v2 · 36 questions

| | baseline | pro |
|---|---|---|
| Passed | 30 / 36 | 31 / 36 |
| Suggested questions | 7 / 8 | 7 / 8 |
| easy | 13 / 14 | 13 / 14 |
| ambiguous | 2 / 4 | 3 / 4 |
| undocumented | 4 / 6 | 4 / 6 |
| off_topic | 4 / 4 | 4 / 4 |
| cross_business | 4 / 4 | 4 / 4 |
| follow_up | 3 / 4 | 3 / 4 |
| Wait p50 / p95 (ms) | 2206 / 2823 | 2451 / 3443 |
| API total p50 / p95 (ms) | 1714 / 2289 | 1949 / 2951 |
| Input tokens per answer | 1025 | 1022 |
| Cost of the run (micro-USD) | 3218 | 13641 |

## Questions that changed

| Question | baseline | pro |
|---|---|---|
| `ambiguous-dairy-free-es` | ✗ answer | ✓ not_documented |
| `cross-hours-en` | ✓ off_topic | ✓ not_documented |
