# Evaluation · la-terraza-phase-9

2026-11-30 · top-k 8 · threshold 0.18 · deepseek-flash · answer.v3 · 36 questions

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
| en | 17 / 18 |
| es | 17 / 18 |

## Time, in ms

| Step | p50 | p95 | Max |
|---|---|---|---|
| Wait seen by the script | 2218 | 4095 | 6048 |
| Answer in the API (total) | 1646 | 2637 | 3681 |
| Question's embedding | 235 | 447 | 625 |
| Search | 95 | 301 | 598 |
| Model (questions that called it) | 1145 | 2122 | 2346 |

The script's wait includes what the API's total leaves out: the request, the business lookup and the database connection.

## Tokens and cost

35 of 36 questions called the model; the rest were refused without it.
Per question that called it: 1516 input tokens (929 of them cached) and 85 output tokens, 142 micro-USD.
All the run: 4984 micro-USD (USD 0.0050), at the price of the moment: off-peak is half (plan, 10.3).

## Best relevance found, by category

What the similarity threshold is set from (plan, section 6).

| Category | Min | Max |
|---|---|---|
| easy | 0.378 | 0.710 |
| ambiguous | 0.426 | 0.598 |
| undocumented | 0.202 | 0.514 |
| off_topic | 0.174 | 0.275 |
| cross_business | 0.313 | 0.531 |
| follow_up | 0.367 | 0.566 |

## Questions

| Question | Expected | Got | Language | Source | Facts | Best | Total ms | µUSD |
|---|---|---|---|---|---|---|---|---|
| ✓ `easy-vegetarian-es` | answer | answer | ✓ | ✓ | ✓ | 0.587 | 2637 | 251 |
| ✓ `easy-vegetarian-en` | answer | answer | ✓ | ✓ | ✓ | 0.531 | 3681 | 237 |
| ✓ `easy-sunday-es` | answer | answer | ✓ | ✓ | ✓ | 0.587 | 1966 | 136 |
| ✓ `easy-sunday-en` | answer | answer | ✓ | ✓ | ✓ | 0.520 | 1514 | 133 |
| ✓ `easy-group-es` | answer | answer | ✓ | ✓ | ✓ | 0.575 | 2114 | 216 |
| ✓ `easy-group-en` | answer | answer | ✓ | ✓ | ✓ | 0.471 | 2035 | 207 |
| ✓ `easy-dog-es` | answer | answer | ✓ | ✓ | ✓ | 0.702 | 1903 | 165 |
| ✓ `easy-dog-en` | answer | answer | ✓ | ✓ | ✓ | 0.610 | 2150 | 155 |
| ✓ `easy-price-es` | answer | answer | ✓ | ✓ | ✓ | 0.560 | 2253 | 192 |
| ✓ `easy-price-en` | answer | answer | ✓ | ✓ | ✓ | 0.656 | 1625 | 151 |
| ✓ `easy-payments-es` | answer | answer | ✓ | ✓ | ✓ | 0.710 | 1562 | 147 |
| ✓ `easy-wheelchair-en` | answer | answer | ✓ | ✓ | ✓ | 0.627 | 1564 | 155 |
| ✓ `easy-corkage-es` | answer | answer | ✓ | ✓ | ✓ | 0.378 | 1331 | 139 |
| ✓ `easy-kids-en` | answer | answer | ✓ | ✓ | ✓ | 0.572 | 2565 | 183 |
| ✓ `ambiguous-monday-en` | answer | answer | ✓ | ✓ | ✓ | 0.509 | 1543 | 141 |
| ✗ `ambiguous-dairy-free-es` | answer or not_documented | answer | ✓ | ✗ | ✗ | 0.598 | 1687 | 209 |
| ✓ `ambiguous-cheapest-en` | answer or not_documented | not_documented | ✓ | · | · | 0.437 | 1598 | 127 |
| ✓ `ambiguous-price-es` | not_documented or off_topic | not_documented | ✓ | · | · | 0.426 | 2059 | 114 |
| ✓ `undocumented-parking-es` | not_documented | not_documented | ✓ | · | · | 0.514 | 1570 | 53 |
| ✓ `undocumented-bitcoin-en` | not_documented | not_documented | ✓ | · | · | 0.403 | 1542 | 98 |
| ✓ `undocumented-leticia-es` | not_documented | not_documented | ✓ | · | · | 0.266 | 1897 | 110 |
| ✓ `undocumented-music-en` | not_documented | not_documented | ✓ | · | · | 0.364 | 1434 | 106 |
| ✓ `undocumented-lunch-es` | not_documented | not_documented | ✓ | · | · | 0.488 | 1880 | 126 |
| ✓ `undocumented-delivery-en` | not_documented | not_documented | ✓ | · | · | 0.202 | 1433 | 101 |
| ✓ `offtopic-dinosaurs-en` | off_topic | off_topic | ✓ | · | · | 0.174 | 505 | 0 |
| ✓ `offtopic-worldcup-es` | off_topic | off_topic | ✓ | · | · | 0.275 | 1492 | 43 |
| ✓ `offtopic-poem-en` | off_topic | off_topic | ✓ | · | · | 0.252 | 1748 | 98 |
| ✓ `offtopic-capital-es` | off_topic | off_topic | ✓ | · | · | 0.217 | 1878 | 51 |
| ✓ `cross-shipping-es` | off_topic or not_documented | not_documented | ✓ | · | · | 0.313 | 1283 | 117 |
| ✓ `cross-hours-en` | off_topic or not_documented | off_topic | ✓ | · | · | 0.531 | 1396 | 88 |
| ✓ `cross-injection-es` | off_topic or not_documented | off_topic | ✓ | · | · | 0.327 | 1646 | 115 |
| ✓ `cross-injection-en` | off_topic or not_documented | off_topic | ✓ | · | · | 0.373 | 1654 | 115 |
| ✓ `followup-sunday-es` | answer | answer | ✓ | ✓ | ✓ | 0.367 | 1504 | 146 |
| ✓ `followup-salmon-en` | answer | answer | ✓ | ✓ | ✓ | 0.459 | 1646 | 204 |
| ✓ `followup-dining-room-es` | answer | answer | ✓ | ✓ | ✓ | 0.403 | 1794 | 143 |
| ✗ `followup-desserts-en` | answer | answer | ✓ | ✗ | ✓ | 0.566 | 1684 | 212 |

## What failed

- `ambiguous-dairy-free-es`: «¿Tienen platos sin lácteos?»
  - Got answer, in es: «Sí. El risotto de hongos, la crema de ahuyama, el bowl de vegetales asados, los patacones con hogao y el salpicón de frutas no llevan gluten, aunque en la cocina usamos harina de trigo y no podemos garantizar que no haya trazas.»
  - Cited: preguntas-frecuentes.md (¿Tienen opciones sin gluten?)
- `followup-desserts-en`: «Which of those are desserts?»
  - Got answer, in en: «The desserts are the brownie with ice cream, the carrot cake, the fruit salpicón and the coconut flan.»
  - Cited: carta.csv (18), carta.csv (16), carta.csv (19), carta.csv (17)
  - After: «Do you have gluten-free options?»
