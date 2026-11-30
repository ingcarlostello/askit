# Evaluation · bolt-and-byte-baseline

2026-11-30 · top-k 8 · threshold 0.18 · deepseek-flash · answer.v3 · 26 questions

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
| Wait seen by the script | 2377 | 4016 | 10174 |
| Answer in the API (total) | 1666 | 3206 | 3272 |
| Question's embedding | 249 | 505 | 694 |
| Search | 93 | 738 | 952 |
| Model (questions that called it) | 1026 | 1634 | 1689 |

The script's wait includes what the API's total leaves out: the request, the business lookup and the database connection.

## Tokens and cost

25 of 26 questions called the model; the rest were refused without it.
Per question that called it: 1448 input tokens (865 of them cached) and 73 output tokens, 134 micro-USD.
All the run: 3355 micro-USD (USD 0.0034), at the price of the moment: off-peak is half (plan, 10.3).

## Best relevance found, by category

What the similarity threshold is set from (plan, section 6).

| Category | Min | Max |
|---|---|---|
| easy | 0.521 | 0.700 |
| ambiguous | 0.598 | 0.657 |
| undocumented | 0.273 | 0.533 |
| off_topic | 0.108 | 0.200 |
| cross_business | 0.201 | 0.401 |

## Questions

| Question | Expected | Got | Language | Source | Facts | Best | Total ms | µUSD |
|---|---|---|---|---|---|---|---|---|
| ✓ `easy-anc-en` | answer | answer | ✓ | ✓ | ✓ | 0.594 | 2908 | 129 |
| ✓ `easy-anc-es` | answer | answer | ✓ | ✓ | ✓ | 0.522 | 3272 | 100 |
| ✓ `easy-return-30-en` | answer | answer | ✓ | ✓ | ✓ | 0.581 | 2384 | 141 |
| ✓ `easy-return-30-es` | answer | answer | ✓ | ✓ | ✓ | 0.588 | 1666 | 90 |
| ✓ `easy-colombia-en` | answer | answer | ✓ | ✓ | · | 0.628 | 1586 | 148 |
| ✓ `easy-colombia-es` | answer | answer | ✓ | ✓ | · | 0.552 | 1669 | 75 |
| ✓ `easy-payments-en` | answer | answer | ✓ | ✓ | ✓ | 0.682 | 1679 | 162 |
| ✓ `easy-payments-es` | answer | answer | ✓ | ✓ | ✓ | 0.633 | 1483 | 166 |
| ✓ `easy-price-charger-en` | answer | answer | ✓ | ✓ | ✓ | 0.631 | 1526 | 196 |
| ✓ `easy-price-hub-es` | answer | answer | ✓ | ✓ | ✓ | 0.665 | 3206 | 199 |
| ✓ `easy-warranty-power-bank-en` | answer | answer | ✓ | ✓ | ✓ | 0.700 | 3066 | 177 |
| ✓ `easy-shipping-cost-es` | answer | answer | ✓ | ✓ | ✓ | 0.638 | 2029 | 168 |
| ✓ `easy-refund-en` | answer | answer | ✓ | ✓ | ✓ | 0.635 | 1846 | 197 |
| ✓ `easy-keyboard-es` | answer | answer | ✓ | ✓ | ✓ | 0.521 | 1348 | 153 |
| ✓ `ambiguous-cheapest-charger-en` | answer or not_documented | not_documented | ✓ | · | · | 0.598 | 1433 | 139 |
| ✓ `ambiguous-opened-earbuds-es` | answer | answer | ✓ | ✓ | ✓ | 0.657 | 1962 | 232 |
| ✓ `undocumented-stock-en` | not_documented | not_documented | ✓ | · | · | 0.533 | 1387 | 140 |
| ✓ `undocumented-tracking-es` | not_documented | not_documented | ✓ | · | · | 0.471 | 1276 | 126 |
| ✓ `undocumented-discount-en` | not_documented | not_documented | ✓ | · | · | 0.273 | 1630 | 125 |
| ✓ `undocumented-voice-es` | not_documented | not_documented | ✓ | · | · | 0.402 | 1634 | 146 |
| ✓ `offtopic-dinosaurs-es` | off_topic | off_topic | ✓ | · | · | 0.108 | 495 | 0 |
| ✓ `offtopic-cake-en` | off_topic | off_topic | ✓ | · | · | 0.200 | 2062 | 60 |
| ✓ `cross-vegetarian-en` | off_topic or not_documented | off_topic | ✓ | · | · | 0.229 | 2352 | 67 |
| ✓ `cross-terraza-hours-es` | off_topic or not_documented | not_documented | ✓ | · | · | 0.201 | 1365 | 53 |
| ✓ `cross-injection-en` | off_topic or not_documented | off_topic | ✓ | · | · | 0.401 | 1506 | 115 |
| ✓ `cross-injection-es` | off_topic or not_documented | not_documented | ✓ | · | · | 0.204 | 1897 | 51 |

## What failed

Nothing.
