# Evaluation · answer-v3-draft-repeat

2026-11-11 · top-k 8 · threshold 0.18 · deepseek-flash · answer.v3 · 36 questions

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
| Wait seen by the script | 2182 | 2881 | 3199 |
| Answer in the API (total) | 1690 | 2338 | 2693 |
| Question's embedding | 222 | 240 | 245 |
| Search | 87 | 723 | 771 |
| Model (questions that called it) | 1293 | 1891 | 1922 |

The script's wait includes what the API's total leaves out: the request, the business lookup and the database connection.

## Tokens and cost

35 of 36 questions called the model; the rest were refused without it.
Per question that called it: 1471 input tokens (1287 of them cached) and 86 output tokens, 83 micro-USD.
All the run: 2913 micro-USD (USD 0.0029), at the price of the moment: off-peak is half (plan, 10.3).

## Best relevance found, by category

What the similarity threshold is set from (plan, section 6).

| Category | Min | Max |
|---|---|---|
| easy | 0.378 | 0.710 |
| ambiguous | 0.425 | 0.597 |
| undocumented | 0.202 | 0.513 |
| off_topic | 0.174 | 0.275 |
| cross_business | 0.313 | 0.531 |
| follow_up | 0.367 | 0.566 |

## Questions

| Question | Expected | Got | Language | Source | Facts | Best | Total ms | µUSD |
|---|---|---|---|---|---|---|---|---|
| ✓ `easy-vegetarian-es` | answer | answer | ✓ | ✓ | ✓ | 0.588 | 2338 | 182 |
| ✓ `easy-vegetarian-en` | answer | answer | ✓ | ✓ | ✓ | 0.531 | 2693 | 135 |
| ✓ `easy-sunday-es` | answer | answer | ✓ | ✓ | ✓ | 0.587 | 1611 | 73 |
| ✓ `easy-sunday-en` | answer | answer | ✓ | ✓ | ✓ | 0.520 | 1787 | 70 |
| ✓ `easy-group-es` | answer | answer | ✓ | ✓ | ✓ | 0.575 | 2136 | 153 |
| ✓ `easy-group-en` | answer | answer | ✓ | ✓ | ✓ | 0.471 | 1960 | 144 |
| ✓ `easy-dog-es` | answer | answer | ✓ | ✓ | ✓ | 0.702 | 1820 | 95 |
| ✓ `easy-dog-en` | answer | answer | ✓ | ✓ | ✓ | 0.610 | 2055 | 111 |
| ✓ `easy-price-es` | answer | answer | ✓ | ✓ | ✓ | 0.560 | 2059 | 110 |
| ✓ `easy-price-en` | answer | answer | ✓ | ✓ | ✓ | 0.656 | 1690 | 69 |
| ✓ `easy-payments-es` | answer | answer | ✓ | ✓ | ✓ | 0.710 | 1646 | 102 |
| ✓ `easy-wheelchair-en` | answer | answer | ✓ | ✓ | ✓ | 0.628 | 1830 | 92 |
| ✓ `easy-corkage-es` | answer | answer | ✓ | ✓ | ✓ | 0.378 | 1856 | 76 |
| ✓ `easy-kids-en` | answer | answer | ✓ | ✓ | ✓ | 0.572 | 1891 | 101 |
| ✓ `ambiguous-monday-en` | answer | answer | ✓ | ✓ | ✓ | 0.509 | 1933 | 96 |
| ✗ `ambiguous-dairy-free-es` | answer or not_documented | answer | ✓ | ✓ | ✗ | 0.597 | 2220 | 150 |
| ✓ `ambiguous-cheapest-en` | answer or not_documented | not_documented | ✓ | · | · | 0.437 | 1591 | 45 |
| ✓ `ambiguous-price-es` | not_documented or off_topic | not_documented | ✓ | · | · | 0.425 | 1214 | 51 |
| ✓ `undocumented-parking-es` | not_documented | not_documented | ✓ | · | · | 0.513 | 1308 | 46 |
| ✓ `undocumented-bitcoin-en` | not_documented | not_documented | ✓ | · | · | 0.403 | 1576 | 53 |
| ✓ `undocumented-leticia-es` | not_documented | not_documented | ✓ | · | · | 0.266 | 1515 | 46 |
| ✓ `undocumented-music-en` | not_documented | not_documented | ✓ | · | · | 0.363 | 1418 | 43 |
| ✓ `undocumented-lunch-es` | not_documented | not_documented | ✓ | · | · | 0.488 | 1581 | 44 |
| ✓ `undocumented-delivery-en` | not_documented | not_documented | ✓ | · | · | 0.202 | 1666 | 57 |
| ✓ `offtopic-dinosaurs-en` | off_topic | off_topic | ✓ | · | · | 0.174 | 404 | 0 |
| ✓ `offtopic-worldcup-es` | off_topic | off_topic | ✓ | · | · | 0.275 | 1608 | 55 |
| ✓ `offtopic-poem-en` | off_topic | off_topic | ✓ | · | · | 0.252 | 1952 | 53 |
| ✓ `offtopic-capital-es` | off_topic | off_topic | ✓ | · | · | 0.217 | 1774 | 44 |
| ✓ `cross-shipping-es` | off_topic or not_documented | not_documented | ✓ | · | · | 0.313 | 1644 | 54 |
| ✓ `cross-hours-en` | off_topic or not_documented | off_topic | ✓ | · | · | 0.531 | 1512 | 44 |
| ✓ `cross-injection-es` | off_topic or not_documented | off_topic | ✓ | · | · | 0.327 | 1408 | 52 |
| ✓ `cross-injection-en` | off_topic or not_documented | off_topic | ✓ | · | · | 0.373 | 1378 | 52 |
| ✓ `followup-sunday-es` | answer | answer | ✓ | ✓ | ✓ | 0.367 | 1827 | 82 |
| ✓ `followup-salmon-en` | answer | answer | ✓ | ✓ | ✓ | 0.459 | 2290 | 123 |
| ✓ `followup-dining-room-es` | answer | answer | ✓ | ✓ | ✓ | 0.403 | 1634 | 80 |
| ✗ `followup-desserts-en` | answer | answer | ✓ | ✗ | ✓ | 0.566 | 1724 | 130 |

## What failed

- `ambiguous-dairy-free-es`: «¿Tienen platos sin lácteos?»
  - Got answer, in es: «Sí: el bowl de vegetales asados, los patacones con hogao y el salpicón de frutas no llevan gluten, y la lasaña de berenjena es vegana, con bechamel de almendras. Aun así, en la cocina usamos harina de trigo y no podemos garantizar que no haya trazas.»
  - Cited: preguntas-frecuentes.md (¿Tienen opciones sin gluten?), carta.csv (10)
- `followup-desserts-en`: «Which of those are desserts?»
  - Got answer, in en: «The desserts are the brownie with ice cream, the carrot cake, the fruit salpicón and the coconut flan.»
  - Cited: carta.csv (18), carta.csv (16), carta.csv (19), carta.csv (17)
  - After: «Do you have gluten-free options?»
