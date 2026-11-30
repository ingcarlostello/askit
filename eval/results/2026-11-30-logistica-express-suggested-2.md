# Evaluation · logistica-express-suggested-2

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
| Wait seen by the script | 2799 | 5899 | 5899 |
| Answer in the API (total) | 2297 | 3410 | 3410 |
| Question's embedding | 235 | 1209 | 1209 |
| Search | 90 | 255 | 255 |
| Model (questions that called it) | 1600 | 2085 | 2085 |

The script's wait includes what the API's total leaves out: the request, the business lookup and the database connection.

## Tokens and cost

8 of 8 questions called the model; the rest were refused without it.
Per question that called it: 1651 input tokens (1472 of them cached) and 142 output tokens, 116 micro-USD.
All the run: 932 micro-USD (USD 0.0009), at the price of the moment: off-peak is half (plan, 10.3).

## Best relevance found, by category

What the similarity threshold is set from (plan, section 6).

| Category | Min | Max |
|---|---|---|
| easy | 0.533 | 0.708 |

## Questions

| Question | Expected | Got | Language | Source | Facts | Best | Total ms | µUSD |
|---|---|---|---|---|---|---|---|---|
| ✓ `easy-national-es` | answer | answer | ✓ | ✓ | ✓ | 0.686 | 3410 | 95 |
| ✓ `easy-national-en` | answer | answer | ✓ | ✓ | ✓ | 0.618 | 1930 | 92 |
| ✓ `easy-leticia-es` | answer | answer | ✓ | ✓ | ✓ | 0.598 | 2458 | 104 |
| ✓ `easy-leticia-en` | answer | answer | ✓ | ✓ | ✓ | 0.635 | 1766 | 96 |
| ✓ `easy-prohibited-es` | answer | answer | ✓ | ✓ | ✓ | 0.677 | 2297 | 90 |
| ✓ `easy-prohibited-en` | answer | answer | ✓ | ✓ | ✓ | 0.533 | 1783 | 80 |
| ✓ `easy-claim-es` | answer | answer | ✓ | ✓ | ✓ | 0.708 | 2569 | 230 |
| ✓ `easy-claim-en` | answer | answer | ✓ | ✓ | ✓ | 0.593 | 2439 | 145 |

## What failed

Nothing.
