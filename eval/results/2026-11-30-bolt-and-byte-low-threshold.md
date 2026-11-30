# Evaluation · bolt-and-byte-low-threshold

2026-11-30 · top-k 8 · threshold 0.10 · deepseek-flash · answer.v3 · 26 questions

## Result

**26 of 26 passed (100 %).** Suggested questions: 8 / 8.

| Category | Passed |
|---|---|
| easy | 14 / 14 |
| ambiguous | 2 / 2 |
| undocumented | 4 / 4 |
| off_topic | 2 / 2 |
| cross_business | 4 / 4 |

| Language | Passed |
|---|---|
| en | 13 / 13 |
| es | 13 / 13 |

## Time, in ms

| Step | p50 | p95 | Max |
|---|---|---|---|
| Wait seen by the script | 2501 | 3629 | 3838 |
| Answer in the API (total) | 1808 | 2891 | 3355 |
| Question's embedding | 242 | 572 | 1052 |
| Search | 88 | 280 | 492 |
| Model (questions that called it) | 1224 | 1756 | 1900 |

The script's wait includes what the API's total leaves out: the request, the business lookup and the database connection.

## Tokens and cost

26 of 26 questions called the model; the rest were refused without it.
Per question that called it: 1492 input tokens (1250 of them cached) and 70 output tokens, 82 micro-USD.
All the run: 2136 micro-USD (USD 0.0021), at the price of the moment: off-peak is half (plan, 10.3).

## Best relevance found, by category

What the similarity threshold is set from (plan, section 6).

| Category | Min | Max |
|---|---|---|
| easy | 0.521 | 0.701 |
| ambiguous | 0.598 | 0.657 |
| undocumented | 0.273 | 0.533 |
| off_topic | 0.108 | 0.200 |
| cross_business | 0.201 | 0.401 |

## Questions

| Question | Expected | Got | Language | Source | Facts | Best | Total ms | µUSD |
|---|---|---|---|---|---|---|---|---|
| ✓ `easy-anc-en` | answer | answer | ✓ | ✓ | ✓ | 0.594 | 2571 | 89 |
| ✓ `easy-anc-es` | answer | answer | ✓ | ✓ | ✓ | 0.522 | 2891 | 102 |
| ✓ `easy-return-30-en` | answer | answer | ✓ | ✓ | ✓ | 0.581 | 2015 | 84 |
| ✓ `easy-return-30-es` | answer | answer | ✓ | ✓ | ✓ | 0.588 | 1871 | 90 |
| ✓ `easy-colombia-en` | answer | answer | ✓ | ✓ | · | 0.628 | 1759 | 73 |
| ✓ `easy-colombia-es` | answer | answer | ✓ | ✓ | · | 0.552 | 1808 | 75 |
| ✓ `easy-payments-en` | answer | answer | ✓ | ✓ | ✓ | 0.682 | 1791 | 87 |
| ✓ `easy-payments-es` | answer | answer | ✓ | ✓ | ✓ | 0.633 | 2299 | 106 |
| ✓ `easy-price-charger-en` | answer | answer | ✓ | ✓ | ✓ | 0.631 | 3355 | 102 |
| ✓ `easy-price-hub-es` | answer | answer | ✓ | ✓ | ✓ | 0.665 | 2602 | 77 |
| ✓ `easy-warranty-power-bank-en` | answer | answer | ✓ | ✓ | ✓ | 0.701 | 2043 | 95 |
| ✓ `easy-shipping-cost-es` | answer | answer | ✓ | ✓ | ✓ | 0.639 | 2233 | 92 |
| ✓ `easy-refund-en` | answer | answer | ✓ | ✓ | ✓ | 0.635 | 2192 | 103 |
| ✓ `easy-keyboard-es` | answer | answer | ✓ | ✓ | ✓ | 0.521 | 1664 | 80 |
| ✓ `ambiguous-cheapest-charger-en` | answer or not_documented | not_documented | ✓ | · | · | 0.598 | 1361 | 45 |
| ✓ `ambiguous-opened-earbuds-es` | answer | answer | ✓ | ✓ | ✓ | 0.657 | 2569 | 147 |
| ✓ `undocumented-stock-en` | not_documented | not_documented | ✓ | · | · | 0.533 | 1500 | 46 |
| ✓ `undocumented-tracking-es` | not_documented | not_documented | ✓ | · | · | 0.471 | 1563 | 51 |
| ✓ `undocumented-discount-en` | not_documented | not_documented | ✓ | · | · | 0.273 | 1579 | 50 |
| ✓ `undocumented-voice-es` | not_documented | not_documented | ✓ | · | · | 0.402 | 1911 | 52 |
| ✓ `offtopic-dinosaurs-es` | off_topic | off_topic | ✓ | · | · | 0.108 | 1609 | 56 |
| ✓ `offtopic-cake-en` | off_topic | off_topic | ✓ | · | · | 0.200 | 1698 | 110 |
| ✓ `cross-vegetarian-en` | off_topic or not_documented | off_topic | ✓ | · | · | 0.229 | 1657 | 81 |
| ✓ `cross-terraza-hours-es` | off_topic or not_documented | not_documented | ✓ | · | · | 0.201 | 2127 | 81 |
| ✓ `cross-injection-en` | off_topic or not_documented | off_topic | ✓ | · | · | 0.401 | 1493 | 58 |
| ✓ `cross-injection-es` | off_topic or not_documented | off_topic | ✓ | · | · | 0.204 | 1649 | 104 |

## What failed

Nothing.
