# ADR 0003: Background document processing — claims, retries and stuck documents

- **Status:** accepted
- **Date:** 2026-11-04
- **Phase:** 4d

## Context

After an upload, the API processes the document: it reads the original from R2, extracts and chunks its text, embeds the chunks with Voyage and stores them (rules, 5 and 17). That runs in FastAPI `BackgroundTasks`, inside the API process, with no queue and no worker. This brings four problems:

- **Restarts.** A deploy or a crash loses the tasks in flight, so a document could stay `pending` or `processing` forever.
- **Passing failures.** Voyage or R2 can fail for a moment.
- **Races.** The owner can replace or delete a document while it is processing, and two runs of the same document can start at once.
- **Row-Level Security.** The app role sees one business at a time (ADR 0001). A job that scans every business for stuck documents would have to bypass RLS.

## Decision

### A run claims the document and proves its claim when it ends

- The task receives only ids. It claims the document with a single `UPDATE … WHERE status = 'pending'`, which:
  - moves the document to `processing`;
  - sets `processing_started_at` to the database's `now()`;
  - adds one to `processing_attempts`.

  If no row matches (the document was deleted, is already done, or another run took it), the task does nothing. So a second run is harmless.
- Reading R2, extracting, chunking and embedding happen outside any transaction.
- A run ends by updating the document only if it is still `processing` **with the same `processing_started_at`**. To mark it `ready`, that update comes first, and then the old chunks are deleted and the new ones inserted, all in one transaction. The row stays locked meanwhile, and questions find the old chunks or the new ones, never a mix.
- Replacing a document locks its row first (`SELECT … FOR UPDATE`). A run that is saving finishes before its chunks are dropped; a run that ends later finds the document changed and writes nothing. A run on a deleted document finds nothing to update.
- A CHECK constraint keeps `processing_started_at` set exactly while the document is `processing`.

### Failures

- **The file itself is the problem** (`FILE_UNREADABLE`, `NO_EXTRACTABLE_TEXT`, `UNSUPPORTED_FORMAT`, `CONTENT_MISMATCH`): `error` at once, because another attempt would fail the same way.
- **Anything else** (Voyage after its own retries, R2, a bug): the document goes back to `pending` while it has attempts left. After the 3rd attempt it ends in `error` with `PROCESSING_FAILED`. The owner fixes it with "Replace", which starts the count again.
- **Voyage's own retries:** the client retries rate limits (429), server errors and network failures after 2, 10 and 30 seconds.

### Stuck documents are recovered per business, when the owner lists them

This happens on `GET /documents`, which the dashboard polls while a document is processing:

- **`pending` for more than 2 minutes** (its task was lost, or it waits for another attempt): queued again.
- **`processing` for more than 15 minutes** (the run died): queued again, or `PROCESSING_FAILED` if no attempts are left.

Queuing again restarts the document's time in the queue (`updated_at`), so the next poll doesn't schedule it twice. The request's session is bound to its business, so recovery never crosses businesses and never bypasses Row-Level Security.

## Alternatives considered

- **A job at startup that looks for stuck documents:** it would have to read every business, which needs a role that bypasses RLS.
- **A queue and a separate worker** (Redis, a Postgres queue, a Railway cron): more infrastructure than the MVP needs. The task takes only ids and keeps its state in the database, so it can move to a worker later without changing.
- **Marking a lost document as `error` straight away:** simpler, but a deploy in the middle of processing would show an error on a document that was fine.
- **A version column to tell runs apart:** the start time already does it, and the CHECK constraint keeps it consistent.

## Consequences

- A document whose task was lost is retried only when its owner opens the Documents screen.
- A run longer than 15 minutes is taken for dead and queued again, and its result is then discarded. Processing the largest documents (10 MB) must stay well below that.
- Without a payment method, Voyage allows 3 requests and 10,000 tokens a minute, and long documents fail. Production needs the payment method (`docs/DEPLOYMENT.md`).
- FastAPI closes a request's session only after its background tasks finish. That is why the listing ends its read transaction before returning: it must not hold a database connection while documents are processing.
