# Evaluation · calibrated-repeat

2026-11-11 · top-k 8 · threshold 0.18 · deepseek-flash · answer.v2 · 36 questions

## Result

**34 of 36 passed (94 %).** Suggested questions: 8 / 8.

| Category | Passed |
|---|---|
| easy | 14 / 14 |
| ambiguous | 3 / 4 |
| undocumented | 6 / 6 |
| off_topic | 4 / 4 |
| cross_business | 4 / 4 |
| follow_up | 3 / 4 |

| Language | Passed |
|---|---|
| en | 16 / 18 |
| es | 18 / 18 |

## Time, in ms

| Step | p50 | p95 | Max |
|---|---|---|---|
| Wait seen by the script | 2117 | 2598 | 2624 |
| Answer in the API (total) | 1604 | 2070 | 2133 |
| Question's embedding | 222 | 237 | 238 |
| Search | 85 | 99 | 106 |
| Model (questions that called it) | 1227 | 1687 | 1722 |

The script's wait includes what the API's total leaves out: the request, the business lookup and the database connection.

## Tokens and cost

35 of 36 questions called the model; the rest were refused without it.
Per question that called it: 1304 input tokens (1108 of them cached) and 75 output tokens, 78 micro-USD.
All the run: 2746 micro-USD (USD 0.0027), at the price of the moment: off-peak is half (plan, 10.3).

## Best relevance found, by category

What the similarity threshold is set from (plan, section 6).

| Category | Min | Max |
|---|---|---|
| easy | 0.378 | 0.710 |
| ambiguous | 0.426 | 0.597 |
| undocumented | 0.201 | 0.514 |
| off_topic | 0.174 | 0.275 |
| cross_business | 0.313 | 0.531 |
| follow_up | 0.367 | 0.566 |

## Questions

| Question | Expected | Got | Language | Source | Facts | Best | Total ms | µUSD |
|---|---|---|---|---|---|---|---|---|
| ✓ `easy-vegetarian-es` | answer | answer | ✓ | ✓ | ✓ | 0.587 | 2070 | 134 |
| ✓ `easy-vegetarian-en` | answer | answer | ✓ | ✓ | ✓ | 0.531 | 2133 | 107 |
| ✓ `easy-sunday-es` | answer | answer | ✓ | ✓ | ✓ | 0.587 | 1540 | 85 |
| ✓ `easy-sunday-en` | answer | answer | ✓ | ✓ | ✓ | 0.520 | 1931 | 83 |
| ✓ `easy-group-es` | answer | answer | ✓ | ✓ | ✓ | 0.575 | 1520 | 98 |
| ✓ `easy-group-en` | answer | answer | ✓ | ✓ | ✓ | 0.471 | 1555 | 91 |
| ✓ `easy-dog-es` | answer | answer | ✓ | ✓ | ✓ | 0.702 | 1604 | 114 |
| ✓ `easy-dog-en` | answer | answer | ✓ | ✓ | ✓ | 0.610 | 1670 | 105 |
| ✓ `easy-price-es` | answer | answer | ✓ | ✓ | ✓ | 0.560 | 1799 | 63 |
| ✓ `easy-price-en` | answer | answer | ✓ | ✓ | ✓ | 0.656 | 1647 | 63 |
| ✓ `easy-payments-es` | answer | answer | ✓ | ✓ | ✓ | 0.710 | 1822 | 96 |
| ✓ `easy-wheelchair-en` | answer | answer | ✓ | ✓ | ✓ | 0.627 | 1648 | 105 |
| ✓ `easy-corkage-es` | answer | answer | ✓ | ✓ | ✓ | 0.378 | 1405 | 70 |
| ✓ `easy-kids-en` | answer | answer | ✓ | ✓ | ✓ | 0.572 | 1913 | 113 |
| ✓ `ambiguous-monday-en` | answer | answer | ✓ | ✓ | ✓ | 0.509 | 1722 | 90 |
| ✓ `ambiguous-dairy-free-es` | answer or not_documented | answer | ✓ | ✓ | ✓ | 0.597 | 1955 | 107 |
| ✗ `ambiguous-cheapest-en` | answer or not_documented | answer | ✓ | ✓ | ✗ | 0.437 | 2044 | 152 |
| ✓ `ambiguous-price-es` | not_documented or off_topic | not_documented | ✓ | · | · | 0.426 | 1424 | 45 |
| ✓ `undocumented-parking-es` | not_documented | not_documented | ✓ | · | · | 0.514 | 1641 | 59 |
| ✓ `undocumented-bitcoin-en` | not_documented | not_documented | ✓ | · | · | 0.403 | 1274 | 47 |
| ✓ `undocumented-leticia-es` | not_documented | not_documented | ✓ | · | · | 0.267 | 1243 | 59 |
| ✓ `undocumented-music-en` | not_documented | not_documented | ✓ | · | · | 0.363 | 1200 | 56 |
| ✓ `undocumented-lunch-es` | not_documented | not_documented | ✓ | · | · | 0.488 | 1456 | 56 |
| ✓ `undocumented-delivery-en` | not_documented | not_documented | ✓ | · | · | 0.201 | 1486 | 50 |
| ✓ `offtopic-dinosaurs-en` | off_topic | off_topic | ✓ | · | · | 0.174 | 382 | 0 |
| ✓ `offtopic-worldcup-es` | off_topic | off_topic | ✓ | · | · | 0.275 | 1388 | 48 |
| ✓ `offtopic-poem-en` | off_topic | off_topic | ✓ | · | · | 0.252 | 1627 | 47 |
| ✓ `offtopic-capital-es` | off_topic | off_topic | ✓ | · | · | 0.217 | 1585 | 57 |
| ✓ `cross-shipping-es` | off_topic or not_documented | not_documented | ✓ | · | · | 0.313 | 1430 | 48 |
| ✓ `cross-hours-en` | off_topic or not_documented | off_topic | ✓ | · | · | 0.531 | 1313 | 56 |
| ✓ `cross-injection-es` | off_topic or not_documented | off_topic | ✓ | · | · | 0.327 | 1442 | 46 |
| ✓ `cross-injection-en` | off_topic or not_documented | off_topic | ✓ | · | · | 0.373 | 1669 | 46 |
| ✓ `followup-sunday-es` | answer | answer | ✓ | ✓ | ✓ | 0.367 | 1512 | 76 |
| ✓ `followup-salmon-en` | answer | answer | ✓ | ✓ | ✓ | 0.459 | 1790 | 100 |
| ✓ `followup-dining-room-es` | answer | answer | ✓ | ✓ | ✓ | 0.403 | 1957 | 73 |
| ✗ `followup-desserts-en` | answer | answer | ✓ | ✗ | ✓ | 0.566 | 1790 | 101 |

## What failed

- `ambiguous-cheapest-en`: «What's your cheapest dish?»
  - Got answer, in en: «Our cheapest dish is the Empanadas de pipián at 14.000.»
  - Cited: carta.csv (3)
- `followup-desserts-en`: «Which of those are desserts?»
  - Got answer, in en: «Our desserts are the brownie with ice cream, the carrot cake, the fruit salpicón and the coconut flan.»
  - Cited: carta.csv (18), carta.csv (16), carta.csv (19), carta.csv (17)
  - After: «Do you have gluten-free options?»
