# Evaluation · bolt-and-byte-suggested-1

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
| Wait seen by the script | 2942 | 3510 | 3510 |
| Answer in the API (total) | 1999 | 2795 | 2795 |
| Question's embedding | 222 | 734 | 734 |
| Search | 86 | 180 | 180 |
| Model (questions that called it) | 1304 | 1962 | 1962 |

The script's wait includes what the API's total leaves out: the request, the business lookup and the database connection.

## Tokens and cost

8 of 8 questions called the model; the rest were refused without it.
Per question that called it: 1505 input tokens (1312 of them cached) and 91 output tokens, 88 micro-USD.
All the run: 704 micro-USD (USD 0.0007), at the price of the moment: off-peak is half (plan, 10.3).

## Best relevance found, by category

What the similarity threshold is set from (plan, section 6).

| Category | Min | Max |
|---|---|---|
| easy | 0.522 | 0.682 |

## Questions

| Question | Expected | Got | Language | Source | Facts | Best | Total ms | µUSD |
|---|---|---|---|---|---|---|---|---|
| ✓ `easy-anc-en` | answer | answer | ✓ | ✓ | ✓ | 0.594 | 1978 | 89 |
| ✓ `easy-anc-es` | answer | answer | ✓ | ✓ | ✓ | 0.522 | 2437 | 100 |
| ✓ `easy-return-30-en` | answer | answer | ✓ | ✓ | ✓ | 0.581 | 1999 | 84 |
| ✓ `easy-return-30-es` | answer | answer | ✓ | ✓ | ✓ | 0.588 | 2228 | 90 |
| ✓ `easy-colombia-en` | answer | answer | ✓ | ✓ | · | 0.628 | 1309 | 73 |
| ✓ `easy-colombia-es` | answer | answer | ✓ | ✓ | · | 0.552 | 2795 | 75 |
| ✓ `easy-payments-en` | answer | answer | ✓ | ✓ | ✓ | 0.682 | 1821 | 87 |
| ✓ `easy-payments-es` | answer | answer | ✓ | ✓ | ✓ | 0.633 | 2586 | 106 |

## What failed

Nothing.
