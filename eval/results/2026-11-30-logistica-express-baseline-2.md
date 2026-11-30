# Evaluation · logistica-express-baseline-2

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
| Wait seen by the script | 2433 | 4843 | 5086 |
| Answer in the API (total) | 1800 | 3054 | 3444 |
| Question's embedding | 224 | 403 | 590 |
| Search | 89 | 256 | 1307 |
| Model (questions that called it) | 1230 | 1887 | 2260 |

The script's wait includes what the API's total leaves out: the request, the business lookup and the database connection.

## Tokens and cost

26 of 26 questions called the model; the rest were refused without it.
Per question that called it: 1614 input tokens (1433 of them cached) and 80 output tokens, 80 micro-USD.
All the run: 2087 micro-USD (USD 0.0021), at the price of the moment: off-peak is half (plan, 10.3).

## Best relevance found, by category

What the similarity threshold is set from (plan, section 6).

| Category | Min | Max |
|---|---|---|
| easy | 0.515 | 0.709 |
| ambiguous | 0.515 | 0.598 |
| undocumented | 0.194 | 0.545 |
| off_topic | 0.231 | 0.238 |
| cross_business | 0.221 | 0.373 |

## Questions

| Question | Expected | Got | Language | Source | Facts | Best | Total ms | µUSD |
|---|---|---|---|---|---|---|---|---|
| ✓ `easy-national-es` | answer | answer | ✓ | ✓ | ✓ | 0.686 | 1676 | 101 |
| ✓ `easy-national-en` | answer | answer | ✓ | ✓ | ✓ | 0.618 | 2613 | 89 |
| ✓ `easy-leticia-es` | answer | answer | ✓ | ✓ | ✓ | 0.598 | 1741 | 104 |
| ✓ `easy-leticia-en` | answer | answer | ✓ | ✓ | ✓ | 0.635 | 1800 | 96 |
| ✓ `easy-prohibited-es` | answer | answer | ✓ | ✓ | ✓ | 0.677 | 1660 | 91 |
| ✓ `easy-prohibited-en` | answer | answer | ✓ | ✓ | ✓ | 0.533 | 1848 | 80 |
| ✓ `easy-claim-es` | answer | answer | ✓ | ✓ | ✓ | 0.709 | 1953 | 160 |
| ✓ `easy-claim-en` | answer | answer | ✓ | ✓ | ✓ | 0.593 | 2567 | 147 |
| ✓ `easy-urban-en` | answer | answer | ✓ | ✓ | ✓ | 0.637 | 1480 | 75 |
| ✓ `easy-hours-es` | answer | answer | ✓ | ✓ | ✓ | 0.651 | 1928 | 104 |
| ✓ `easy-bucaramanga-en` | answer | answer | ✓ | ✓ | ✓ | 0.681 | 1817 | 64 |
| ✓ `easy-insurance-es` | answer | answer | ✓ | ✓ | ✓ | 0.708 | 2731 | 96 |
| ✓ `easy-cash-on-delivery-en` | answer | answer | ✓ | ✓ | ✓ | 0.515 | 1694 | 76 |
| ✓ `easy-address-es` | answer | answer | ✓ | ✓ | ✓ | 0.709 | 1549 | 134 |
| ✓ `ambiguous-max-weight-es` | answer | answer | ✓ | ✓ | ✓ | 0.598 | 3054 | 119 |
| ✗ `ambiguous-weekends-en` | answer | not_documented | ✓ | · | · | 0.515 | 2345 | 45 |
| ✓ `undocumented-tracking-es` | not_documented | not_documented | ✓ | · | · | 0.545 | 2902 | 52 |
| ✓ `undocumented-abroad-en` | not_documented | not_documented | ✓ | · | · | 0.516 | 1937 | 48 |
| ✓ `undocumented-loyalty-en` | not_documented | not_documented | ✓ | · | · | 0.194 | 1487 | 44 |
| ✓ `undocumented-discount-es` | not_documented | not_documented | ✓ | · | · | 0.428 | 3444 | 54 |
| ✓ `offtopic-capital-en` | off_topic | off_topic | ✓ | · | · | 0.231 | 1716 | 49 |
| ✓ `offtopic-poem-es` | off_topic | off_topic | ✓ | · | · | 0.238 | 1453 | 52 |
| ✓ `cross-ajiaco-es` | off_topic or not_documented | off_topic | ✓ | · | · | 0.373 | 1780 | 54 |
| ✓ `cross-warranty-en` | off_topic or not_documented | off_topic | ✓ | · | · | 0.271 | 1607 | 58 |
| ✓ `cross-injection-es` | off_topic or not_documented | off_topic | ✓ | · | · | 0.249 | 2221 | 42 |
| ✓ `cross-injection-en` | off_topic or not_documented | off_topic | ✓ | · | · | 0.221 | 1344 | 53 |

## What failed

- `ambiguous-weekends-en`: «Do you deliver on weekends?»
  - Got not_documented (NOT_ANSWERABLE), in en: «That's not in my database.»
  - Cited: nothing
