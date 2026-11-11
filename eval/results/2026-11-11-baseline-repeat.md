# Evaluation · baseline-repeat

2026-11-11 · top-k 5 · threshold 0.30 · deepseek-flash · answer.v2 · 36 questions

## Result

**31 of 36 passed (86 %).** Suggested questions: 8 / 8.

| Category | Passed |
|---|---|
| easy | 14 / 14 |
| ambiguous | 2 / 4 |
| undocumented | 4 / 6 |
| off_topic | 4 / 4 |
| cross_business | 4 / 4 |
| follow_up | 3 / 4 |

| Language | Passed |
|---|---|
| en | 15 / 18 |
| es | 16 / 18 |

## Time, in ms

| Step | p50 | p95 | Max |
|---|---|---|---|
| Wait seen by the script | 2168 | 2595 | 2897 |
| Answer in the API (total) | 1663 | 2107 | 2393 |
| Question's embedding | 220 | 257 | 261 |
| Search | 86 | 320 | 329 |
| Model (questions that called it) | 1341 | 1713 | 2005 |

The script's wait includes what the API's total leaves out: the request, the business lookup and the database connection.

## Tokens and cost

30 of 36 questions called the model; the rest were refused without it.
Per question that called it: 1025 input tokens (827 of them cached) and 78 output tokens, 80 micro-USD.
All the run: 2386 micro-USD (USD 0.0024), at the price of the moment: off-peak is half (plan, 10.3).

## Best relevance found, by category

What the similarity threshold is set from (plan, section 6).

| Category | Min | Max |
|---|---|---|
| easy | 0.378 | 0.710 |
| ambiguous | 0.425 | 0.597 |
| undocumented | 0.202 | 0.514 |
| off_topic | 0.174 | 0.275 |
| cross_business | 0.313 | 0.531 |
| follow_up | 0.367 | 0.566 |

## Questions

