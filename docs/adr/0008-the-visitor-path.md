# ADR 0008: The visitor path: askit.site's server asks for the visitor

- **Status:** accepted
- **Date:** 2026-11-17

## Context

Phase 8 opens each business's assistant to its own customers: a public link, `askit.site/c/<address>` (8.2), and a widget on the business's site (8.3). Their visitors have no account, so nothing can check who they are. Every question still spends the business's monthly questions and Askit's DeepSeek balance.

- The plan (10.3) asks for a spam block on the visitor and their IP, combined, before any search or model call. Neither a visitor's cookie alone nor their IP alone is enough: cookies can be cleared, and many people share an IP.
- Until now, the browser never called the API with anything but a Clerk session: the dashboard and the demo. The only other caller is our web server, with `INTERNAL_API_SECRET`: the waitlist and the demo's questions.
- The API runs as one process and one replica (plan, Phase 8).

## Decision

- **Only askit.site's server calls the visitor endpoints,** under `/visitor/…`, with the internal secret and the visitor's IP in `X-Client-IP`, as the demo's questions already do. A browser never reaches them, and they never take a Clerk token.
- **The visitor token.** The API signs it with `VISITOR_TOKEN_SECRET`: `v1.<random id>.<issued at>.<HMAC-SHA256>`, valid 24 hours.
  - Each answer returns it, the same one while it lasts, with its expiry. A missing, forged or expired token gets a new one, so it counts as a new visitor.
  - The web keeps it in a partitioned `__Host-askit_vid` cookie that only the question's server action sets, never the page's load, and in the page's memory, never in browser storage (8.2d). In the widget, where a browser may drop the cookie, the memory keeps the chat going.
  - It's only a key for the spam guard: never stored, never logged.
- **The spam guard** (8.2a) lives in the API's memory. It counts each business on its own, by visitor and by IP, and keeps only keyed fingerprints of the questions.
  - A blocked visitor bars the new visitors from that IP on that business.
  - Questions to an address no business has count together, under `link:unknown`.
- **The order of checks**, all before the model (rules, 17):
  1. the business (an unknown address gets 404 `LINK_NOT_FOUND`, after the spam guard);
  2. the spam guard (429 `SPAM_BLOCKED`, with the time it lifts);
  3. the per-IP backup, 60 questions an hour per business and IP (429 `RATE_LIMITED`);
  4. whether the link answers: it's on, its business has a name, and until 8.4 its owner is on `DASHBOARD_OWNER_IDS`;
  5. the month's questions, reserved in one statement;
  6. the similarity threshold, the model and the citation check.

  A question that fails on Askit's side gives its place back, to the month and to the spam guard.
- **One answer for every closed link:** 403 `CHAT_NOT_AVAILABLE`, whether it's off, unnamed, its owner is off the list, or its month is used. The visitor isn't told which, nor given the business's channel (design 2e).
- **The page's data** (`GET /visitor/link/{slug}`) never calls the model. Askit's suggested questions show only once the owner's dashboard has written them.

## Alternatives considered

- **The browser calls the API directly,** with CORS: the visitor's IP would be the API's to read, but the API would face the open internet with no secret, and the cookie would belong to `api.askit.site`.
- **A visitor id made in the browser:** anyone could make up as many as they want. A signed one costs nothing to check.
- **Storing visitors in Postgres:** the spam guard needs only the last minutes, and storing visitors adds personal data the policies would have to cover. Held in memory, nothing outlives an hour.
- **The IP alone:** one shared wifi would block a whole restaurant.
- **Separate answers for each closed link:** they would tell strangers whether a business's month is used, or that its owner hasn't paid.

## Consequences

- A script with our server's headers can't exist without the internal secret. Through askit.site's server, a script can still spend a business's questions, but only up to the spam guard, the per-IP backup and the monthly limit.
- A second API process or replica would split the spam guard and the backups: moving their state to Postgres needs a new ADR and a policy change.
- Changing `VISITOR_TOKEN_SECRET` gives every visitor a new token, which only resets the spam guard's view of them.
- A visitor on a shared IP where someone was just blocked can be turned away on their first question, for up to `SPAM_BLOCK_MINUTES`. Visitors already chatting there aren't.
- The widget (8.3) reuses the token, the spam guard and the order, with its own embed token for the host site.
