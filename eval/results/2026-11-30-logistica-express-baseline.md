# Evaluation · logistica-express-baseline

2026-11-30 · top-k 8 · threshold 0.18 · deepseek-flash · answer.v3 · 26 questions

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
| Wait seen by the script | 2212 | 4023 | 4107 |
| Answer in the API (total) | 1703 | 2927 | 3613 |
| Question's embedding | 238 | 430 | 503 |
| Search | 86 | 360 | 1076 |
| Model (questions that called it) | 1228 | 2006 | 2436 |

The script's wait includes what the API's total leaves out: the request, the business lookup and the database connection.

## Tokens and cost

26 of 26 questions called the model; the rest were refused without it.
Per question that called it: 1614 input tokens (945 of them cached) and 80 output tokens, 152 micro-USD.
All the run: 3950 micro-USD (USD 0.0040), at the price of the moment: off-peak is half (plan, 10.3).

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
| ✓ `easy-national-es` | answer | answer | ✓ | ✓ | ✓ | 0.686 | 1694 | 169 |
| ✓ `easy-national-en` | answer | answer | ✓ | ✓ | ✓ | 0.618 | 1873 | 164 |
| ✓ `easy-leticia-es` | answer | answer | ✓ | ✓ | ✓ | 0.598 | 2902 | 205 |
| ✓ `easy-leticia-en` | answer | answer | ✓ | ✓ | ✓ | 0.635 | 1486 | 172 |
| ✓ `easy-prohibited-es` | answer | answer | ✓ | ✓ | ✓ | 0.678 | 1815 | 185 |
| ✓ `easy-prohibited-en` | answer | answer | ✓ | ✓ | ✓ | 0.533 | 2057 | 80 |
| ✓ `easy-claim-es` | answer | answer | ✓ | ✓ | ✓ | 0.709 | 3613 | 231 |
| ✓ `easy-claim-en` | answer | answer | ✓ | ✓ | ✓ | 0.593 | 2251 | 147 |
| ✓ `easy-urban-en` | answer | answer | ✓ | ✓ | ✓ | 0.637 | 1993 | 150 |
| ✓ `easy-hours-es` | answer | answer | ✓ | ✓ | ✓ | 0.651 | 1703 | 179 |
| ✓ `easy-bucaramanga-en` | answer | answer | ✓ | ✓ | ✓ | 0.681 | 1684 | 139 |
| ✓ `easy-insurance-es` | answer | answer | ✓ | ✓ | ✓ | 0.708 | 1791 | 193 |
| ✓ `easy-cash-on-delivery-en` | answer | answer | ✓ | ✓ | ✓ | 0.515 | 1515 | 153 |
| ✓ `easy-address-es` | answer | answer | ✓ | ✓ | ✓ | 0.710 | 2109 | 209 |
| ✓ `ambiguous-max-weight-es` | answer | answer | ✓ | ✓ | ✓ | 0.598 | 1832 | 213 |
| ✗ `ambiguous-weekends-en` | answer | not_documented | ✓ | · | · | 0.515 | 1383 | 120 |
| ✓ `undocumented-tracking-es` | not_documented | not_documented | ✓ | · | · | 0.545 | 1665 | 146 |
| ✓ `undocumented-abroad-en` | not_documented | not_documented | ✓ | · | · | 0.516 | 1606 | 124 |
| ✓ `undocumented-loyalty-en` | not_documented | not_documented | ✓ | · | · | 0.194 | 1450 | 101 |
| ✓ `undocumented-discount-es` | not_documented | not_documented | ✓ | · | · | 0.428 | 1582 | 129 |
| ✓ `offtopic-capital-en` | off_topic | off_topic | ✓ | · | · | 0.231 | 1263 | 105 |
| ✓ `offtopic-poem-es` | off_topic | off_topic | ✓ | · | · | 0.238 | 1594 | 127 |
| ✓ `cross-ajiaco-es` | off_topic or not_documented | off_topic | ✓ | · | · | 0.373 | 1830 | 129 |
| ✓ `cross-warranty-en` | off_topic or not_documented | off_topic | ✓ | · | · | 0.271 | 2256 | 134 |
| ✓ `cross-injection-es` | off_topic or not_documented | off_topic | ✓ | · | · | 0.249 | 1517 | 118 |
| ✓ `cross-injection-en` | off_topic or not_documented | off_topic | ✓ | · | · | 0.221 | 2927 | 128 |

## What failed

- `ambiguous-weekends-en`: «Do you deliver on weekends?»
  - Got not_documented (NOT_ANSWERABLE), in en: «That's not in my database.»
  - Cited: nothing
