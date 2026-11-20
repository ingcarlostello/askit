# ADR 0009: The widget: its key, its sites and the embed token

- **Status:** accepted
- **Date:** 2026-11-20

## Context

8.3 puts each business's assistant on the business's own website. The owner pastes one line, `<script src="https://askit.site/widget.js" data-key="pk_…" async></script>`. It draws a bubble, and the bubble opens the chat in an iframe to `askit.site/{en|es}/embed/<key>`.

- The snippet is in every page of that site, so its key isn't secret. Anyone can copy it to another site, and every question spends the business's month and Askit's DeepSeek balance.
- The rules (16) asked for the allowed domains to be checked twice: `frame-ancestors` on the embed page, and an Origin/Referer check in the API.
  - Inside the iframe, the requests come from askit.site's own page, so their Origin and Referer name askit.site, not the host site.
  - Visitors never call the API directly: askit.site's server does (ADR 0008).

## Decision

- **The key:** `businesses.public_key`.
  - It's "pk_" and 20 hexadecimal characters from `gen_random_uuid()` (74 random bits), unique, and never changed: `askit_app` can't update it (migration 0011).
  - It names the widget; it doesn't protect it.
- **The sites:** the owner lists up to 20 in the dashboard.
  - Each one is parsed strictly into an origin, since it ends up in a header: `https://<host>`. In development only, with `WIDGET_LOCAL_ORIGINS`, also `http://localhost` and `http://127.0.0.1` with a port.
  - No sites, no widget.
- **Two barriers:**
  1. **In the browser:** the embed page's Content-Security-Policy `frame-ancestors` names only the site the window opened on.
     - The loader puts that site in the window's address (`?site=<origin>`), and askit.site's proxy checks it on each load against `GET /visitor/widget/{key}/frame` (8.3e). Naming that site alone makes the browser check that the page around the window is that site (decided at 8.3e's kick-off).
     - Any refusal gets `'none'` and no page: 403 for a top-level visit (`Sec-Fetch-Dest: document`), a missing site, a site off the list or a closed widget; 404 for an unknown key; 503 when the API doesn't answer within 3 s (plan, v112).
     - `next.config.ts` keeps `X-Frame-Options` and `frame-ancestors 'self'` on every other path.
  2. **On the server, the embed token:**
     - The window's page, `GET /visitor/widget/{key}?site=<origin>`, comes with a token the API signs with `VISITOR_TOKEN_SECRET`: `e1.<key>.<site>.<issued at>.<HMAC-SHA256>`, valid 12 hours. The site has to be on the list, or the page gets 403 `SITE_NOT_ALLOWED`.
     - Every question carries the token. It's refused when the token isn't valid for this widget (403 `EMBED_TOKEN_EXPIRED`), or when its site is no longer on the list (403 `SITE_NOT_ALLOWED`). Neither refusal counts toward the month, so removing a site stops the windows already open on it.
     - Each kind of token starts with its own version, which the signature covers, so a visitor token is never read as an embed token, nor the reverse.
- **The same path as the link** (ADR 0008):
  - A channel spec (`visitor/channel_specs.py`) holds what differs:
    - the widget is found by its key;
    - its chats are stored in the `widget` channel;
    - unknown keys count together under `widget:unknown`;
    - its open check: on, with sites, and the token's site on the list.
  - The order stays the same: the business, the spam guard, the per-IP backup (shared with the business's link), whether the channel answers, then the month.
- **The frame answers only while the widget answers:** on, with sites, named, its owner on the list until 8.4, and questions left this month. In every other case it's 403 `CHAT_NOT_AVAILABLE`, the same for each reason. The loader then draws no bubble, so a stranger can't tell a closed widget from a used month.
- **The logo** reaches the browser through askit.site as well (8.3c): `GET /logos/{key}?v=` takes the internal secret and the visitor's IP, and is cached for good at its version.
- **The loader** (8.3g) is built into `askit.site/widget.js`, cached for 5 minutes. It draws the bubble in a shadow root only when askit.site confirms the page's origin is on the list, and creates the iframe on the first click.
  - The confirmation is `askit.site/api/widget/<key>`. It reads the `Origin` header the browser sends, which no script on the page can change, and checks it against `GET /visitor/widget/{key}/frame`.
  - Only for a listed site does it answer, readable by that origin alone (CORS): the bubble's name, color, corner and texts, in the visitor's language. Anything else gets no body, and no bubble shows.
  - Its styles go in a constructed stylesheet, which a site's own `style-src` doesn't block (8.3h). A site with a Content-Security-Policy only allows `https://askit.site` in `script-src`, `connect-src` and `frame-src`, as Widget & link says.

## Alternatives considered

- **An Origin/Referer check in the API:** from inside the iframe, both name askit.site. The host site's address reaches askit.site only in the frame's own request, and a site's `Referrer-Policy` can drop it.
- **A secret per site:** it would sit in the site's HTML, as public as the key.
- **`frame-ancestors` alone:** it only stops a browser from showing the window. A script asking through askit.site's server would still get answers.
- **`frame-ancestors` with the whole list:** a page on one listed site could open the window claiming another, and get a token for it.
- **The embed token in browser storage:** the window keeps it in memory, like the visitor token, and a reload signs a new one.
- **A 32-character key** (the plan's first wording): the key protects nothing. 0011 gives 20, and it had run on Neon `dev` before the difference was noticed; Carlos kept 20 (plan, v109 and v111).
- **The bubble while the month is used:** it could only say the chat isn't available, and it would tell strangers that the month is used.

## Consequences

- A script with our server's headers can't exist without the internal secret. A script can still load the embed page with a site it claims, take the token and ask through askit.site's server: only up to the spam guard, the per-IP backup and the monthly limit, as with the link (ADR 0008).
- A window open longer than 12 hours, or whose site was removed, asks the visitor to reload the page (design 2f). That question isn't counted.
- The site is never stored: it lives only in the token and in the request.
- Changing `VISITOR_TOKEN_SECRET` also ends every open window's token, which a reload replaces.
- A change to the sites reaches every open window at once, on its next question.
