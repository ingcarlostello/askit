# ADR 0005: Redirect signed-out visitors from the dashboard in the proxy

- **Status:** accepted
- **Date:** 2026-11-04
- **Amends:** ADR 0004

## Context

ADR 0004 checks the session at the top of the dashboard layout, with `instant = false`, and expected a signed-out visitor to get an HTTP 307 before any HTML. That held with `next dev`. A production build (`next start`, and Vercel at askit.site) answered **200** instead, and redirected inside the page:

- With Cache Components, the response is a prerender plus a postponed part (headers `x-nextjs-prerender: 1` and `x-nextjs-postponed: 1`), even for a route the build lists as dynamic. The root layout's document goes out first, so the status is already 200 when `requireOwner` redirects. The redirect then travels in React's payload (`NEXT_REDIRECT`) and runs in the browser: without JavaScript the page stays blank.
- `instant = false` only turns off Next's instant-navigation and static-shell checks for the segment. It doesn't stop the root layout from being sent first.
- Next's docs say the status can't change once streaming starts, and to redirect before rendering, authentication included, from the proxy.

Nothing of the dashboard was exposed: the 200 carried only the document head and an empty body, and every data read checks the session.

## Decision

- **`src/proxy.ts` redirects first.** For a dashboard page without a session, it answers a 307 to `/{locale}/sign-in` before anything renders. It reads the session with `await auth()` inside `clerkMiddleware` (Clerk 7), not with the deprecated `createRouteMatcher`.
- **The dashboard pages are listed once.** `DASHBOARD_PATHS` is derived from the sections and tools in `features/dashboard/dashboard.constants.ts` that have a page, and pages under them count too (`dashboardPathLocale` in `dashboard.helpers.ts`).
- **The protection doesn't move.** The dashboard layout's `requireOwner` and the session check in every data read stay, and the API verifies the token on every request. The proxy only gives the right status code and avoids a blank page.

## Alternatives considered

- **Keep the in-page redirect:** a 200 for monitors and crawlers, and a blank page without JavaScript.
- **A root layout per route group,** so the dashboard's `<html>` renders after the session check: every move between groups becomes a full page load, and the document code is duplicated. Too large for this.
- **Protect only in the proxy:** rejected in ADR 0004. A forgotten route would be exposed; with both checks, a forgotten path only loses the 307.

## Consequences

- A dashboard section gets the 307 when it gets an `href` in `dashboard.constants.ts`, which happens when its phase builds it. A dashboard page outside those paths falls back to the in-page redirect, still protected.
- The proxy calls Clerk's `auth()` only for dashboard paths. The landing is unchanged: no Clerk script and no session read.
- **Check:** `curl -I https://askit.site/es/documents` without a session returns `307` with `location: /es/sign-in`.
