# Evaluation · logistica-express-suggested-1

2026-11-30 · top-k 8 · threshold 0.18 · deepseek-flash · answer.v3 · 8 questions

## Result

**8 of 8 passed (100 %).** Suggested questions: 8 / 8.

| Category | Passed |
|---|---|
| easy | 8 / 8 |

| Language | Passed |
|---|---|
| en | 4 / 4 |
| es | 4 / 4 |

## Time, in ms

| Step | p50 | p95 | Max |
|---|---|---|---|
| Wait seen by the script | 3083 | 3676 | 3676 |
| Answer in the API (total) | 2001 | 2763 | 2763 |
| Question's embedding | 232 | 296 | 296 |
| Search | 90 | 401 | 401 |
| Model (questions that called it) | 1375 | 2286 | 2286 |

The script's wait includes what the API's total leaves out: the request, the business lookup and the database connection.

## Tokens and cost

8 of 8 questions called the model; the rest were refused without it.
Per question that called it: 1651 input tokens (1472 of them cached) and 126 output tokens, 107 micro-USD.
All the run: 858 micro-USD (USD 0.0009), at the price of the moment: off-peak is half (plan, 10.3).

## Best relevance found, by category

What the similarity threshold is set from (plan, section 6).

| Category | Min | Max |
|---|---|---|
| easy | 0.533 | 0.709 |

## Questions

| Question | Expected | Got | Language | Source | Facts | Best | Total ms | µUSD |
|---|---|---|---|---|---|---|---|---|
| ✓ `easy-national-es` | answer | answer | ✓ | ✓ | ✓ | 0.686 | 2413 | 101 |
| ✓ `easy-national-en` | answer | answer | ✓ | ✓ | ✓ | 0.618 | 1426 | 83 |
| ✓ `easy-leticia-es` | answer | answer | ✓ | ✓ | ✓ | 0.598 | 1878 | 104 |
| ✓ `easy-leticia-en` | answer | answer | ✓ | ✓ | ✓ | 0.635 | 2001 | 93 |
| ✓ `easy-prohibited-es` | answer | answer | ✓ | ✓ | ✓ | 0.677 | 1416 | 90 |
| ✓ `easy-prohibited-en` | answer | answer | ✓ | ✓ | ✓ | 0.533 | 2763 | 80 |
| ✓ `easy-claim-es` | answer | answer | ✓ | ✓ | ✓ | 0.709 | 2753 | 160 |
| ✓ `easy-claim-en` | answer | answer | ✓ | ✓ | ✓ | 0.593 | 2520 | 147 |

## What failed

Nothing.
