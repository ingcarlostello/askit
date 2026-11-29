# ADR 0011: Account deletion: Polar first, then Askit's data, then Clerk

- **Status:** accepted
- **Date:** 2026-11-29

## Context

Ley 1581 gives every person the right to have their data deleted. Until 8.7, Askit served a deletion request by email: Carlos ran `scripts/delete_business.py --with-account` as the owner role, then deleted Polar's customer, the Clerk user and any `DASHBOARD_OWNER_IDS` entry by hand (plan, 8.4d).

8.7 lets an owner delete their account from Account. An account's data lives in four places:

- **Polar:** the customer, its subscription and its orders.
- **R2:** the originals, under `businesses/<business_id>/`.
- **Postgres:** the business and every table with its `business_id`; the account's rows without one (`accounts`, `subscriptions`, `demo_question_counts`).
- **Clerk:** the user that signs in.

The four can't share a transaction. A deletion can stop halfway, and a session can outlive it.

## Decision

- **`DELETE /account` runs in one order** (`account.service.AccountDeleter`), and every step is safe to repeat:
  1. **Polar's customer is deleted with `anonymize=true`**, by its external id, the Clerk id: its subscription is canceled at once and its personal data anonymized. A 404 (an account that never bought) counts as done. This goes first: if Polar fails, nothing of Askit's is gone, and the person is never charged again for an account that no longer exists.
  2. **8.4's deletion core** (ADR 0010), now as `askit_app`:
     - the business is bound for Row-Level Security; migration 0015 lets `askit_app` delete only the bound business, never a demo one;
     - under the business's storage lock, its R2 prefix is emptied;
     - then, in one commit: the business, every table with its `business_id` by cascade, the link's address retired for 12 months, the account's rows, and the tombstone.
  3. **The web deletes the Clerk user last** (8.7e2), with its own server's secret key.
- **A recent first factor is required:** the session token's `fva` claim must say the first factor was verified at most 10 minutes ago, else 403 `REVERIFICATION_REQUIRED`. The web asks Clerk to reverify and tries again.
- **A retry finishes a partial deletion.** `DELETE /account` accepts an account whose tombstone exists, so a run that stopped after the commit (Clerk's step failed) can run again: Polar answers 404, the core finds no business and writes the tombstone again.
- **The tombstone keeps the account empty meanwhile:** the dashboard, `GET /billing/status` and Account answer 403 `ACCOUNT_DELETED` (8.7a), so a session that outlives the deletion never brings back a business or an account row. Polar's later webhooks for the account are ignored (8.4a's guard). The tombstone is purged after 30 days, as the owner role.
- **Only dashboard accounts delete themselves:** comp, and an open or limited subscription. A demo-only account keeps the email procedure, and a demo business's owner gets 409 `DEMO_BUSINESS_OWNER` until its mark is off.

### What stays a while

- **Polar's orders,** with the anonymized customer: tax records Polar keeps as merchant of record.
- **Neon's recovery window:** a deleted row can be restored from history for the branch's retention.
- **Resend's logs** of the emails sent: Resend's own retention.
- **The tombstone,** 30 days, and **the retired link address,** 12 months: only the Clerk id and the address, no personal data.

## Alternatives considered

- **Clerk first, then a webhook deletes the rest.** Clerk's `user.deleted` webhook would start the deletion, but a failure after Clerk's step leaves data behind with no session to retry it from, and it needs a second webhook endpoint.
- **Clerk's own self-deletion.** It deletes only the Clerk user. It stays off in both instances (8.4), so the only way out is Account's, which runs every step.
- **Soft delete with a grace period.** A recoverable deletion is a second state to keep everywhere. The plan keeps an ended plan's data 30 days instead; a deletion the person asks for is final.

## Consequences

- `askit_app` deletes and writes what the deletion core needs (migration 0015). The core binds the business itself, so the owner-role script runs it unchanged.
- `POLAR_ACCESS_TOKEN` needs `customers:write`, which it has had since 8.4.
- Both Clerk instances must put `fva` in their session tokens: tokens v2 carry it, checked on development on 2026-11-29.
- The web's last step (8.7e2) runs inside Clerk's reverification and deletes the Clerk user with `CLERK_SECRET_KEY`; if it fails, a retry repeats the whole order.
