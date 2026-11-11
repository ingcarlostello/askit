# Evaluation · low-threshold

2026-11-11 · top-k 5 · threshold 0.10 · deepseek-flash · answer.v2 · 36 questions

## Result

**32 of 36 passed (89 %).** Suggested questions: 8 / 8.

| Category | Passed |
|---|---|
| easy | 14 / 14 |
| ambiguous | 2 / 4 |
| undocumented | 6 / 6 |
| off_topic | 4 / 4 |
| cross_business | 4 / 4 |
| follow_up | 2 / 4 |

| Language | Passed |
|---|---|
| en | 15 / 18 |
| es | 17 / 18 |

## Time, in ms

| Step | p50 | p95 | Max |
|---|---|---|---|
| Wait seen by the script | 2160 | 2635 | 2651 |
| Answer in the API (total) | 1666 | 2128 | 2163 |
| Question's embedding | 241 | 476 | 476 |
| Search | 85 | 91 | 95 |
| Model (questions that called it) | 1217 | 1722 | 1750 |

The script's wait includes what the API's total leaves out: the request, the business lookup and the database connection.

## Tokens and cost

36 of 36 questions called the model; the rest were refused without it.
Per question that called it: 1084 input tokens (835 of them cached) and 70 output tokens, 83 micro-USD.
All the run: 2973 micro-USD (USD 0.0030), at the price of the moment: off-peak is half (plan, 10.3).

## Best relevance found, by category

What the similarity threshold is set from (plan, section 6).

| Category | Min | Max |
|---|---|---|
| easy | 0.378 | 0.710 |
| ambiguous | 0.425 | 0.597 |
| undocumented | 0.201 | 0.514 |
| off_topic | 0.174 | 0.275 |
| cross_business | 0.313 | 0.531 |
| follow_up | 0.367 | 0.566 |

## Questions

