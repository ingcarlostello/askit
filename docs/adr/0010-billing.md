# ADR 0010: Billing: Polar is the source of truth, Askit keeps a copy

- **Status:** accepted
- **Date:** 2026-11-24

## Context

Phase 8.4 lets any signed-up account buy Pro (USD 19.99 a month) in Polar's hosted checkout, with the same Clerk account, and get its own dashboard. Polar is the merchant of record: it charges, retries failed renewals, and runs the customer portal where an owner cancels or updates a card. Until now the dashboard, the link and the widget were open only to the comp accounts in `DASHBOARD_OWNER_IDS` (plan, 7g).

- The plan (10.3) sets the lapses: a canceled plan works until its period ends; after a failed renewal the link and the widget answer 7 more days; an ended plan's data is kept 30 days, then deleted with its originals.
- The monthly limit follows Polar's billing cycle, not the calendar month; comp keeps the calendar month.
- Every dashboard request, and every visitor question, needs to know the owner's access in milliseconds, with no call to Polar.

## Decision

- **Polar is the source of truth.** Askit keeps a copy of each subscription of the Pro product (`subscriptions`, migration 0012), from Polar's signed webhooks (8.4a):
  - the signature is checked by hand on the raw body, with the Standard Webhooks key and Polar's first one, as Polar's SDKs do;
  - each `webhook-id` is processed once (`processed_webhook_events`);
  - the newest state wins, by Polar's `modified_at`, in SQL, so a late delivery never takes a subscription back;
  - an event for another product, or whose customer has no Clerk id, is only recorded.

  The copy keeps no email, name or address. 8.4c adds a confirm call that copies a paid checkout when the webhook is late, through the same save.
- **One pure helper turns an account into its access** (`billing.helpers.account_access`), with "now" as a parameter:
  - **`open`:** a comp account (`DASHBOARD_OWNER_IDS`); an active subscription, also one canceled for the end of its period until that end; and a failed renewal during its 7 days of grace (from Polar's `past_due_at`).
  - **`limited`:** a failed renewal past its grace; unpaid or paused billing; and an ended plan while its data is kept, 30 days from its end. A cancellation whose period passed counts as ended at that end, before its webhook arrives.
  - **`pending`:** a checkout started in the last hour (8.4c records it with the consent) that no subscription came from yet, or Polar's `incomplete`. Polar's webhook arrives seconds after paying; the hour keeps an abandoned checkout from waiting longer.
  - **`none`:** never paid, Polar's `incomplete_expired`, or an ended plan whose 30 days passed.

  The newest subscription decides: Polar allows one at a time, so an older one has ended. The helper also says until when the data is kept: once the plan ended, and already while it's canceled for its period's end, so Billing can say it before the end (8.4f).
- **The period** comes with the access and is never empty: Polar's current period with a subscription, the calendar month in UTC otherwise. When Polar's period has passed and the renewal hasn't arrived by webhook, the next period of the same length starts at its end, which is where Polar's will.
- **Who uses it:**
  - **The dashboard** (`get_dashboard_owner`): `open` passes; otherwise 403 `SUBSCRIPTION_PENDING`, `SUBSCRIPTION_ENDED` (limited) or `DASHBOARD_NOT_AVAILABLE`. The business is created by the first dashboard request with access, never by the webhook.
  - **The link and the widget** answer only while the owner's access is `open`, and count by its period.
  - **`GET /billing/status`** answers any signed-in account, so a lapsed one can still see its plan and pay. Once the account has access it keeps its email, from the `email` claim both Clerk instances add to the session token, and, the first time, the page's language. An abandoned checkout leaves no email.
- **Deletion, always in one order** (8.4d's scripts, then 8.7): under the business's storage lock, the R2 prefix is emptied first, then the rows go in one commit; a rerun repeats both. With the account, a tombstone (`deleted_accounts`) makes the webhook ignore its later events. The business's link address is retired for 12 months (`retired_public_slugs`).

## Alternatives considered

- **Asking Polar on every request:** a network call per dashboard request and per visitor question, and an outage at Polar would close every dashboard.
- **Polar's `customer.state_changed` alone:** it says what the customer has now, but not the period, the grace or the end, which Askit needs to count and to keep data.
- **Polar's benefits to grant access:** they'd tie access to Polar's own revocation timing; the plan's grace and retention are Askit's.
- **A stored access state updated by the webhook:** it would go stale at the grace's and retention's ends, when no event arrives. Computing it from dates at read time can't.
- **Creating the business from the webhook:** the webhook has no session, and a business made for an account that never opens the dashboard is data with no use.

## Consequences

- Access is exactly as fresh as the copy. A missed webhook is fixed by Polar's retries, a redelivery from Polar's dashboard, or 8.4c's confirm call.
- Comp accounts never touch billing's tables: `DASHBOARD_OWNER_IDS` stays the list of accounts with the dashboard and no subscription.
- A failed renewal's notice (8.4f) and the 80% and 100% warnings (8.6) read the same helper.
- Changing the grace, the retention or the pending window is a change to `billing/constants.py` and its tests, and the legal texts promise the first two.
