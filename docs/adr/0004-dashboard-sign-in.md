# ADR 0004: Dashboard sign-in with Clerk — where the session is checked

- **Status:** accepted, amended by [ADR 0005](0005-dashboard-redirect-in-proxy.md)
- **Date:** 2026-11-04
- **Phase:** 4e

> **Amended:** the 307 described below only held in development. In a production build Next sends the root layout first, so the layout's redirect came after a 200. The proxy now redirects signed-out visitors before rendering; the layout and data-read checks stay as the protection (ADR 0005).

## Context

The dashboard needs Clerk sign-in, with these constraints:

- **Next.js 16 with Cache Components.** Reading the request (cookies, headers, the URL of a catch-all route) outside a `<Suspense>` boundary blocks prerendering. The default pattern streams that part in after a static frame.
- **Clerk Core 3 deprecates middleware-based protection** (`createRouteMatcher` in `clerkMiddleware`). It recommends checking the session in each page, Route Handler or Server Function that reads data.
- **The landing must stay static, and light.** It has nothing to do with sign-in.

## Decision

- **Clerk only where it is needed.** `ClerkProvider` wraps the dashboard (`(panel)`) and the sign-in and sign-up pages (`(auth)`), inside `<body>` as Cache Components require. The landing never loads Clerk's script.
- **The middleware only makes the session readable.** `src/proxy.ts` runs `clerkMiddleware` and then next-intl, and protects no route.
- **The dashboard layout blocks until the session is checked.** It calls `requireOwner(locale)` before rendering, with `instant = false`, so the route has no static frame. A signed-out visitor gets an HTTP 307 to `/{locale}/sign-in` before any HTML is sent. With the default pattern, the dashboard's frame would stream in first and then switch to the sign-in page.
- **Every data read checks the session again**, as Clerk recommends: dashboard services ask Clerk for the session token they send to the API, from sub-phase 4f on. The API verifies that token on every request (ADR 0001, plan, 4a).
- **Sign-in pages are the app's own** (`/{locale}/sign-in` and `/sign-up`), with Clerk's prebuilt components, inside `<Suspense>` because they read the URL of a catch-all route. Clerk's own translation is used, plus a few overrides from `messages/*.json`.

## Alternatives considered

- **Protect in the middleware** (`createRouteMatcher`): deprecated by Clerk. A forgotten route would be exposed, and the check sits far from the data.
- **Check the session inside `<Suspense>` in each page:** the dashboard frame would show before the redirect, and the response would be a 200 rather than a redirect.
- **`ClerkProvider` in the root layout:** every landing visit would load Clerk's script and call Clerk.

## Consequences

- Dashboard pages are always rendered per request: no static frame, no instant prefetch from outside the dashboard. Clerk verifies the session locally (a signed token, no network call), so the cost is small.
- Each new dashboard section goes under `(panel)` and is protected by its layout, and its data reads check the session again.
- If a dashboard page ever needs a static part, move the session check into each page and add `<Suspense>`, accepting the frame-then-redirect behavior.
