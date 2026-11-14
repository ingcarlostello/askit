# askit-api

Python + FastAPI, managed with [uv](https://docs.astral.sh/uv/). Deployed on Railway with Root Directory `apps/api`. Postgres on Neon, with SQLAlchemy 2 (async) and Alembic.

## Run

```bash
uv sync
cp .env.example .env              # fill in the values
uv run --env-file .env alembic upgrade head
uv run --env-file .env uvicorn askit_api.main:create_app --factory --reload
```

Open http://localhost:8000/health (returns `{"status": "ok"}`) or http://localhost:8000/docs.

## Layout

```text
src/askit_api/
├── main.py        App factory: routers, middleware, exception handlers
├── core/          config (settings), db, errors, auth (Clerk), security, rate_limit, logging, i18n
├── assistant/     what the owner writes for the assistant: name, greetings, contact channel (GET and PUT /assistant)
├── businesses/    the owner's business (GET /businesses/me)
├── chat/          Test my bot (POST /chat/test): the answer with its sources, or the fixed refusal
├── conversations/ the questions and answers kept per conversation, also the usage record (GET /conversations)
├── documents/     upload, list, replace, delete and paste text; background processing; documents and chunks (pgvector)
├── embeddings/    EmbeddingProvider protocol + Voyage AI (the only module that calls Voyage)
├── ingestion/     format detection, one extractor per format, chunking (pure, no I/O)
├── limits/        the daily limits: the UTC day, the answer's time cap, Test my bot's count (GET /chat/test/quota)
├── llm/           LlmProvider protocol + DeepSeek (the only module that calls DeepSeek), prices
├── prompts/       versioned prompts (answer.v1.md, …)
├── retrieval/     the similarity search per business (ADR 0006)
├── storage/       FileStorage protocol + Cloudflare R2 (the only module that imports boto3)
├── suggestions/   the suggested questions, written by DeepSeek from the passages (GET /suggested-questions)
└── waitlist/      router → service → repository, plus models, schemas, constants
migrations/        Alembic (the owner role runs them; the app connects as askit_app)
tests/             Mirrors src/
```

Each feature package has the same roles (see `.claude/rules/askit-architecture-rules.md`, section 5): the router handles HTTP only, the service holds the rules, the repository talks to Postgres.

## Database roles

- `MIGRATIONS_DATABASE_URL`: the role that owns the tables. Only Alembic uses it.
- `DATABASE_URL`: `askit_app`, which owns nothing, so it can never bypass Row-Level Security. Migrations grant it only what the API needs.

New migration: `uv run --env-file .env alembic revision -m "describe the change"`. Never edit a migration that already ran on Neon; add a new one.

## Isolation between businesses

Every table with a `business_id` has a Row-Level Security policy for `askit_app`, on top of the `business_id` filter in each query. Call `bind_business(session, business_id)` (`core/db.py`) at the start of the request: from then on, every transaction of that session sees and writes only that business's rows, even after a commit. An unbound session sees nothing. Details and reasons: `docs/adr/0001-business-scoped-sessions-for-rls.md`.

## Dashboard sign-in

Dashboard endpoints take the Clerk session token in `Authorization: Bearer <token>`. The API checks it against Clerk's public keys (`CLERK_JWKS_URL`): RS256 signature, lifetime, a session id, and an authorized party (`azp`) among `ALLOWED_ORIGINS`. The owner's id comes only from that token. Any rejection is the same `401 UNAUTHORIZED`; if Clerk can't be reached, the request fails with a 500 instead of signing the person out.

`GET /businesses/me` returns the signed-in owner's business and creates it on the first call: one business per Clerk account, until Phase 8 creates it after payment. Its `name` is the one written in the Assistant, null until then.

## Assistant

`GET /assistant` returns what the owner wrote for their assistant (plan, 5.6; design 2d), and `PUT /assistant` saves all of it at once, as the form does.

- **Fields:** the business's name, one line of up to 60 characters, the same in both languages; a greeting in English and one in Spanish, up to 300 characters each, with line breaks; and a contact channel, a kind (`whatsapp`, `phone`, `email` or `url`) and its value, up to 200 characters. A number needs `+` and 8 to 15 digits, with spaces, dots, hyphens or parentheses if the owner likes; an email address must be valid; a web address starts with `http://` or `https://`.
- **Suggested questions** (`suggested_questions`): up to four of the owner's own, each in English, Spanish or both, one line of up to 80 characters, and no two that read the same once a missing language takes the other's text. They replace Askit's (see Suggested questions). `null` brings Askit's back, `[]` means none, and leaving the field out keeps them as they are.
- **Checks:** texts are trimmed and composed (NFC), and a blank one is stored as null. Control and format characters are rejected: tabs, line breaks outside a greeting, bidi overrides, zero-width spaces. The zero-width joiner stays, since emoji like the chef need it. A 422 names only the fields (`name`, `greeting_en`, `greeting_es`, `contact`), never what was written.
- **The replies:** the fixed refusals take the business's voice after the model runs, so the prompt doesn't change. An off-topic refusal names the business; one for what isn't documented ends with Askit's sentence for the channel ("I recommend contacting La Terraza on WhatsApp at …"). Without a name they say "this business". The answering path gets them through `ReplyVoiceSource`, which `AssistantService` implements, so `chat` never imports `assistant`. `GET /assistant` also returns both replies in each language, for the preview.
- **Table:** `assistant_settings`, one row per business, created on the first save, with Row-Level Security; `askit_app` can't delete it, and it goes with its business. Nothing the owner writes is logged.

## Documents

Dashboard endpoints, all for the signed-in owner's business (never a business id from the client):

- `GET /documents`: the documents, newest first, with `storage_used_bytes` and `storage_limit_bytes`.
- `POST /documents`: one file per request (multipart field `file`), so the browser can show each one's progress.
- `POST /documents/text`: a pasted text (`title`, `text`), saved as Markdown.
- `PUT /documents/{id}/file`: a new version of a document.
- `DELETE /documents/{id}`: the document, its chunks and its original.

**Validation:** each upload is checked by extension **and** by real content (`ingestion/detection.py`). Then the account's total, originals included, must stay within `MAX_STORAGE_MB`; a lock per business makes simultaneous uploads take turns.

**Storage:** the original goes to the private R2 bucket at `businesses/<business_id>/documents/<document_id>`, never under its file name. The document starts as `pending`.

**Processing:** after the response, a background task (`documents/processing.py`) does the following:

- reads the original from R2;
- extracts the text and splits it into chunks (`ingestion/`);
- embeds the chunks with Voyage `voyage-4`, 1024 dimensions (`embeddings/`);
- saves them in one transaction, with the document `ready`.

The task takes only ids, so running it twice changes nothing. A document replaced or deleted while processing keeps the new version, or nothing. How a run handles failures:

- A file that can't be read ends in `error` with its code (`FILE_UNREADABLE`, `NO_EXTRACTABLE_TEXT`).
- Any other failure (Voyage or R2 down) puts the document back in the queue.
- After 3 attempts it ends with `PROCESSING_FAILED`.

`GET /documents` queues again that business's documents whose task was lost, for example in a restart: 2 minutes queued, or 15 processing. Details: `docs/adr/0003-background-document-processing.md`.

**Size guard:** no request may be bigger than the storage allowance plus 64 KB (`413 REQUEST_TOO_LARGE`), and a body without a declared length is refused (`411`).

## Test my bot

`POST /chat/test` answers the owner's question the way the bot will answer customers:

1. **Search:** the question is embedded with Voyage (`query` mode) and compared with the business's passages; the 8 closest (measured in Phase 7) come back with their relevance and their document's format, which the sources panel labels (ADR 0006). With none, the answer is the fixed refusal and DeepSeek isn't called.
2. **Answer:** DeepSeek writes JSON with prompt `answer.v3`: the answer, whether it could answer, its language, and each cited passage with the exact sentence it relies on. A reply that isn't that JSON gets one more try.
3. **Checks:** an answer that can't answer, cites nothing, or cites a passage it wasn't given becomes the fixed refusal, in the question's language (the dashboard's if unknown), with the business's name and channel (see Assistant). A sentence that isn't in its passage only loses its highlight.
4. **Side by side** (`"mode": "side_by_side"`): the same question also goes to DeepSeek without documents (prompt `answer_without_documents.v1`), at the same time. If that fails, the real answer still comes back.