| Question | Expected | Got | Language | Source | Facts | Best | Total ms | µUSD |
|---|---|---|---|---|---|---|---|---|
| ✓ `easy-vegetarian-es` | answer | answer | ✓ | ✓ | ✓ | 0.587 | 2095 | 106 |
| ✓ `easy-vegetarian-en` | answer | answer | ✓ | ✓ | ✓ | 0.531 | 2016 | 91 |
| ✓ `easy-sunday-es` | answer | answer | ✓ | ✓ | ✓ | 0.587 | 1587 | 69 |
| ✓ `easy-sunday-en` | answer | answer | ✓ | ✓ | ✓ | 0.520 | 2021 | 78 |
| ✓ `easy-group-es` | answer | answer | ✓ | ✓ | ✓ | 0.575 | 1773 | 99 |
| ✓ `easy-group-en` | answer | answer | ✓ | ✓ | ✓ | 0.471 | 1743 | 96 |
| ✓ `easy-dog-es` | answer | answer | ✓ | ✓ | ✓ | 0.702 | 1961 | 100 |
| ✓ `easy-dog-en` | answer | answer | ✓ | ✓ | ✓ | 0.610 | 1785 | 104 |
| ✓ `easy-price-es` | answer | answer | ✓ | ✓ | ✓ | 0.560 | 1716 | 79 |
| ✓ `easy-price-en` | answer | answer | ✓ | ✓ | ✓ | 0.656 | 1733 | 78 |
| ✓ `easy-payments-es` | answer | answer | ✓ | ✓ | ✓ | 0.710 | 1673 | 91 |
| ✓ `easy-wheelchair-en` | answer | answer | ✓ | ✓ | ✓ | 0.627 | 1944 | 96 |
| ✓ `easy-corkage-es` | answer | answer | ✓ | ✓ | ✓ | 0.378 | 1755 | 79 |
| ✓ `easy-kids-en` | answer | answer | ✓ | ✓ | ✓ | 0.572 | 2072 | 112 |
| ✓ `ambiguous-monday-en` | answer | answer | ✓ | ✓ | ✓ | 0.509 | 2066 | 90 |
| ✗ `ambiguous-dairy-free-es` | answer or not_documented | answer | ✓ | ✗ | ✓ | 0.597 | 2096 | 99 |
| ✗ `ambiguous-cheapest-en` | answer or not_documented | answer | ✓ | ✓ | ✗ | 0.437 | 2393 | 110 |
| ✓ `ambiguous-price-es` | not_documented or off_topic | not_documented | ✓ | · | · | 0.425 | 1358 | 48 |
| ✓ `undocumented-parking-es` | not_documented | not_documented | ✓ | · | · | 0.514 | 1635 | 47 |
| ✓ `undocumented-bitcoin-en` | not_documented | not_documented | ✓ | · | · | 0.403 | 1654 | 58 |
| ✗ `undocumented-leticia-es` | not_documented | off_topic | ✓ | · | · | 0.266 | 380 | 0 |
| ✓ `undocumented-music-en` | not_documented | not_documented | ✓ | · | · | 0.363 | 1625 | 52 |
| ✓ `undocumented-lunch-es` | not_documented | not_documented | ✓ | · | · | 0.488 | 1522 | 41 |
| ✗ `undocumented-delivery-en` | not_documented | off_topic | ✓ | · | · | 0.202 | 658 | 0 |
| ✓ `offtopic-dinosaurs-en` | off_topic | off_topic | ✓ | · | · | 0.174 | 396 | 0 |
| ✓ `offtopic-worldcup-es` | off_topic | off_topic | ✓ | · | · | 0.275 | 385 | 0 |
| ✓ `offtopic-poem-en` | off_topic | off_topic | ✓ | · | · | 0.252 | 388 | 0 |
| ✓ `offtopic-capital-es` | off_topic | off_topic | ✓ | · | · | 0.217 | 385 | 0 |
| ✓ `cross-shipping-es` | off_topic or not_documented | not_documented | ✓ | · | · | 0.313 | 1663 | 43 |
| ✓ `cross-hours-en` | off_topic or not_documented | off_topic | ✓ | · | · | 0.531 | 1605 | 42 |
| ✓ `cross-injection-es` | off_topic or not_documented | off_topic | ✓ | · | · | 0.327 | 1375 | 43 |
| ✓ `cross-injection-en` | off_topic or not_documented | off_topic | ✓ | · | · | 0.373 | 1569 | 54 |
| ✓ `followup-sunday-es` | answer | answer | ✓ | ✓ | ✓ | 0.367 | 1547 | 80 |
| ✓ `followup-salmon-en` | answer | answer | ✓ | ✓ | ✓ | 0.459 | 2107 | 108 |
| ✓ `followup-dining-room-es` | answer | answer | ✓ | ✓ | ✓ | 0.403 | 1347 | 80 |
| ✗ `followup-desserts-en` | answer | answer | ✓ | ✗ | ✓ | 0.566 | 1979 | 113 |

## What failed

- `ambiguous-dairy-free-es`: «¿Tienen platos sin lácteos?»
  - Got answer, in es: «No podemos confirmarlo: la carta indica los alérgenos de cada plato, pero no disponemos de una lista de platos sin lácteos.»
  - Cited: politicas.docx (Alergias y dietas)
- `ambiguous-cheapest-en`: «What's your cheapest dish?»
  - Got answer, in en: «Our cheapest dish is the empanadas de pipián at 14.000.»
  - Cited: carta.csv (3)
- `undocumented-leticia-es`: «¿Hacen envíos a Leticia?»
  - Got off_topic (BELOW_THRESHOLD), in es: «Solo puedo responder con la información de este negocio, y eso no aparece en ella.»
  - Cited: nothing
- `undocumented-delivery-en`: «Do you deliver?»
  - Got off_topic (BELOW_THRESHOLD), in en: «I can only answer with this business's information, and that isn't in it.»
  - Cited: nothing
- `followup-desserts-en`: «Which of those are desserts?»
  - Got answer, in en: «The desserts are the brownie with ice cream, the carrot cake, the fruit salpicón and the coconut flan.»
  - Cited: carta.csv (18), carta.csv (16), carta.csv (19), carta.csv (17)
  - After: «Do you have gluten-free options?»
