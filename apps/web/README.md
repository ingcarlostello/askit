# askit-web

Next.js (App Router) + TypeScript + Tailwind + next-intl. Deployed on Vercel with Root Directory `apps/web`.

## Run

```bash
npm install
cp .env.example .env.local
npm run dev
```

Open http://localhost:3000. It redirects to `/en` or `/es` based on the browser language.

## Scripts

| Script | What it does |
|---|---|
| `npm run dev` | Dev server |
| `npm run build` | Production build |
| `npm run lint` | ESLint |
| `npm run typecheck` | TypeScript without emitting |
| `npm run check:i18n` | Fails if a key exists in one language and not the other |

## Translations

No visible text is written directly in components. Every string lives in `messages/en.json` and `messages/es.json` and is read with `useTranslations` / `getTranslations`. Supported locales are set in `src/i18n/routing.ts`.