5. **Stored:** the question and its answer go into a test conversation, a new one unless the request sends `conversation_id`. The search's read transaction ends before DeepSeek is called, and the message is written in a transaction of its own, so no database connection waits on the model.

Each answer carries its tokens, latency and cost in micro-USD, at the peak or off-peak price of its moment (`llm/pricing.py`).

**The daily limit** (plan, 10.3): each business asks up to `TEST_QUESTIONS_PER_DAY` questions a day, the owner-list accounts too. The count starts again at 00:00 UTC.

- **Counted before the model:** the question takes its place before the search, in one statement, so two questions at once can't both take the last one. Refusals count, and a side-by-side question counts once. Past the limit: `429 TEST_LIMIT_REACHED`, with `Retry-After`.
- **Given back on a failure on Askit's side:** a provider error, storing the message, or the 50 s time cap (`limits/constants.py`, under the web's 60 s wait). The cap can cancel a query midway, so the session's connection is dropped and the question goes back on a fresh one; side by side, only the real answer uses the database, in the request's own task.
- **What's left:** each answer carries it in `quota`, and `GET /chat/test/quota` gives it before the first question.
- **Shared with the demo:** the UTC day and its reset (`limits/helpers.py`), the time cap, the 429's shape and the quota's (`DailyQuotaOut`). Each keeps its own count: the demo per account (`demo_question_counts`), Test my bot per business (`test_question_counts`, with Row-Level Security).

