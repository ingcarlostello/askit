# ADR 0007: The 404 for an unknown address is Next's global-not-found

- **Status:** accepted
- **Date:** 2026-11-12

## Context

The root layout is `app/[locale]/layout.tsx`, so an address no page answers reached a catch-all, `app/[locale]/[...rest]/page.tsx`, which called `notFound()` to show `[locale]/not-found.tsx` in the page's language. With Cache Components, the status was right (404) but the HTML was Next's error shell, `<html id="__next_error__">`: no `lang`, no title and no text. The translated page was drawn only once JavaScript ran (found in the production test, plan v84).

- Making `not-found.tsx` synchronous didn't change the shell.
- `dynamicParams` could limit `[locale]` to its two languages, but Cache Components don't allow it.
- The proxy can't tell an unknown address from a page without a list of every route, which a new page could forget.

## Decision

- **`app/global-not-found.tsx`,** with `experimental.globalNotFound` in `next.config.ts`. Next serves it for an address no route matches, before any layout: a whole document, rendered on the server, with a 404.
- **No catch-all under `[locale]`,** so an unknown address under a language matches no route and gets that page.
- **It says the same in English and Spanish,** like `global-error.tsx`: it renders before any layout, so the page's language isn't known. Its texts come from `errorPages.notFound` in each language's messages.
- **`[locale]/not-found.tsx` stays** for a page that calls `notFound()` itself, such as a demo business the web doesn't know.

## Alternatives considered

- **Keep the catch-all:** a 404 in the page's language for anyone with JavaScript, and an empty page for everyone else, crawlers' previews included.
- **A route list in the proxy,** rewriting unknown addresses to a 404 page: a new page left off the list would answer 404 in production.

## Consequences

- An unknown address, in either language, gets the same bilingual page, with `lang="en"` and the English title.
- An address with a dot at the root (`/site.webmanifest`, a bot's `/wp-login.php`) still reaches `[locale]` as a language and gets Next's own English 404, with a 404 status. Fixing it needs the limits Cache Components don't allow.
- `globalNotFound` is experimental: an upgrade of Next must check that `curl https://askit.site/es/no-existe` still returns 404 with the page's text in the HTML.
