# Deployment

Platforms and settings for each part of Askit. Only example values here; real ones live in each platform's dashboard. This file grows with each phase and is completed in Phase 7 (plan 7.3).

## Web (`apps/web` → Vercel, Root Directory `apps/web`)

| Variable | Example | What it is |
|---|---|---|
| `NEXT_PUBLIC_API_URL` | `https://api.askit.site` | URL of the FastAPI service. The waitlist form posts to `/waitlist` there |
| `NEXT_PUBLIC_APP_URL` | `https://askit.site` | Public URL of the web app, used for metadata and social images |
| `LANDING_MODE` | `waitlist` | `waitlist` before launch (form), `live` once the demo is open (CTA to the demo) |

The app validates these at startup (`src/lib/env.ts`) and refuses to start if one is missing.

## API (`apps/api` → Railway, Root Directory `apps/api`)

| Variable | Example | What it is |
|---|---|---|
| `ALLOWED_ORIGINS` | `https://askit.site` | Comma-separated origins allowed to call the API |
