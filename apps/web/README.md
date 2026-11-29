# askit-web

Next.js (App Router) + TypeScript + Tailwind + next-intl. Deployed on Vercel with Root Directory `apps/web`.

## Run

```bash
npm install
cp .env.example .env.local   # INTERNAL_API_SECRET: same value as in apps/api/.env
npm run dev
```

Open http://localhost:3000. It always redirects to `/en`; Spanish is at `/es` (language switcher). The waitlist form needs the API running (`apps/api`).

## Scripts

| Script | What it does |
|---|---|
| `npm run dev` | Dev server |
| `npm run build` | Production build; first builds the widget's loader (`prebuild`) |
| `npm run build:widget` | Builds the widget's loader into `public/widget.js`, ignored by git (`vite.widget.config.ts`). `npm run dev` doesn't: run it once to try the widget locally |
| `npm run lint` | ESLint |
| `npm run typecheck` | TypeScript without emitting |
| `npm run check:i18n` | Fails if a key exists in one language and not the other |
| `npm test` | Vitest unit tests (`src/**/*.test.ts`, next to the file they test, and `next.config.test.ts`) |
| `npm run gen:api-types` | Regenerates `src/lib/api/schema.d.ts` from the running API's OpenAPI (http://localhost:8000). Run it after any API schema change |

## Talking to the API

All calls go through `src/lib/api/client.ts`, typed with the generated `schema.d.ts` (never edit it by hand). Two kinds of calls:

- **Server-to-server** (`apiPost`): they carry `INTERNAL_API_SECRET`. The waitlist action also forwards the visitor's IP (`src/utils/client-ip.utils.ts`), so the API can rate-limit per visitor.
- **Dashboard reads** (`apiGet`): they carry the owner's Clerk session token (`getSessionToken` in `src/lib/auth/session.ts`), which the API verifies. Each feature's `*.service.ts` makes them from the server, for example `listDocuments`.
- **Dashboard writes** (`apiPostAsOwner`, `apiPutAsOwner`, `apiDeleteAsOwner`): server actions validate the input with Zod and call the API with the same session token. Four of them so far: pasting text and deleting a document (`src/features/documents/actions`), asking Test my bot a question (`src/features/test-bot/actions`), which waits up to 60 seconds for the answer instead of the client's 10 (`ANSWER_TIMEOUT_MS`), and saving the Assistant (`src/features/assistant/actions`), whose form uses the same Zod schema to say what to fix before it's sent. In development Next.js doesn't log server actions (`logging.serverFunctions: false` in `next.config.ts`): their arguments carry questions and emails, which no log may hold.
- **Uploads** (`uploadDocumentFile` in `src/lib/api/upload.ts`): the only call that goes straight from the browser to the API, with the session token from Clerk in the browser. It needs upload progress, which `fetch` can't report, and server actions take at most 1 MB. The API's `ALLOWED_ORIGINS` must include the web's origin (CORS).

The Documents page reads its list on the server and filters and searches it in the browser. The filter and the search live in the URL (`?status=…&q=…`), updated with `history.replaceState`. While a document is queued or processing, the page refreshes itself every few seconds.

## Dashboard sign-in

Clerk signs owners in, only on the dashboard and on `/[locale]/sign-in` and `/[locale]/sign-up` (route groups `(panel)` and `(auth)`); the landing never loads it. `src/lib/auth/AuthProvider.tsx` configures it per language and in Lime / Neutral (the `--clerk-*` variables in `globals.css`): Clerk's own texts, with Askit's from the `auth.clerk` messages laid over them in `ClerkLocalizedProvider.tsx`. `auth.clerk` uses Clerk's own keys: the sign-in and sign-up screens in «tú», and what Clerk's Spanish leaves in English.

- `src/proxy.ts` runs Clerk's middleware and then next-intl. A signed-out visitor who asks for a dashboard page gets an HTTP 307 to the sign-in page in their language there, before anything renders: in a production build, a redirect from the page itself would come after a 200 (`docs/adr/0005-dashboard-redirect-in-proxy.md`).
- The dashboard layout (`src/app/[locale]/(panel)/layout.tsx`) checks the session again before rendering anything (`requireSignedIn` in `src/lib/auth/session.ts`), and so does code that reads data. Those checks are the protection; the proxy only gets the status code right. Why: `docs/adr/0004-dashboard-sign-in.md`.
- The account's language rules the dashboard (plan, 8.7b): on a dashboard page's load, the proxy hands the layout the page's path (`PAGE_PATH_HEADER`), and the layout sends a page in the other language to the same page in the account's. Dashboard pages write dates in the account's time zone (`getOwnerTimeZone`), or the browser's until it picks one; the demo keeps the browser's.
- The dashboard frame lives in `src/features/dashboard`. `dashboard.constants.ts` lists the sections and tools; a section without an `href` shows as "Coming soon" until the phase that builds it. Giving it an `href` also makes the proxy redirect signed-out visitors from it (`DASHBOARD_PATHS`). On mobile, a page can put its own actions above the bottom bar's sections, in the same bar, through a portal into `BOTTOM_BAR_ACTIONS_ID`: the Assistant's status, "Preview" and Save.
- Check this with a production build (`npm run build` and `npm run start`): `next dev` renders differently and always answers the 307 from the layout.

## Legal pages

`/[locale]/terms`, `/privacy`, `/data-policy` and `/refunds` (route group `src/app/[locale]/(legal)`), rendered by `src/features/legal`. Their texts live in the `legal` namespace of `messages/*.json`; the date each one was last updated is in `LEGAL_UPDATED_AT` (`legal.constants.ts`), and the data policy's must match `DATA_POLICY_VERSION` in the API (`core/legal.py`).

## Design system

Lime / Neutral (plan, Phase 1). Tokens live in `src/app/globals.css` as a Tailwind `@theme`: Tailwind's default colors, text sizes, radii and shadows are cleared, so every class (`bg-card`, `text-card-title`, `rounded-xl`, `shadow-segment`…) maps to a design token. Base components are in `src/components/ui`, with Lucide icons (`appIcons` in `icons.ts`).

Light and dark: every color is `light-dark(light, dark)`. Light is the default; set `data-theme="dark"` (or `"system"` to follow the OS) on `<html>` or on any element to switch that part of the page.

Card shadow is a user preference: set `data-card-shadow="none" | "typical" | "optimized"` on any ancestor (default `none`) and cards read `--card-shadow`.

Reference page: http://localhost:3000/en/design-system (and `/es/design-system`). It is not indexed.

## Translations

No visible text is written directly in components. Every string lives in `messages/en.json` and `messages/es.json` and is read with `useTranslations` / `getTranslations`. Supported locales are set in `src/i18n/routing.ts`.
