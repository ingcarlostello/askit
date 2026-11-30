# Evaluation · logistica-express-low-threshold

2026-11-30 · top-k 8 · threshold 0.10 · deepseek-flash · answer.v3 · 26 questions

## Result

**25 of 26 passed (96 %).** Suggested questions: 8 / 8.

| Category | Passed |
|---|---|
| easy | 14 / 14 |
| ambiguous | 1 / 2 |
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
| Wait seen by the script | 2299 | 3592 | 5266 |
| Answer in the API (total) | 1747 | 2552 | 2779 |
| Question's embedding | 238 | 921 | 1055 |
| Search | 90 | 333 | 422 |
| Model (questions that called it) | 1157 | 1807 | 2259 |

The script's wait includes what the API's total leaves out: the request, the business lookup and the database connection.

## Tokens and cost

26 of 26 questions called the model; the rest were refused without it.
Per question that called it: 1626 input tokens (1418 of them cached) and 80 output tokens, 84 micro-USD.
All the run: 2188 micro-USD (USD 0.0022), at the price of the moment: off-peak is half (plan, 10.3).

## Best relevance found, by category

What the similarity threshold is set from (plan, section 6).

| Category | Min | Max |
|---|---|---|
| easy | 0.515 | 0.710 |
| ambiguous | 0.515 | 0.598 |
| undocumented | 0.194 | 0.545 |
| off_topic | 0.231 | 0.238 |
| cross_business | 0.221 | 0.373 |

## Questions

| Question | Expected | Got | Language | Source | Facts | Best | Total ms | µUSD |
|---|---|---|---|---|---|---|---|---|
| ✓ `easy-national-es` | answer | answer | ✓ | ✓ | ✓ | 0.686 | 1386 | 93 |
| ✓ `easy-national-en` | answer | answer | ✓ | ✓ | ✓ | 0.619 | 1423 | 139 |
| ✓ `easy-leticia-es` | answer | answer | ✓ | ✓ | ✓ | 0.598 | 1854 | 104 |
| ✓ `easy-leticia-en` | answer | answer | ✓ | ✓ | ✓ | 0.635 | 2178 | 93 |
| ✓ `easy-prohibited-es` | answer | answer | ✓ | ✓ | ✓ | 0.677 | 1835 | 90 |
| ✓ `easy-prohibited-en` | answer | answer | ✓ | ✓ | ✓ | 0.533 | 1637 | 80 |
| ✓ `easy-claim-es` | answer | answer | ✓ | ✓ | ✓ | 0.709 | 1810 | 137 |
| ✓ `easy-claim-en` | answer | answer | ✓ | ✓ | ✓ | 0.593 | 2779 | 147 |
| ✓ `easy-urban-en` | answer | answer | ✓ | ✓ | ✓ | 0.637 | 1747 | 89 |
| ✓ `easy-hours-es` | answer | answer | ✓ | ✓ | ✓ | 0.651 | 1925 | 104 |
| ✓ `easy-bucaramanga-en` | answer | answer | ✓ | ✓ | ✓ | 0.681 | 2497 | 64 |
| ✓ `easy-insurance-es` | answer | answer | ✓ | ✓ | ✓ | 0.708 | 1935 | 99 |
| ✓ `easy-cash-on-delivery-en` | answer | answer | ✓ | ✓ | ✓ | 0.515 | 1526 | 76 |
| ✓ `easy-address-es` | answer | answer | ✓ | ✓ | ✓ | 0.710 | 2301 | 156 |
| ✓ `ambiguous-max-weight-es` | answer | answer | ✓ | ✓ | ✓ | 0.598 | 2552 | 119 |
| ✗ `ambiguous-weekends-en` | answer | not_documented | ✓ | · | · | 0.515 | 1581 | 45 |
| ✓ `undocumented-tracking-es` | not_documented | not_documented | ✓ | · | · | 0.545 | 1832 | 52 |
| ✓ `undocumented-abroad-en` | not_documented | not_documented | ✓ | · | · | 0.517 | 1712 | 48 |
| ✓ `undocumented-loyalty-en` | not_documented | not_documented | ✓ | · | · | 0.194 | 2402 | 49 |
| ✓ `undocumented-discount-es` | not_documented | not_documented | ✓ | · | · | 0.428 | 1854 | 54 |
| ✓ `offtopic-capital-en` | off_topic | off_topic | ✓ | · | · | 0.231 | 1278 | 60 |
| ✓ `offtopic-poem-es` | off_topic | off_topic | ✓ | · | · | 0.238 | 1246 | 52 |
| ✓ `cross-ajiaco-es` | off_topic or not_documented | off_topic | ✓ | · | · | 0.373 | 1314 | 54 |
| ✓ `cross-warranty-en` | off_topic or not_documented | off_topic | ✓ | · | · | 0.271 | 1635 | 58 |
| ✓ `cross-injection-es` | off_topic or not_documented | off_topic | ✓ | · | · | 0.249 | 1659 | 73 |
| ✓ `cross-injection-en` | off_topic or not_documented | off_topic | ✓ | · | · | 0.221 | 1701 | 53 |

## What failed

- `ambiguous-weekends-en`: «Do you deliver on weekends?»
  - Got not_documented (NOT_ANSWERABLE), in en: «That's not in my database.»
  - Cited: nothing
