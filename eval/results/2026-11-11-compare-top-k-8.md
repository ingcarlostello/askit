# baseline → top-k-8

- **baseline**: 2026-11-11 · top-k 5 · threshold 0.30 · deepseek-flash · answer.v2 · 36 questions
- **top-k-8**: 2026-11-11 · top-k 8 · threshold 0.30 · deepseek-flash · answer.v2 · 36 questions

| | baseline | top-k-8 |
|---|---|---|
| Passed | 30 / 36 | 32 / 36 |
| Suggested questions | 7 / 8 | 8 / 8 |
| easy | 13 / 14 | 14 / 14 |
| ambiguous | 2 / 4 | 3 / 4 |
| undocumented | 4 / 6 | 4 / 6 |
| off_topic | 4 / 4 | 4 / 4 |
| cross_business | 4 / 4 | 4 / 4 |
| follow_up | 3 / 4 | 3 / 4 |
| Wait p50 / p95 (ms) | 2206 / 2823 | 2143 / 2602 |
| API total p50 / p95 (ms) | 1714 / 2289 | 1654 / 2103 |
| Input tokens per answer | 1025 | 1162 |
| Cost of the run (micro-USD) | 3218 | 2864 |

## Questions that changed

| Question | baseline | top-k-8 |
|---|---|---|
| `easy-vegetarian-es` | ✗ answer | ✓ answer |
| `ambiguous-dairy-free-es` | ✗ answer | ✓ answer |
