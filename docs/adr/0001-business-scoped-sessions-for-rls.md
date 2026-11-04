# ADR 0001: Business-scoped sessions for Row-Level Security

- **Status:** accepted
- **Date:** 2026-11-04
- **Phase:** 4a

## Context

Isolation between businesses is the product's core promise. Every query on business data filters by `business_id`, and Row-Level Security in Postgres is a second barrier in case a query forgets the filter (architecture rules, 16; decision D10).

A policy needs to know which business the current transaction works for, and that value must never leak to another request. The app connects through a connection pool, so anything set at session level (`SET`, `set_config(..., false)`) would survive on the connection and reach the next request. Services also commit in the middle of a request, which ends any value set per transaction.

## Decision

- **The setting.** The business id lives in the custom setting `app.business_id`. It is set per transaction with `SELECT set_config('app.business_id', :business_id, true)`: the parameterized form of `SET LOCAL`, which takes no bind parameters.
- **The session.** Every `AsyncSession` of the app runs on a sync session class, `BusinessScopedSession` (`apps/api/src/askit_api/core/db.py`). An `after_begin` listener on it re-applies the business stored in `session.info` at the start of every transaction, so the scope survives mid-request commits.
- **Binding.** `bind_business(session, business_id)` stores the id in `session.info`. If a transaction is already open, typically the lookup that found the business, it applies the setting right away. One session works for one business and is bound at the start of the request, before any savepoint.
- **The policies.** On every table with `business_id` (today `documents` and `chunks`), the policy applies to `askit_app` for both `USING` and `WITH CHECK`: `business_id = NULLIF(current_setting('app.business_id', true), '')::uuid`.
  - With no business bound nothing matches, so a missing binding fails closed.
  - `NULLIF` covers connections that already used the setting, where later transactions read `''` instead of NULL.
- **No `FORCE`.** The table owner (migrations, test cleanup) is not subject to the policies; the app role `askit_app` owns nothing and has no `BYPASSRLS`.
- **Composite foreign key.** Foreign key checks bypass Row-Level Security, so `chunks` references `documents (business_id, id)` with a composite key: a chunk can't point at another business's document.

## Alternatives considered

- **`SET LOCAL` with the id formatted into the SQL.** It needs string-built SQL, which the rules forbid.
- **Session-level `SET` reset on checkin.** It depends on every code path resetting it; one miss leaks a business into the next request.
- **Setting the value only once per request.** The first commit in a service would silently drop it, and later queries would see nothing.
- **A separate database role per business.** It doesn't scale and needs a pool per business.

## Consequences

- One extra round trip per transaction on bound sessions (about 1 ms in the same region).
- Code must reach the database through the session. `engine.connect()` skips the listener and sees no business rows: it fails closed, but confusingly.
- Background tasks (sub-phase 4d) open their own session and bind the `business_id` they receive. They can't scan across businesses as `askit_app`, so stuck documents are recovered per business.
- Tests connect the API as `askit_app` (`TEST_APP_DATABASE_URL`), so the policies run in tests as in production. Each barrier is tested on its own: the policies in `tests/documents/test_rls.py` and, from 4c, the query filter as the owner.