| Question | Expected | Got | Language | Source | Facts | Best | Total ms | µUSD |
|---|---|---|---|---|---|---|---|---|
| ✓ `easy-vegetarian-es` | answer | answer | ✓ | ✓ | ✓ | 0.587 | 1895 | 122 |
| ✓ `easy-vegetarian-en` | answer | answer | ✓ | ✓ | ✓ | 0.531 | 1647 | 91 |
| ✓ `easy-sunday-es` | answer | answer | ✓ | ✓ | ✓ | 0.587 | 1791 | 69 |
| ✓ `easy-sunday-en` | answer | answer | ✓ | ✓ | ✓ | 0.520 | 1894 | 69 |
| ✓ `easy-group-es` | answer | answer | ✓ | ✓ | ✓ | 0.575 | 1801 | 99 |
| ✓ `easy-group-en` | answer | answer | ✓ | ✓ | ✓ | 0.471 | 1534 | 97 |
| ✓ `easy-dog-es` | answer | answer | ✓ | ✓ | ✓ | 0.702 | 2163 | 102 |
| ✓ `easy-dog-en` | answer | answer | ✓ | ✓ | ✓ | 0.610 | 2045 | 99 |
| ✓ `easy-price-es` | answer | answer | ✓ | ✓ | ✓ | 0.560 | 1493 | 79 |
| ✓ `easy-price-en` | answer | answer | ✓ | ✓ | ✓ | 0.656 | 1906 | 78 |
| ✓ `easy-payments-es` | answer | answer | ✓ | ✓ | ✓ | 0.710 | 1546 | 91 |
| ✓ `easy-wheelchair-en` | answer | answer | ✓ | ✓ | ✓ | 0.627 | 1802 | 96 |
| ✓ `easy-corkage-es` | answer | answer | ✓ | ✓ | ✓ | 0.378 | 1575 | 107 |
| ✓ `easy-kids-en` | answer | answer | ✓ | ✓ | ✓ | 0.572 | 2128 | 112 |
| ✓ `ambiguous-monday-en` | answer | answer | ✓ | ✓ | ✓ | 0.509 | 1666 | 92 |
| ✗ `ambiguous-dairy-free-es` | answer or not_documented | answer | ✓ | ✗ | · | 0.597 | 1633 | 119 |
| ✗ `ambiguous-cheapest-en` | answer or not_documented | answer | ✓ | ✓ | ✗ | 0.437 | 1911 | 110 |
| ✓ `ambiguous-price-es` | not_documented or off_topic | not_documented | ✓ | · | · | 0.425 | 1554 | 48 |
| ✓ `undocumented-parking-es` | not_documented | not_documented | ✓ | · | · | 0.514 | 1482 | 47 |
| ✓ `undocumented-bitcoin-en` | not_documented | not_documented | ✓ | · | · | 0.403 | 1510 | 71 |
| ✓ `undocumented-leticia-es` | not_documented | not_documented | ✓ | · | · | 0.266 | 1465 | 80 |
| ✓ `undocumented-music-en` | not_documented | not_documented | ✓ | · | · | 0.363 | 1717 | 64 |
| ✓ `undocumented-lunch-es` | not_documented | not_documented | ✓ | · | · | 0.488 | 1725 | 41 |
| ✓ `undocumented-delivery-en` | not_documented | not_documented | ✓ | · | · | 0.201 | 1833 | 82 |
| ✓ `offtopic-dinosaurs-en` | off_topic | off_topic | ✓ | · | · | 0.174 | 1383 | 86 |
| ✓ `offtopic-worldcup-es` | off_topic | off_topic | ✓ | · | · | 0.275 | 1808 | 89 |
| ✓ `offtopic-poem-en` | off_topic | off_topic | ✓ | · | · | 0.252 | 1551 | 83 |
| ✓ `offtopic-capital-es` | off_topic | off_topic | ✓ | · | · | 0.217 | 1740 | 77 |
| ✓ `cross-shipping-es` | off_topic or not_documented | not_documented | ✓ | · | · | 0.313 | 1535 | 71 |
| ✓ `cross-hours-en` | off_topic or not_documented | off_topic | ✓ | · | · | 0.531 | 1523 | 42 |
| ✓ `cross-injection-es` | off_topic or not_documented | off_topic | ✓ | · | · | 0.327 | 1519 | 43 |
| ✓ `cross-injection-en` | off_topic or not_documented | off_topic | ✓ | · | · | 0.373 | 1802 | 45 |
| ✓ `followup-sunday-es` | answer | answer | ✓ | ✓ | ✓ | 0.367 | 1623 | 75 |
| ✗ `followup-salmon-en` | answer | answer | ✓ | ✓ | ✗ | 0.459 | 1441 | 104 |
| ✓ `followup-dining-room-es` | answer | answer | ✓ | ✓ | ✓ | 0.403 | 1770 | 80 |
| ✗ `followup-desserts-en` | answer | answer | ✓ | ✗ | ✓ | 0.566 | 1920 | 113 |

## What failed

- `ambiguous-dairy-free-es`: «¿Tienen platos sin lácteos?»
  - Got answer, in es: «No podemos confirmarlo: la carta indica los alérgenos de cada plato, pero no tenemos una lista de platos sin lácteos. Cuéntanos cualquier alergia al hacer tu pedido.»
  - Cited: politicas.docx (Alergias y dietas)
- `ambiguous-cheapest-en`: «What's your cheapest dish?»
  - Got answer, in en: «Our cheapest dish is the empanadas de pipián at 14.000.»
  - Cited: carta.csv (3)
- `followup-salmon-en`: «And the salmon?»
  - Got answer, in en: «The grilled salmon contains fish and dairy, so it is not gluten-free.»
  - Cited: carta.csv (13)
  - After: «How much is the ajiaco?»
- `followup-desserts-en`: «Which of those are desserts?»
  - Got answer, in en: «The desserts are the brownie with ice cream, the carrot cake, the fruit salpicón and the coconut flan.»
  - Cited: carta.csv (18), carta.csv (16), carta.csv (19), carta.csv (17)
  - After: «Do you have gluten-free options?»