## Conversations

`GET /conversations` lists the business's 50 most recent conversations, newest first, with their first question and counts; `?channel=test` and `?answer=answered|refused` filter them. `GET /conversations/{id}` returns its questions in order, each with its answer and citations.

- **Tables:** `conversations` and `messages`, with Row-Level Security and composite keys like `documents` and `chunks`. `askit_app` can't change or delete a message.
- **Usage record (rules, 17):** each message keeps its answer's model, prompt version, number of LLM calls, tokens, cost and latency. The answer without documents of a side-by-side question keeps its own, in `without_documents`.
- **Citations are copies:** each cited passage is stored as it was shown, so a conversation keeps its sources when a document is replaced or deleted.
- **No visitor data** (plan, 6.1).

## Suggested questions

`GET /suggested-questions?locale=es` returns up to four questions for Test my bot (design 2b), in that language: the ones the owner wrote in the Assistant, or else the ones the business's documents answer.

- **The owner's come first:** read from the Assistant's settings through `OwnerQuestionsSource`, which `AssistantService` implements, so `suggestions` never imports `assistant`. No passages are read and the model isn't called, and they stay when the documents change. A question with no version in the language asked for shows in the other one.
- **Askit's own:** `GET /suggested-questions/generated` returns them in both languages, for the Assistant's editor, whether or not the owner wrote theirs. The rest of this section is how they're written.

- **Written once for each state of the passages:** each set is stored with a fingerprint of the business's passages (an md5 of their ids) and its prompt version. When no set matches the passages as they are now, DeepSeek writes one with prompt `suggested_questions.v1`, in English and Spanish at once. So the first request after a document changes waits for that call, a few seconds, and going back to earlier passages (a document added, then deleted) reuses their set.
- **What the model reads:** a sample, since all the documents don't fit in one call. The first passage of each document, then the second of each, newest documents first, up to 12 passages and 8,000 characters.
- **Checks:** a reply that isn't the expected JSON gets one more try. A question stays only if it names a passage the model was given, comes in both languages, fits a pill (80 characters) and repeats no other. A reply still invalid after the retry is stored as an empty set, since the same passages would get the same reply. If DeepSeek can't be reached, nothing is stored, and the next request tries again.
- **Table:** `suggested_questions`, with Row-Level Security. One row per set, which is also that call's usage record (model, prompt version, calls, tokens, cost and latency); `askit_app` can't change or delete one.

## Waitlist

`POST /waitlist` is called only by the web server, never by a browser: it requires the `X-Internal-Secret` header (`INTERNAL_API_SECRET`, the same value in Vercel and Railway). The web forwards the visitor's IP in `X-Client-IP`, used only in memory to allow 5 sign-ups per IP every 10 minutes. A new email and one already on the list both get `202`, so the API never reveals who signed up. No email is sent at sign-up: the only email is the launch notice.

## Checks

```bash
uv run ruff check .
uv run ruff format --check .
uv run mypy
docker compose -f test-db/compose.yaml up -d --wait
uv run python scripts/prepare_test_db.py
uv run --env-file .env.test pytest
```

Database tests run against a real Postgres with pgvector and need two URLs: `TEST_DATABASE_URL` (the owner role: migrations, cleanup and checks) and `TEST_APP_DATABASE_URL` (`askit_app`, the role the API under test uses, so Row-Level Security applies). Without both they are skipped and pytest says so; in CI that fails the run instead.

- **Docker, as in CI:** `test-db/compose.yaml` runs Postgres 18 with pgvector 0.8.6, the versions on Neon, with its data in memory. `scripts/prepare_test_db.py` migrates it, gives `askit_app` a login and writes both URLs to `.env.test` (git-ignored). The suite takes under a minute. `docker compose -f test-db/compose.yaml down` stops it.
- **Neon:** the `test` branch, with both URLs in `.env` (`uv run --env-file .env pytest`). To get the second one, run the password script against the test branch (see `docs/DEPLOYMENT.md`, Neon). Slower: about 13 minutes.

Tests never call Clerk, R2, Voyage or DeepSeek: they sign their own tokens with a local key and use in-memory fakes for storage, embeddings and the model.

## OpenAPI

The web generates its types from this API's OpenAPI. With the API running, run `npm run gen:api-types` in `apps/web` after changing a schema, and commit `src/lib/api/schema.d.ts` with the change. CI checks that it matches: `scripts/export_openapi.py` writes the OpenAPI without starting the server.
