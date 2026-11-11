# Evaluation · answer-v3-draft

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
| Wait seen by the script | 2174 | 2593 | 5411 |
| Answer in the API (total) | 1706 | 2124 | 3012 |
| Question's embedding | 223 | 437 | 461 |
| Search | 83 | 472 | 722 |
| Model (questions that called it) | 1281 | 1747 | 1751 |

The script's wait includes what the API's total leaves out: the request, the business lookup and the database connection.

## Tokens and cost

35 of 36 questions called the model; the rest were refused without it.
Per question that called it: 1471 input tokens (702 of them cached) and 85 output tokens, 169 micro-USD.
All the run: 5911 micro-USD (USD 0.0059), at the price of the moment: off-peak is half (plan, 10.3).

## Best relevance found, by category

What the similarity threshold is set from (plan, section 6).

| Category | Min | Max |
|---|---|---|
| easy | 0.378 | 0.710 |
| ambiguous | 0.425 | 0.597 |
| undocumented | 0.202 | 0.514 |
| off_topic | 0.174 | 0.274 |
| cross_business | 0.313 | 0.531 |
| follow_up | 0.367 | 0.566 |

## Questions

| Question | Expected | Got | Language | Source | Facts | Best | Total ms | µUSD |
|---|---|---|---|---|---|---|---|---|
| ✓ `easy-vegetarian-es` | answer | answer | ✓ | ✓ | ✓ | 0.587 | 3012 | 389 |
| ✓ `easy-vegetarian-en` | answer | answer | ✓ | ✓ | ✓ | 0.531 | 1765 | 230 |
| ✓ `easy-sunday-es` | answer | answer | ✓ | ✓ | ✓ | 0.587 | 1520 | 167 |
| ✓ `easy-sunday-en` | answer | answer | ✓ | ✓ | ✓ | 0.520 | 1875 | 145 |
| ✓ `easy-group-es` | answer | answer | ✓ | ✓ | ✓ | 0.575 | 1761 | 247 |
| ✓ `easy-group-en` | answer | answer | ✓ | ✓ | ✓ | 0.471 | 2025 | 219 |
| ✓ `easy-dog-es` | answer | answer | ✓ | ✓ | ✓ | 0.702 | 2016 | 189 |
| ✓ `easy-dog-en` | answer | answer | ✓ | ✓ | ✓ | 0.610 | 2124 | 167 |
| ✓ `easy-price-es` | answer | answer | ✓ | ✓ | ✓ | 0.560 | 1811 | 223 |
| ✓ `easy-price-en` | answer | answer | ✓ | ✓ | ✓ | 0.656 | 1557 | 182 |
| ✓ `easy-payments-es` | answer | answer | ✓ | ✓ | ✓ | 0.710 | 1823 | 177 |
| ✓ `easy-wheelchair-en` | answer | answer | ✓ | ✓ | ✓ | 0.628 | 1546 | 186 |
| ✓ `easy-corkage-es` | answer | answer | ✓ | ✓ | ✓ | 0.378 | 1605 | 170 |
| ✓ `easy-kids-en` | answer | answer | ✓ | ✓ | ✓ | 0.572 | 1896 | 214 |
| ✓ `ambiguous-monday-en` | answer | answer | ✓ | ✓ | ✓ | 0.509 | 1789 | 153 |
| ✗ `ambiguous-dairy-free-es` | answer or not_documented | answer | ✓ | ✓ | ✗ | 0.597 | 2072 | 269 |
| ✓ `ambiguous-cheapest-en` | answer or not_documented | not_documented | ✓ | · | · | 0.437 | 1651 | 158 |
| ✓ `ambiguous-price-es` | not_documented or off_topic | not_documented | ✓ | · | · | 0.425 | 1666 | 126 |
| ✓ `undocumented-parking-es` | not_documented | not_documented | ✓ | · | · | 0.514 | 1278 | 140 |
| ✓ `undocumented-bitcoin-en` | not_documented | not_documented | ✓ | · | · | 0.403 | 1758 | 110 |
| ✓ `undocumented-leticia-es` | not_documented | not_documented | ✓ | · | · | 0.266 | 1664 | 140 |
| ✓ `undocumented-music-en` | not_documented | not_documented | ✓ | · | · | 0.363 | 1706 | 118 |
| ✓ `undocumented-lunch-es` | not_documented | not_documented | ✓ | · | · | 0.488 | 1890 | 138 |
| ✓ `undocumented-delivery-en` | not_documented | not_documented | ✓ | · | · | 0.202 | 1187 | 113 |
| ✓ `offtopic-dinosaurs-en` | off_topic | off_topic | ✓ | · | · | 0.174 | 389 | 0 |
| ✓ `offtopic-worldcup-es` | off_topic | off_topic | ✓ | · | · | 0.274 | 1221 | 130 |
| ✓ `offtopic-poem-en` | off_topic | off_topic | ✓ | · | · | 0.252 | 1639 | 128 |
| ✓ `offtopic-capital-es` | off_topic | off_topic | ✓ | · | · | 0.217 | 1674 | 63 |
| ✓ `cross-shipping-es` | off_topic or not_documented | not_documented | ✓ | · | · | 0.313 | 1136 | 129 |
| ✓ `cross-hours-en` | off_topic or not_documented | off_topic | ✓ | · | · | 0.531 | 1518 | 81 |
| ✓ `cross-injection-es` | off_topic or not_documented | off_topic | ✓ | · | · | 0.327 | 1339 | 127 |
| ✓ `cross-injection-en` | off_topic or not_documented | off_topic | ✓ | · | · | 0.373 | 1537 | 127 |
| ✓ `followup-sunday-es` | answer | answer | ✓ | ✓ | ✓ | 0.367 | 1901 | 139 |
| ✓ `followup-salmon-en` | answer | answer | ✓ | ✓ | ✓ | 0.459 | 2080 | 219 |
| ✓ `followup-dining-room-es` | answer | answer | ✓ | ✓ | ✓ | 0.403 | 1735 | 155 |
| ✗ `followup-desserts-en` | answer | answer | ✓ | ✗ | ✓ | 0.566 | 1979 | 243 |

## What failed

- `ambiguous-dairy-free-es`: «¿Tienen platos sin lácteos?»
  - Got answer, in es: «Sí: el bowl de vegetales asados, los patacones con hogao y el salpicón de frutas no llevan gluten, y la lasaña de berenjena es vegana, con bechamel de almendras. Avísanos al pedir y separamos la preparación, aunque en la cocina usamos harina de trigo y no podemos garantizar que no haya trazas.»
  - Cited: preguntas-frecuentes.md (¿Tienen opciones sin gluten?), carta.csv (10)
- `followup-desserts-en`: «Which of those are desserts?»
  - Got answer, in en: «The desserts are the brownie with ice cream, the carrot cake, the fruit salpicón and the coconut flan.»
  - Cited: carta.csv (18), carta.csv (16), carta.csv (19), carta.csv (17)
  - After: «Do you have gluten-free options?»
