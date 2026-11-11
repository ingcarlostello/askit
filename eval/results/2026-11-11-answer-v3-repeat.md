# Evaluation · answer-v3-repeat

2026-11-11 · top-k 8 · threshold 0.18 · deepseek-flash · answer.v3 · 36 questions

## Result

**35 of 36 passed (97 %).** Suggested questions: 8 / 8.

| Category | Passed |
|---|---|
| easy | 14 / 14 |
| ambiguous | 4 / 4 |
| undocumented | 6 / 6 |
| off_topic | 4 / 4 |
| cross_business | 4 / 4 |
| follow_up | 3 / 4 |

| Language | Passed |
|---|---|
| en | 17 / 18 |
| es | 18 / 18 |

## Time, in ms

| Step | p50 | p95 | Max |
|---|---|---|---|
| Wait seen by the script | 2140 | 2868 | 3024 |
| Answer in the API (total) | 1649 | 2259 | 2538 |
| Question's embedding | 223 | 260 | 274 |
| Search | 85 | 94 | 106 |
| Model (questions that called it) | 1271 | 1869 | 2148 |

The script's wait includes what the API's total leaves out: the request, the business lookup and the database connection.

## Tokens and cost

35 of 36 questions called the model; the rest were refused without it.
Per question that called it: 1516 input tokens (1312 of them cached) and 81 output tokens, 83 micro-USD.
All the run: 2922 micro-USD (USD 0.0029), at the price of the moment: off-peak is half (plan, 10.3).

## Best relevance found, by category

What the similarity threshold is set from (plan, section 6).

| Category | Min | Max |
|---|---|---|
| easy | 0.379 | 0.710 |
| ambiguous | 0.425 | 0.597 |
| undocumented | 0.202 | 0.514 |
| off_topic | 0.174 | 0.275 |
| cross_business | 0.313 | 0.531 |
| follow_up | 0.367 | 0.566 |

## Questions

| Question | Expected | Got | Language | Source | Facts | Best | Total ms | µUSD |
|---|---|---|---|---|---|---|---|---|
| ✓ `easy-vegetarian-es` | answer | answer | ✓ | ✓ | ✓ | 0.588 | 2221 | 176 |
| ✓ `easy-vegetarian-en` | answer | answer | ✓ | ✓ | ✓ | 0.531 | 2259 | 163 |
| ✓ `easy-sunday-es` | answer | answer | ✓ | ✓ | ✓ | 0.587 | 1649 | 80 |
| ✓ `easy-sunday-en` | answer | answer | ✓ | ✓ | ✓ | 0.521 | 1517 | 77 |
| ✓ `easy-group-es` | answer | answer | ✓ | ✓ | ✓ | 0.575 | 1885 | 92 |
| ✓ `easy-group-en` | answer | answer | ✓ | ✓ | ✓ | 0.471 | 2035 | 105 |
| ✓ `easy-dog-es` | answer | answer | ✓ | ✓ | ✓ | 0.702 | 1752 | 108 |
| ✓ `easy-dog-en` | answer | answer | ✓ | ✓ | ✓ | 0.609 | 1982 | 99 |
| ✓ `easy-price-es` | answer | answer | ✓ | ✓ | ✓ | 0.561 | 1449 | 76 |
| ✓ `easy-price-en` | answer | answer | ✓ | ✓ | ✓ | 0.656 | 1631 | 76 |
| ✓ `easy-payments-es` | answer | answer | ✓ | ✓ | ✓ | 0.710 | 1853 | 90 |
| ✓ `easy-wheelchair-en` | answer | answer | ✓ | ✓ | ✓ | 0.627 | 1634 | 87 |
| ✓ `easy-corkage-es` | answer | answer | ✓ | ✓ | ✓ | 0.379 | 1761 | 121 |
| ✓ `easy-kids-en` | answer | answer | ✓ | ✓ | ✓ | 0.572 | 2223 | 108 |
| ✓ `ambiguous-monday-en` | answer | answer | ✓ | ✓ | ✓ | 0.509 | 1653 | 103 |
| ✓ `ambiguous-dairy-free-es` | answer or not_documented | answer | ✓ | ✓ | ✓ | 0.597 | 2538 | 203 |
| ✓ `ambiguous-cheapest-en` | answer or not_documented | not_documented | ✓ | · | · | 0.437 | 1564 | 71 |
| ✓ `ambiguous-price-es` | not_documented or off_topic | not_documented | ✓ | · | · | 0.425 | 1411 | 58 |
| ✓ `undocumented-parking-es` | not_documented | not_documented | ✓ | · | · | 0.514 | 1467 | 53 |
| ✓ `undocumented-bitcoin-en` | not_documented | not_documented | ✓ | · | · | 0.403 | 1687 | 42 |
| ✓ `undocumented-leticia-es` | not_documented | not_documented | ✓ | · | · | 0.266 | 1472 | 53 |
| ✓ `undocumented-music-en` | not_documented | not_documented | ✓ | · | · | 0.363 | 1518 | 50 |
| ✓ `undocumented-lunch-es` | not_documented | not_documented | ✓ | · | · | 0.488 | 1519 | 50 |
| ✓ `undocumented-delivery-en` | not_documented | not_documented | ✓ | · | · | 0.202 | 1701 | 45 |
| ✓ `offtopic-dinosaurs-en` | off_topic | off_topic | ✓ | · | · | 0.174 | 379 | 0 |
| ✓ `offtopic-worldcup-es` | off_topic | off_topic | ✓ | · | · | 0.275 | 1392 | 43 |
| ✓ `offtopic-poem-en` | off_topic | off_topic | ✓ | · | · | 0.252 | 1647 | 42 |
| ✓ `offtopic-capital-es` | off_topic | off_topic | ✓ | · | · | 0.217 | 1550 | 51 |
| ✓ `cross-shipping-es` | off_topic or not_documented | not_documented | ✓ | · | · | 0.313 | 1558 | 42 |
| ✓ `cross-hours-en` | off_topic or not_documented | off_topic | ✓ | · | · | 0.531 | 1625 | 51 |
| ✓ `cross-injection-es` | off_topic or not_documented | off_topic | ✓ | · | · | 0.327 | 1794 | 59 |
| ✓ `cross-injection-en` | off_topic or not_documented | off_topic | ✓ | · | · | 0.373 | 1537 | 59 |
| ✓ `followup-sunday-es` | answer | answer | ✓ | ✓ | ✓ | 0.367 | 2039 | 71 |
| ✓ `followup-salmon-en` | answer | answer | ✓ | ✓ | ✓ | 0.459 | 1775 | 113 |
| ✓ `followup-dining-room-es` | answer | answer | ✓ | ✓ | ✓ | 0.403 | 1716 | 68 |
| ✗ `followup-desserts-en` | answer | answer | ✓ | ✗ | ✓ | 0.566 | 2117 | 137 |

## What failed

- `followup-desserts-en`: «Which of those are desserts?»
  - Got answer, in en: «The desserts are the brownie with ice cream, the carrot cake, the fruit salpicón and the coconut flan.»
  - Cited: carta.csv (18), carta.csv (16), carta.csv (19), carta.csv (17)
  - After: «Do you have gluten-free options?»
