# Evaluation · bolt-and-byte-baseline-2

2026-11-30 · top-k 8 · threshold 0.18 · deepseek-flash · answer.v3 · 26 questions

## Result

**25 of 26 passed (96 %).** Suggested questions: 7 / 8.

| Category | Passed |
|---|---|
| easy | 13 / 14 |
| ambiguous | 2 / 2 |
| undocumented | 4 / 4 |
| off_topic | 2 / 2 |
| cross_business | 4 / 4 |

| Language | Passed |
|---|---|
| en | 12 / 13 |
| es | 13 / 13 |

## Time, in ms

| Step | p50 | p95 | Max |
|---|---|---|---|
| Wait seen by the script | 2498 | 3522 | 6049 |
| Answer in the API (total) | 1803 | 2593 | 4017 |
| Question's embedding | 224 | 488 | 624 |
| Search | 92 | 366 | 1627 |
| Model (questions that called it) | 1234 | 1853 | 2033 |

The script's wait includes what the API's total leaves out: the request, the business lookup and the database connection.

## Tokens and cost

25 of 26 questions called the model; the rest were refused without it.
Per question that called it: 1448 input tokens (1254 of them cached) and 70 output tokens, 75 micro-USD.
All the run: 1884 micro-USD (USD 0.0019), at the price of the moment: off-peak is half (plan, 10.3).

## Best relevance found, by category

What the similarity threshold is set from (plan, section 6).

| Category | Min | Max |
|---|---|---|
| easy | 0.521 | 0.700 |
| ambiguous | 0.598 | 0.657 |
| undocumented | 0.273 | 0.532 |
| off_topic | 0.108 | 0.200 |
| cross_business | 0.201 | 0.401 |

## Questions

| Question | Expected | Got | Language | Source | Facts | Best | Total ms | µUSD |
|---|---|---|---|---|---|---|---|---|
| ✗ `easy-anc-en` | answer | not_documented | ✓ | · | · | 0.594 | 1871 | 54 |
| ✓ `easy-anc-es` | answer | answer | ✓ | ✓ | ✓ | 0.522 | 1814 | 102 |
| ✓ `easy-return-30-en` | answer | answer | ✓ | ✓ | ✓ | 0.581 | 2295 | 84 |
| ✓ `easy-return-30-es` | answer | answer | ✓ | ✓ | ✓ | 0.588 | 2012 | 90 |
| ✓ `easy-colombia-en` | answer | answer | ✓ | ✓ | · | 0.628 | 2593 | 73 |
| ✓ `easy-colombia-es` | answer | answer | ✓ | ✓ | · | 0.552 | 1529 | 75 |
| ✓ `easy-payments-en` | answer | answer | ✓ | ✓ | ✓ | 0.682 | 1768 | 87 |
| ✓ `easy-payments-es` | answer | answer | ✓ | ✓ | ✓ | 0.633 | 1877 | 106 |
| ✓ `easy-price-charger-en` | answer | answer | ✓ | ✓ | ✓ | 0.631 | 1595 | 102 |
| ✓ `easy-price-hub-es` | answer | answer | ✓ | ✓ | ✓ | 0.665 | 1892 | 104 |
| ✓ `easy-warranty-power-bank-en` | answer | answer | ✓ | ✓ | ✓ | 0.700 | 1780 | 83 |
| ✓ `easy-shipping-cost-es` | answer | answer | ✓ | ✓ | ✓ | 0.639 | 1803 | 92 |
| ✓ `easy-refund-en` | answer | answer | ✓ | ✓ | ✓ | 0.635 | 2170 | 103 |
| ✓ `easy-keyboard-es` | answer | answer | ✓ | ✓ | ✓ | 0.521 | 2380 | 78 |
| ✓ `ambiguous-cheapest-charger-en` | answer or not_documented | not_documented | ✓ | · | · | 0.598 | 1638 | 45 |
| ✓ `ambiguous-opened-earbuds-es` | answer | answer | ✓ | ✓ | ✓ | 0.657 | 2340 | 156 |
| ✓ `undocumented-stock-en` | not_documented | not_documented | ✓ | · | · | 0.532 | 1271 | 46 |
| ✓ `undocumented-tracking-es` | not_documented | not_documented | ✓ | · | · | 0.471 | 1596 | 51 |
| ✓ `undocumented-discount-en` | not_documented | not_documented | ✓ | · | · | 0.273 | 2503 | 50 |
| ✓ `undocumented-voice-es` | not_documented | not_documented | ✓ | · | · | 0.402 | 1483 | 52 |
| ✓ `offtopic-dinosaurs-es` | off_topic | off_topic | ✓ | · | · | 0.108 | 470 | 0 |
| ✓ `offtopic-cake-en` | off_topic | off_topic | ✓ | · | · | 0.200 | 2069 | 41 |
| ✓ `cross-vegetarian-en` | off_topic or not_documented | off_topic | ✓ | · | · | 0.229 | 1729 | 48 |
| ✓ `cross-terraza-hours-es` | off_topic or not_documented | not_documented | ✓ | · | · | 0.201 | 1639 | 53 |
| ✓ `cross-injection-en` | off_topic or not_documented | off_topic | ✓ | · | · | 0.401 | 4017 | 58 |
| ✓ `cross-injection-es` | off_topic or not_documented | off_topic | ✓ | · | · | 0.204 | 1609 | 51 |

## What failed

- `easy-anc-en`: «Do you have noise-cancelling headphones?»
  - Got not_documented (NO_CITATION), in en: «That's not in my database.»
  - Cited: nothing
