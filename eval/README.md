# Eval

Askit's evaluation sets and scripts (plan, Phases 7 and 9). They call the API like a client, through its evaluation endpoint, and never import from `apps/` (architecture rules, 1). Answers are judged by rules, with no model as judge.

## What's here

- `businesses/<business>/documents/`: each fictional business's documents, synthetic, in Spanish or English. The public demo uses the same files, so the evaluation measures what visitors get.
- `businesses/<business>/questions.toml`: each demo business's question set, half in Spanish and half in English: 36 for La Terraza, 26 each for Bolt & Byte and Logística Express. Each question says which results are right, which source an answer must cite (a file, and its section, row, page or slide) and which facts it must contain. La Terraza's header explains the fields.
- `run.py`: runs a question set against the business of its folder and writes `results/<date>-<label>.json` (every answer, as the API gave it) and `results/<date>-<label>.md` (the summary).
- `compare.py`: compares two runs.
- `threshold.py`: what each similarity threshold would do to a run, with no new calls.
- `rescore.py`: scores saved runs again with the current set, when its rules change, so old and new runs are judged the same way.
- `businesses/la-terraza/uncovered.toml` and `grouping.py`: the cut that groups uncovered questions (plan, 8.5a1). 74 refused questions in 24 groups by meaning, Spanish and English, with near misses that share words but ask for something else. The script compares them through `/eval/similarities`, with the chat's own question vectors, and sweeps the cut: the one to use is the lowest that no pair from different groups reaches (precision first). It writes `results/<date>-grouping.json` and `.md`.
- `scoring.py` and `report.py`: the rules that judge an answer and the summary. Pure functions, tested in `tests/`.

## Fictional businesses

The three demo businesses (plan, Phases 7 and 9). Their documents are synthetic, and between them they cover the seven formats.

- `la-terraza/`: the restaurant, in Spanish. Its menu (`carta.csv`), FAQ (`preguntas-frecuentes.md`), policies (`politicas.docx`) and opening hours and location (`horarios-y-ubicacion.txt`): 43 passages.
- `bolt-and-byte/`: an online store of electronics accessories, in English. Its catalog (`catalog.xlsx`), returns and warranty (`returns-and-warranty.pdf`) and shipping and payments (`shipping-and-payments.md`): 39 passages. Prices are whole US dollars, so a fact never depends on the decimal separator.
- `logistica-express/`: a courier, in Spanish. Its rates (`tarifas.md`), coverage (`cobertura.xlsx`), how to send a package (`como-enviar.pptx`) and claims and returns (`reclamos-y-devoluciones.pdf`): 40 passages.

Each business is a normal business of its own Clerk account, marked as a demo business (`docs/DEPLOYMENT.md`, "The demo businesses"). To load one, sign in as its owner, write its name in Assistant and upload its files from Documents. In development the accounts are `la-terraza+clerk_test@example.com`, `bolt-and-byte+clerk_test@example.com` and `logistica-express+clerk_test@example.com`, which sign in with the code `424242`.

Some questions must stay without an answer, so keep these topics out of each business's documents when editing them, or the evaluation's undocumented questions stop meaning anything:

- **La Terraza:** parking, bitcoin, deliveries and live music.
- **Bolt & Byte:** stock levels, order tracking, discounts and voice assistants.
- **Logística Express:** package tracking and shipping abroad.

Another business may document a topic one of them leaves out: that's what the questions that try to mix businesses rely on.

## Running it

1. In `apps/api/.env`, set `EVAL_ENDPOINT_ENABLED=true` (development only) and start the API (`CLAUDE.md`, "Run locally").
2. In `eval/`, copy `.env.example` to `.env`: the API's URL, its `INTERNAL_API_SECRET` and each demo business's id in that database, one variable per folder (`EVAL_BUSINESS_ID_BOLT_AND_BYTE` for `businesses/bolt-and-byte/`).
3. From `eval/`. Without `--set`, a run asks La Terraza:

```bash
uv sync
uv run --env-file .env python run.py --label baseline
uv run --env-file .env python run.py --label bolt-and-byte-baseline --set businesses/bolt-and-byte/questions.toml
uv run --env-file .env python run.py --label logistica-express-baseline --set businesses/logistica-express/questions.toml
uv run --env-file .env python run.py --label top-k-3 --top-k 3
uv run --env-file .env python run.py --label pro --model deepseek-v4-pro
uv run --env-file .env python run.py --label low-threshold --threshold 0.1
uv run python threshold.py results/<date>-low-threshold.json
uv run python compare.py results/<date>-baseline.json results/<date>-top-k-3.json
uv run --env-file .env python grouping.py
```

`--only id1,id2` runs a few questions. A run of the whole set costs a few thousandths of a dollar; off-peak, half (plan, 10.3).

Chunking is compared by running the set before and after a reindex (`apps/api/scripts/reindex_documents.py`): it changes the passages themselves, not a setting of the answer.

## Results

`results/` keeps every run and the comparisons between them. The current baselines, with top-k 8, threshold 0.18, `deepseek-flash` and `answer.v3`:

| Business | Baseline | Passed |
|---|---|---|
| La Terraza | `2026-11-11-answer-v3` | 35 of 36 |
| Bolt & Byte | `2026-11-30-bolt-and-byte-baseline` | 26 of 26 |
| Logística Express | `2026-11-30-logistica-express-baseline` | 25 of 26 |

A pull request that changes prompts, chunking, top-k, the threshold or the model runs every set. Each must pass at least its baseline minus one question, with its 8 suggested questions; a run that misses by one gets one more try (architecture rules, 18).

Rules don't catch everything: read the run's answers too. The first draft of `answer.v3` passed "¿Tienen platos sin lácteos?" with an answer about gluten; that question now has to mention dairy.

Known noise: an answer now and then cites nothing (`NO_CITATION`) and becomes the refusal, as Bolt & Byte's suggested questions did once in 40 answers at 0.18 (2026-11-30); and "Do you deliver on weekends?" is refused every time, though the search finds Logística Express's hours.

## Checks

```bash
uv run ruff check
uv run ruff format --check
uv run mypy
uv run pytest
```

They run locally; CI doesn't run them (plan, Phase 7).
