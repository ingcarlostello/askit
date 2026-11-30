# Evaluation · logistica-express-suggested-3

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
| Wait seen by the script | 2227 | 3280 | 3280 |
| Answer in the API (total) | 1743 | 2764 | 2764 |
| Question's embedding | 235 | 441 | 441 |
| Search | 91 | 113 | 113 |
| Model (questions that called it) | 1223 | 2285 | 2285 |

The script's wait includes what the API's total leaves out: the request, the business lookup and the database connection.

## Tokens and cost

8 of 8 questions called the model; the rest were refused without it.
Per question that called it: 1651 input tokens (1472 of them cached) and 126 output tokens, 107 micro-USD.
All the run: 857 micro-USD (USD 0.0009), at the price of the moment: off-peak is half (plan, 10.3).

## Best relevance found, by category

What the similarity threshold is set from (plan, section 6).

| Category | Min | Max |
|---|---|---|
| easy | 0.533 | 0.709 |

## Questions

| Question | Expected | Got | Language | Source | Facts | Best | Total ms | µUSD |
|---|---|---|---|---|---|---|---|---|
| ✓ `easy-national-es` | answer | answer | ✓ | ✓ | ✓ | 0.686 | 1509 | 93 |
| ✓ `easy-national-en` | answer | answer | ✓ | ✓ | ✓ | 0.618 | 1527 | 83 |
| ✓ `easy-leticia-es` | answer | answer | ✓ | ✓ | ✓ | 0.598 | 1853 | 110 |
| ✓ `easy-leticia-en` | answer | answer | ✓ | ✓ | ✓ | 0.635 | 2152 | 96 |
| ✓ `easy-prohibited-es` | answer | answer | ✓ | ✓ | ✓ | 0.677 | 1727 | 90 |
| ✓ `easy-prohibited-en` | answer | answer | ✓ | ✓ | ✓ | 0.533 | 1743 | 80 |
| ✓ `easy-claim-es` | answer | answer | ✓ | ✓ | ✓ | 0.709 | 2764 | 160 |
| ✓ `easy-claim-en` | answer | answer | ✓ | ✓ | ✓ | 0.593 | 2494 | 145 |

## What failed

Nothing.
