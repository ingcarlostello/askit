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

## Design system

Lime / Neutral (plan, Phase 1). Tokens live in `src/app/globals.css` as a Tailwind `@theme`: Tailwind's default colors, text sizes, radii and shadows are cleared, so every class (`bg-card`, `text-card-title`, `rounded-xl`, `shadow-segment`…) maps to a design token. Base components are in `src/components/ui`, with Lucide icons (`appIcons` in `icons.ts`).

Light and dark: every color is `light-dark(light, dark)`. Light is the default; set `data-theme="dark"` (or `"system"` to follow the OS) on `<html>` or on any element to switch that part of the page.

Card shadow is a user preference: set `data-card-shadow="none" | "typical" | "optimized"` on any ancestor (default `none`) and cards read `--card-shadow`.

Reference page: http://localhost:3000/en/design-system (and `/es/design-system`). It is not indexed.

## Translations

No visible text is written directly in components. Every string lives in `messages/en.json` and `messages/es.json` and is read with `useTranslations` / `getTranslations`. Supported locales are set in `src/i18n/routing.ts`.
