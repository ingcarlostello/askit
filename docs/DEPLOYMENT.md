# Deployment

Every platform Askit runs on in production, and everything each one needs, so production can be rebuilt from this file alone (plan 7.3). Keys here are always **examples**; the real ones live only in each platform's dashboard or a password manager. Keep this file in sync with `apps/web/.env.example` and `apps/api/.env.example`, and update it in the same change that adds, renames or removes a variable.

This version covers Phase 3 (landing + waitlist), Phase 4 (Clerk sign-in, Cloudflare R2 and Voyage AI), Phase 5 (DeepSeek), Phase 7 (Sentry, and Resend for the waitlist's launch email), Phase 8.4 (Polar billing) and 8.6 (Resend in the API, for the limit warnings).

## Overview

| Platform | What it runs | Address |
|---|---|---|
| Hostinger | Domain `askit.site` and its DNS | — |
| Vercel | `apps/web` (Next.js) | `https://askit.site` |
| Railway | `apps/api` (FastAPI) | `https://api.askit.site` |
| Neon | Postgres (project `askit`) | — |
| Email forwarding | `hola@askit.site` → the owner's inbox | — |
| Resend | Sending email from `hola@askit.site`: the waitlist's launch email and the limit warnings | — |
| Polar | Billing: the Pro plan's checkout, subscriptions and customer portal (merchant of record) | `https://polar.sh` |

```text
browser ──► Vercel (askit.site) ──server action──► Railway (api.askit.site) ──► Neon
                                  X-Internal-Secret + X-Client-IP
```

The browser never calls the API for the waitlist: the web server does, with a shared secret. Only the API touches the database.

## Neon (Postgres)

- **Project:** `askit`, region **AWS us-east-1** (same region as Railway), Postgres 18, free plan.
- **Branches:** `main` (production), `dev` (local development), `test` (`pytest`, which empties the tables). Each branch has its own passwords: a dev key never opens production. CI (GitHub Actions) uses no Neon branch and holds no credential: its tests run against a throwaway container (`apps/api/test-db`), which local runs can use too.
- **Database:** `askit`.
- **Roles:**
  - `askit_owner` owns the tables. Only migrations use it (`MIGRATIONS_DATABASE_URL`).
  - `askit_app` is the API's role (`DATABASE_URL`). It owns nothing and only has the grants each migration gives it, so it can never bypass Row-Level Security.
  - **Never create `askit_app` from the Neon console, CLI or API:** roles made there get `BYPASSRLS` and membership in `neon_superuser`, which reads and writes every table. Migration `0001` creates it in SQL, without login.
- **Connection strings:** use the **direct** (non-pooled) one for both roles, with `?sslmode=require`.
- **Extensions:** `vector` (pgvector), created by migration `0003` as `askit_owner`. Nothing to enable in the console.
- **History (the restore window):** 6 hours, the free plan's, with no snapshots. The privacy policy, the data policy and the processing agreement say a deleted account's data stays in the database's backups for 6 hours at most (8.7f). Raising the retention, a paid plan's, or adding snapshots changes those texts first. **Check:** the project's `history_retention_seconds` is `21600`, and `main` has no snapshots and no snapshot schedule.

Set up a new branch (or rebuild one):

```bash
cd apps/api
# 1. Tables and grants, as the owner (creates askit_app without login)
MIGRATIONS_DATABASE_URL="postgresql://askit_owner:…@ep-….aws.neon.tech/askit?sslmode=require" uv run alembic upgrade head
# 2. Login and a random password for askit_app; prints the DATABASE_URL to use
MIGRATIONS_DATABASE_URL="…same…" uv run python scripts/set_app_role_password.py
```

Running step 2 again rotates the password (then update `DATABASE_URL` where it is used).

On the `test` branch, step 2's output goes to `apps/api/.env` as `TEST_APP_DATABASE_URL`, next to `TEST_DATABASE_URL` (the owner): the API under test connects as `askit_app`, so the tests exercise Row-Level Security as in production.

**Check:** as `askit_owner`, `SELECT rolbypassrls, rolsuper FROM pg_roles WHERE rolname = 'askit_app'` returns `false, false`, and `SELECT count(*) FROM pg_auth_members m JOIN pg_roles r ON r.oid = m.member WHERE r.rolname = 'askit_app'` returns `0`.

### The demo businesses (Phases 7 and 9)

The public demo answers from normal businesses of accounts of Askit's own, one account per business, each business marked as a demo business. Each branch has its own accounts:

| Business | Slug | Documents | `dev` (Clerk development) | `main` (Clerk production) |
|---|---|---|---|---|
| La Terraza | `la-terraza` | `eval/businesses/la-terraza/documents/` | `la-terraza+clerk_test@example.com` | a second account of the owner's |
| Bolt & Byte | `bolt-and-byte` | `eval/businesses/bolt-and-byte/documents/` | `bolt-and-byte+clerk_test@example.com` | an account of the owner's (Phase 9's close) |
| Logística Express | `logistica-express` | `eval/businesses/logistica-express/documents/` | `logistica-express+clerk_test@example.com` | an account of the owner's (Phase 9's close) |

The development accounts sign in with the code `424242` and receive no email.

1. Add the account's Clerk user id (Clerk dashboard → Users) to `DASHBOARD_OWNER_IDS`: Railway in production, `apps/api/.env` in development.
2. Sign in with that account and open the dashboard once: it creates the business. Write the business's name in Assistant, then upload its documents and wait until each one is "Ready".
3. Mark its business, as the owner role:

```bash
cd apps/api
MIGRATIONS_DATABASE_URL="postgresql://askit_owner:…" uv run python scripts/set_demo_business.py --owner-user-id user_xxx --slug la-terraza
```

In production, the API's own container already has `MIGRATIONS_DATABASE_URL` (Railway > the service > Console). Run the script there with the project's Python, `.venv/bin/python scripts/set_demo_business.py …`: the image's plain `python` has none of its packages.

`--clear` instead of `--slug` takes the mark off. The app role can't change it: only this script, as the owner.

The web shows only the demo businesses it has texts for (`DEMO_BUSINESS_SLUGS`), so a business marked before a deploy of the web that knows its slug stays hidden from visitors.

**Check:** `GET /demo` with any signed-in session lists the branch's demo slugs.

### A business's public link (8.2)

A business's link, `askit.site/c/<address>`, has an address and is off until it's turned on. Until owners set their own (8.3), the owner role does both, once the account's first dashboard visit created its business:

```bash
cd apps/api
MIGRATIONS_DATABASE_URL="postgresql://askit_owner:…" uv run python scripts/set_public_link.py --owner-user-id user_xxx --slug la-esquina
MIGRATIONS_DATABASE_URL="…same…" uv run python scripts/set_public_link.py --owner-user-id user_xxx --enable
```

- **The address:** 3 to 40 lowercase letters and digits, words joined by single dashes. Never a demo's address or another business's. Reserved words (`help`, `support`, `askit`…) need `--allow-reserved`, only for Askit's own business, like its help assistant at `/c/help`.
- **`--disable`** turns the link off and keeps its address. A demo business never gets a link.
- **A link answers** while it's on and its business has a name, and until 8.4 only for the accounts in `DASHBOARD_OWNER_IDS`. The script warns when it turns on a link whose business has no name yet.

The app role can change neither the address nor the link: only this script, as the owner.

### Deleting a business's data (8.4)

Until the owner can do it from Account (8.7), a Ley 1581 deletion request is served by hand, and so is the weekly cleanup of ended plans. The script runs the deletion core in its order (ADR 0010): the business's originals in R2 first, under its storage lock, then its rows in one commit, with its link's address retired for 12 months. If it fails halfway, run it again.

```bash
cd apps/api
# One account; --with-account also deletes its billing and demo rows and leaves a tombstone
MIGRATIONS_DATABASE_URL="postgresql://askit_owner:…" uv run --env-file .env python scripts/delete_business.py --owner-user-id user_xxx --with-account
# Every week: list the businesses whose plan ended more than 30 days ago, then delete them
MIGRATIONS_DATABASE_URL="…same…" uv run --env-file .env python scripts/delete_business.py --list-ended
MIGRATIONS_DATABASE_URL="…same…" uv run --env-file .env python scripts/delete_business.py --list-ended --apply
```

- It uses the env file's bucket, `DASHBOARD_OWNER_IDS` and Polar's product, so the env file must be the same environment's as `MIGRATIONS_DATABASE_URL`.
- `--list-ended --apply` never deletes accounts, so a returning customer can pay again, and it forgets the tombstones older than 30 days. Run weekly, data goes within 7 days after the 30 the policies promise.
- With `--with-account`, it prints what's left by hand: Polar's customer, Clerk's user and `DASHBOARD_OWNER_IDS`.
- It refuses a demo business: take its mark off first.
- **In production, the simplest place is the API's own container** (Railway > the service > Console), which already has production's variables: `uv run python scripts/delete_business.py --owner-user-id user_xxx --with-account`, with no env file and no URL to paste. Same for `export_business.py`; its ZIP lands in the container's `exports/` and is gone at the next deploy, so take it out first if it has to be sent, then `rm` it. Used for the 8.4 purchase test (2026-11-26).

A Ley 1581 access request gets the account's data as one ZIP: the account, its subscription and demo counts, the business's settings, its documents with their originals and passages, its conversations and its uncovered questions. CSV cells a spreadsheet would run as formulas start with `'`. It's the same ZIP the owner downloads from Account → Your data (8.7d, at most 5 an hour), named and headed in `--locale`; the script is for a request made by email.

```bash
MIGRATIONS_DATABASE_URL="postgresql://askit_owner:…" uv run --env-file .env python scripts/export_business.py --owner-user-id user_xxx --locale es
```

The ZIP lands in `apps/api/exports/`, which git ignores: send it to the person, then delete it.

### Uncovered questions asked before 8.5 (8.5a3)

From 8.5 on, every refusal on a link, a widget or the demo becomes an uncovered question as it's answered. The ones asked before the deploy are recorded once, by hand, after migration 0013 ran in the pre-deploy. In production, from the API's own container (Railway > the service > Console), which already has production's variables:

```bash
uv run python scripts/backfill_uncovered_questions.py --dry-run
uv run python scripts/backfill_uncovered_questions.py
```

- `--dry-run` only counts: no call to Voyage, no write.
- The real run sends each of those questions to Voyage again, in batches of 128 (their vectors were never kept), and groups it the way a new refusal is grouped (cut 0.84).
- It prints only counts: `businesses`, `refusals`, `recorded`, `new_groups` and `failed`. A refusal already recorded is skipped, so it can run again; a `failed` one (its business's lock not given within a second while visitors ask) waits for the next run.
- Locally, against the env file's database: `uv run --env-file .env python scripts/backfill_uncovered_questions.py`. Run on Neon `dev` on 2026-11-27: 30 refusals in 11 groups.

**Check:** a second run prints `refusals=0`.

## Railway (API)

- **Project:** `askit`, service `askit`, connected to `ingcarlostello/askit`, branch `main` (auto-deploy on push), region **US East (Virginia)**, 1 replica, port 8080.
- **Root Directory:** `/apps/api`.
- **Service settings, not a config file:** the pre-deploy command and the health check below are set in the service's Settings → Deploy. The repository has no Railway config file: Config as Code retires on 2026-12-01, and the old `railway.json` was never read (no config file path was set), so until 2026-11-04 the pre-deploy step didn't run. Phase 4's migrations ran once it was set in the settings.
- **Plan:** the account is on Railway's trial (on 2026-11-04 it showed 29 days or USD 4.97 left). Move to a paid plan before it ends, or the API goes offline.
- **Build:** the `Dockerfile` in `apps/api` (Python 3.14 and uv 0.13.7, same as local).
- **Pre-deploy:** `alembic upgrade head`, so a deploy never runs code ahead of its schema. A failed migration stops the deploy.
- **Start:** the Dockerfile's `CMD` (`uvicorn askit_api.main:create_app --factory` on `$PORT`), without uvicorn's access log: its lines hold the caller's IP and the path with its query (architecture rules, 16). Railway's HTTP logs still show each request.
- **Health check:** `/health`.
- **Domain:** custom domain `api.askit.site` (Railway gives the CNAME target and a TXT record for Hostinger).

| Variable | Example | What it is | Secret |
|---|---|---|---|
| `DATABASE_URL` | `postgresql://askit_app:xxxxxxxx@ep-xxxxxxxx.us-east-1.aws.neon.tech/askit?sslmode=require` | Neon `main`, role `askit_app`, direct connection | Yes |
| `MIGRATIONS_DATABASE_URL` | `postgresql://askit_owner:xxxxxxxx@ep-xxxxxxxx.us-east-1.aws.neon.tech/askit?sslmode=require` | Neon `main`, owner role. Only the pre-deploy migration uses it | Yes |
| `INTERNAL_API_SECRET` | `3f9c…` (64 hex characters, `openssl rand -hex 32`) | Proves that a server-to-server call comes from the web. Same value as in Vercel | Yes |
| `ALLOWED_ORIGINS` | `https://askit.site,https://www.askit.site` | Comma-separated origins allowed to call the API from a browser. A Clerk session token must also come from one of them (`azp`). Production lists `www` too, though it only redirects to the apex | No |
| `CLERK_JWKS_URL` | `https://clerk.askit.site/.well-known/jwks.json` | Public keys of the Clerk instance that signs dashboard session tokens (see Clerk below) | No |
| `R2_ACCOUNT_ID` | `0123abcd…` (32 hex characters) | Cloudflare account that holds the bucket (see Cloudflare R2 below) | No |
| `R2_ACCESS_KEY_ID` | `xxxxxxxx…` (32 characters) | Access key of the production R2 token | Yes |
| `R2_SECRET_ACCESS_KEY` | `xxxxxxxx…` (64 characters) | Secret of the production R2 token | Yes |
| `R2_BUCKET` | `askit-documents` | Private bucket for the originals | No |
| `MAX_STORAGE_MB` | `10` | Storage per account in MB (1 MB = 1,048,576 bytes), originals included (plan, 10.3) | No |
| `VOYAGE_API_KEY` | `pa-xxxxxxxx…` | Production key of the Voyage AI account, for embeddings (see Voyage AI below) | Yes |
| `DEEPSEEK_API_KEY` | `sk-xxxxxxxx…` | Production key of the DeepSeek account, the LLM that writes the answers (see DeepSeek below) | Yes |
| `DEEPSEEK_MODEL` | `deepseek-flash` | `deepseek-flash` or `deepseek-v4-pro`, the models whose price the API knows (plan, 10.3) | No |
| `SIMILARITY_THRESHOLD` | `0.18` | How close a passage must be to the question (cosine similarity, between 0 and 1). If none reaches it, the fixed refusal goes out without calling the model (plan, section 6). Calibrated with the Phase 7 evaluation (`eval/results/`): it only stops what's clearly unrelated, so every question about the business reaches the model, which tells "not in the documents" from "off topic" | No |
| `DEMO_QUESTIONS_PER_DAY` | `10` | Questions a signed-up account can ask the public demo per day; the count starts again at 00:00 UTC (plan, 10.3) | No |
| `TEST_QUESTIONS_PER_DAY` | `10` | Questions each business can ask Test my bot per day, every account included, refusals too; the count starts again at 00:00 UTC (plan, 10.3) | No |
| `MONTHLY_QUESTION_LIMIT` | `2000` | Questions each business's customers can ask a month, from its link and its widget, refusals included. Without a subscription (until 8.4, and the comp accounts after it) the month is the calendar month in UTC (plan, 10.3). At the limit, the link says the chat isn't available | No |
| `VISITOR_TOKEN_SECRET` | `7c1d…` (64 hex characters, `openssl rand -hex 32`) | Signs the visitor tokens of the link and the widget (ADR 0008). Its own value, never `INTERNAL_API_SECRET`'s. Changing it only gives every visitor a new token | Yes |
| `API_DOCS_ENABLED` | *(not set)* | **Development only.** `true` serves `/docs` and `/redoc`. **Never set it in production:** without it they don't exist; `/openapi.json` stays | No |
| `WIDGET_LOCAL_ORIGINS` | *(not set)* | **Development only.** `true` lets the Widget & link section allow `http://localhost` and `http://127.0.0.1`, with any port, as sites for the widget, so a local page can host it (plan, 8.3). **Never set it in production:** without it, only `https` sites are allowed | No |
| `SPAM_BLOCK_MINUTES` | `60` | How long the spam guard blocks a visitor who sends more than 8 messages a minute, or the same one 3 times in a row, and bars new visitors from that IP on that business (plan, 10.3). It applies to the demo from 8.2a, and to the link from 8.2c | No |
| `DASHBOARD_OWNER_IDS` | `user_2abc…,user_2def…` | Comma-separated Clerk user ids of the production instance: the accounts the dashboard is open to (Carlos's, and one per demo business: La Terraza's, and from Phase 9 Bolt & Byte's and Logística Express's). Any other signed-in account gets 403 on the dashboard and only has the demo (plan, 7g). Clerk's dashboard, production instance > Users | No |
| `SENTRY_DSN` | `https://xxxx@o4512301771063296.ingest.us.sentry.io/4512414999379969` | DSN of Sentry's `askit-api` project (organization `carlos-a4`), where unexpected errors are reported without question text, document content or personal data (architecture rules, 15). Unset, nothing is sent | No |
| `SENTRY_ENVIRONMENT` | `production` | What Sentry files the API's errors under. `development` when unset | No |
| `RAILWAY_GIT_COMMIT_SHA` | *(set by Railway)* | The deployed commit, which Sentry files the API's errors under as their release. Railway sets it on every deploy from GitHub: nothing to add | No |
| `EVAL_ENDPOINT_ENABLED` | *(not set)* | **Development only.** `true` registers `POST /eval/ask`, which the scripts in `eval/` call to compare configurations. **Never set it in production:** without it, the endpoint doesn't exist (architecture rules, 1) | No |
| `POLAR_API_URL` | `https://api.polar.sh` | Polar's API: production here, `https://sandbox-api.polar.sh` in development. The four `POLAR_*` go together: all or none (see Polar below) | No |
| `POLAR_ACCESS_TOKEN` | `polar_oat_xxxxxxxx…` | The production organization's access token, with `checkouts:read`, `checkouts:write`, `subscriptions:read`, `customer_sessions:write` and `customers:write`. Production's, `askit-api-production`, was created 2026-11-25 for 365 days: it expires about 2027-11-25, so replace it by 2027-11-15 | Yes |
| `POLAR_WEBHOOK_SECRET` | `whsec_xxxxxxxx…` | The production webhook endpoint's secret (Standard Webhooks) | Yes |
| `POLAR_PRODUCT_ID` | `xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx` | The production "Pro" product. Events for any other product are only recorded | No |
| `BILLING_ENABLED` | `false` | Until Polar approves the account, `false`: only `BILLING_TESTER_IDS` can buy. `true` opens billing to everyone (with `LANDING_MODE=pro` in Vercel) and needs the four `POLAR_*` | No |
| `BILLING_TESTER_IDS` | `user_2ghi…` | Comma-separated Clerk user ids of the production instance that can buy while billing is off: a third account, never one of `DASHBOARD_OWNER_IDS` (the API refuses to start otherwise) | No |
| `RESEND_API_KEY` | `re_xxxxxxxx…` | A production Resend key with «Sending access» for `askit.site` only, for the 80 % and 100 % limit warnings (plan, 8.6b; see Resend below). Without it the API still starts, logs `email_disabled reason=no_key` and sends no warning | Yes |
| `EMAIL_FROM` | *(not set)* | The warnings' sender. Unset, its default `Askit <hola@askit.site>` is the one | No |

The API validates them at startup (`askit_api.core.config`) and refuses to start if one is missing. `CLERK_JWKS_URL`, the `R2_*` variables, `MAX_STORAGE_MB` and `VOYAGE_API_KEY` are new in Phase 4: set them **before** Phase 4 reaches `main`, or the API won't start. `DEEPSEEK_API_KEY` and `DEEPSEEK_MODEL` are new in Phase 5: the same applies before Phase 5 reaches `main`. `SIMILARITY_THRESHOLD` is new in Phase 6: the same applies before Phase 6 reaches `main`. `DEMO_QUESTIONS_PER_DAY` and `DASHBOARD_OWNER_IDS` are new in Phase 7: the same applies before Phase 7 reaches `main`, and the second one with the production instance's ids, or the owners themselves get 403. `EVAL_ENDPOINT_ENABLED` (Phase 7) is optional and stays unset here. `TEST_QUESTIONS_PER_DAY` is new in Phase 8's 8.1: the same applies before 8.1 reaches `main`. `SPAM_BLOCK_MINUTES`, `MONTHLY_QUESTION_LIMIT` and `VISITOR_TOKEN_SECRET` are new in 8.2: the same applies before 8.2 reaches `main`. `API_DOCS_ENABLED` (8.2) is optional and stays unset here. The four `POLAR_*`, `BILLING_ENABLED` and `BILLING_TESTER_IDS` are new in 8.4: the API starts without any `POLAR_*` (billing then isn't configured), but refuses a partial set, so set all four in Railway before 8.4 reaches `main`, with `BILLING_ENABLED=false`. `RESEND_API_KEY` and `EMAIL_FROM` are read by the API from 8.6: it starts without them, but then sends no limit warning, so set the key before 8.6 reaches `main` and check that the startup log has no `email_disabled`. A green `/health` doesn't prove the new API started: Railway keeps the old deployment running when a new one fails, so check that `/openapi.json` lists `/assistant`. `scripts/reindex_documents.py` builds the same settings, so wherever it runs it needs the variable too.

**A green `/health` doesn't prove the new deploy is live:** when a deploy fails its health check (for example, a missing variable), Railway keeps the previous one serving. After a merge, check that the service's Deployments tab shows the new commit as Active, or that `https://api.askit.site/openapi.json` matches the API of `main`.

**Check:** `curl https://api.askit.site/health` returns `{"status":"ok"}`, with `Strict-Transport-Security` and `X-Content-Type-Options: nosniff`; `curl -X POST https://api.askit.site/waitlist` without the secret and `curl https://api.askit.site/businesses/me` without a token both return `401` with `{"error":{"code":"UNAUTHORIZED",…}}` and `WWW-Authenticate: Bearer`.

## Vercel (web)

- **Project:** `askit`, connected to the GitHub repository; production branch `main`, a preview per branch.
- **Root Directory:** `apps/web`. Framework Next.js; install and build commands are the defaults (`npm install`, `npm run build`).
- **Domains:** `askit.site` (production) and `www.askit.site` redirecting to it (307). The `*.vercel.app` URLs are behind Vercel Authentication; only the custom domain is public.
- **Variable types:** `NEXT_PUBLIC_*` must be type **Config** (Vercel refuses to save a public variable as Secret, and a Secret can't be switched later: delete and recreate it). `INTERNAL_API_SECRET` is **Secret**.
- `NEXT_PUBLIC_*` values are baked in at build time: after changing one, redeploy.
- **Web Analytics:** on, in the project's Analytics tab; Speed Insights off. The app counts page views with `<Analytics />` from `@vercel/analytics` in `src/app/[locale]/layout.tsx`, with no custom events. On the Hobby plan: 50,000 events a month shared by every project of the account (collection pauses after that), one month of data, and no custom events or UTM parameters. Version 2 of the package loads the script from a path Vercel picks at build time (`/<unique-path>/script.js`); `/_vercel/insights/script.js` is only its fallback outside Vercel.

| Variable | Example | What it is | Public |
|---|---|---|---|
| `NEXT_PUBLIC_API_URL` | `https://api.askit.site` | URL of the FastAPI service | Yes |
| `NEXT_PUBLIC_APP_URL` | `https://askit.site` | Public URL of the web app, for metadata, the sitemap and social images | Yes |
| `INTERNAL_API_SECRET` | `3f9c…` | Same value as in Railway. Server-only: never with a `NEXT_PUBLIC_` prefix | No (secret) |
| `LANDING_MODE` | `waitlist` | `waitlist` before launch (form), `live` once the demo is open (CTA to the demo), `pro` once billing opens (the pricing's CTA to `/pro`, two FAQ items on paying and canceling) | No |
| `LANDING_WIDGET_KEY` | `pk_7b08…` | Optional. The public key (Widget & link) of the business that answers about Askit: the landing loads its widget. The bubble shows only once `https://askit.site` is on that business's allowed sites. Empty, no bubble. Preview: leave it empty | No (public key) |
| `NEXT_PUBLIC_CLERK_PUBLISHABLE_KEY` | `pk_live_…` | Publishable key of the Clerk production instance (Preview: the development one, `pk_test_…`) | Yes |
| `CLERK_SECRET_KEY` | `sk_live_…` | Secret key of the same Clerk instance (Preview: `sk_test_…`). Server-only, type **Secret**. From 8.7e2 it also deletes the Clerk user when an owner deletes their account (ADR 0011) | No (secret) |
| `NEXT_PUBLIC_SENTRY_DSN` | `https://xxxx@o4512301771063296.ingest.us.sentry.io/4512414999314432` | DSN of Sentry's `askit-web` project. A DSN is public by design. Unset, nothing is sent (see Sentry below) | Yes |
| `NEXT_PUBLIC_SENTRY_ENVIRONMENT` | `production` | What Sentry files the web's errors under (Preview: `preview`). `development` when unset | Yes |
| `SENTRY_AUTH_TOKEN` | `sntrys_…` | Sentry organization token, used only while building to upload the source maps (then deleted from the deploy). Type **Secret**, Production only. Without it the build still works, with unreadable stack traces | No (secret) |

Set them for **Production** and **Preview**. The app validates them at startup (`src/lib/env.ts`) and refuses to build or start if one is missing. The two Clerk keys are new in Phase 4: set them **before** Phase 4 reaches `main`, or the whole site, the landing included, won't start.

**Check:** `https://askit.site` redirects to `/en` or `/es`; `curl -I https://askit.site/es` shows `X-Frame-Options: SAMEORIGIN`, `Content-Security-Policy: frame-ancestors 'self'`, `X-Content-Type-Options: nosniff`, `Referrer-Policy` and `Permissions-Policy` (set in `apps/web/next.config.ts`); `https://askit.site/sitemap.xml` lists the home and the four legal pages in both languages; joining the waitlist shows the confirmation and adds one row to `waitlist_entries` in Neon `main`; the HTML of `https://askit.site/en` loads the Web Analytics script, which answers 200, and a visit appears in the project's Analytics tab.

## Sentry (errors)

- **Organization** `carlos-a4` (region US) with two projects: `askit-web` (Next.js) and `askit-api` (FastAPI), both of the team `carlos`. Created on 2026-11-11 (plan, 7h).
- **What reaches it:** unexpected errors only, with their type, stack, route and runtime. Never an exception's message, a request's body, headers, cookies or query string, the user, or local variables: the SDKs are set to collect none of it (`src/lib/monitoring.ts` in the web, `askit_api/core/monitoring.py` in the API), and a last filter removes it if an integration adds it. No tracing, Replay or logs.
- **Set once in Sentry's dashboard** (the SDKs can't do it), in Organization Settings > Security & Privacy, so it applies to both projects. Done on 2026-11-11:
  - **Prevent Storing of IP Addresses** is on;
  - the Advanced Data Scrubbing rule **`[Remove] [Anything] from [$user.geo.**]`** is in place: Sentry works out the city from the IP that sends the event, the visitor's for the web, even with IPs off.
- **Source maps:** create an organization auth token (Settings > Auth Tokens) and set it as `SENTRY_AUTH_TOKEN` in Vercel (Production, Secret).
- **Check after a deploy:** an error from each app shows in its project with environment `production`, and its event has no message, query string or `user.geo`.

## Clerk (dashboard sign-in)

- **Application:** `Askit`, in the owner's Clerk workspace.
- **Development instance** (`*.clerk.accounts.dev`): local work and Vercel previews. Its JWKS URL goes in `apps/api/.env` and its `pk_test_`/`sk_test_` keys in `apps/web/.env.local` (and in Vercel's Preview environment). Sign-in methods: email (code or password) and Google, the instance's defaults, Google with Clerk's shared credentials; anyone can sign up. Legal consent is on since 2026-11-30 (Phase 10a), with production's URLs, so Google's consent step can be tried here; see "Sign in with Google" below.
- **Web:** the sign-in and sign-up pages are the app's own, `/{en,es}/sign-in` and `/{en,es}/sign-up`, with Clerk's components. The app passes these paths to Clerk, so the Clerk dashboard needs no path settings. After signing in, an owner lands on `/{locale}/overview`; a new account, on `/{locale}/demo` unless sign-up was given a page to go back to; after signing out, on the landing.
- **Production instance** (created 2026-11-04, at the close of Phase 4, copying the development settings): domain `askit.site`, Frontend API `https://clerk.askit.site`, Account Portal `https://accounts.askit.site`. Its five DNS records are in the Hostinger table below. Its `pk_live_`/`sk_live_` keys go only in Vercel's Production environment; production keys never work on localhost.
  - **Invite-only** until the close of Phase 7 (Configure → Restrictions → Sign-up mode: Restricted): only invited owners can sign up. Invite from the dashboard (Users → Invitations); each invitation's redirect URL is the sign-up page in the owner's language, e.g. `https://askit.site/es/sign-up`.
  - **Sign-in methods:** email, with a code or a password, and Google since 2026-11-30 (Phase 10, ADR 0012), with Askit's own OAuth client from Google Cloud. The steps are in "Sign in with Google" below.
  - **When the demo opens sign-ups (close of Phase 7):**
    - **Sign-up mode:** Public.
    - **Bot protection** on: Clerk checks with Cloudflare that whoever signs up isn't a bot, as the data policy says.
    - **Legal consent** on (the instance's `compliance.legal_consent`): terms URL `https://askit.site/es/terms`, privacy policy URL `https://askit.site/es/data-policy`. Clerk takes one URL per document for both languages, and a path without a locale opens in English (the site doesn't detect the language), so both point to the Spanish versions, which prevail. The box's text is the app's (`auth.clerk.signUp.legalConsent` in `messages/*.json`): «Acepto los términos y la política de tratamiento de datos».
    - **Check:** the sign-up form shows the box with both links, in Spanish and in English, and a new user in Clerk has the date it accepted.
- **The owner's email in the session token (8.4),** in both instances: Configure → Sessions → Customize session token, the claim `"email": "{{user.primary_email_address}}"`. The API keeps it once an account has the dashboard, for Polar's checkout and the limit warnings (8.6). Development has it since 2026-11-24, production since 2026-11-25; Clerk's instance config holds it as `session.claims`, and an API that doesn't read it ignores it. **Check:** a session token of a signed-in account has an `email` claim equal to its primary email.
- **Clerk's own account self-deletion off** in both instances since 2026-11-25 (User & authentication → User model → "Allow users to delete their account" off, then "Apply to existing users"; Clerk's instance config doesn't expose it): an account is deleted through Askit (8.7), so its data and Polar's customer go with it. **Check:** the Frontend API's `/v1/environment` (`https://clerk.askit.site/v1/environment` in production) says `user_settings.actions.delete_self: false`.
- **The first factor's age in the session token (8.7e1),** in both instances: Clerk's session tokens v2 carry `fva`, `[minutes since the first factor, minutes since the second]`, with nothing to configure. Deleting the account (`DELETE /account`) asks for a first factor at most 10 minutes old, else `REVERIFICATION_REQUIRED`, and the web asks Clerk to reverify (ADR 0011). Development's tokens carry it (checked 2026-11-29). **Check:** a session token of a signed-in account has `"v": 2` and an `fva` claim.
- **API:** `CLERK_JWKS_URL` = the instance's Frontend API URL + `/.well-known/jwks.json`. It is public: only the keys that verify tokens, never a secret.
- Sessions are verified by the API itself, with the keys cached for 5 minutes; the API never calls Clerk's Backend API.

**Check:** `curl <CLERK_JWKS_URL>` returns a key set with one `RS256` key, and the dashboard shows the production domain verified (DNS, SSL and email).

### Sign in with Google (Phase 10)

**Status:** development offers it with Clerk's shared credentials. Production is on since 2026-11-30 (Phase 10's close), with the client `Askit · Clerk production` of the Google Cloud project `askit-516323`, turned on after the terms and policies that name Google reached askit.site (ADR 0012). Brand verification is still to do, so Google's screen names `clerk.askit.site`.

**Google Cloud** (once). Done on 2026-11-30, steps 1–5, by Claude in Carlos's Chrome with his OK for each agreement: project `askit` (ID `askit-516323`, no organization, no billing) under Askit's own Google account, `askit.saas@gmail.com`, which is also the support email Google's screen shows; the Google Auth Platform "In production", External, with the branding, `askit.site` and the three basic scopes below. Step 6, the client, done at the close, the same day: Claude filled the form and Carlos created it and pasted its id and secret in Clerk. The Console's "Google Auth Platform":

1. **Project:** a new one, e.g. `askit`. It needs no billing account.
2. **Get started:**
   - app name `Askit`;
   - user support email: the signed-in Google account's address, or a Google Group it manages. Google shows it on its sign-in screen;
   - audience **External**;
   - contact email `hola@askit.site`.
3. **Branding:**
   - home page `https://askit.site/en`, privacy policy `https://askit.site/en/privacy` and terms `https://askit.site/en/terms`. Google asks that the home page link the same privacy policy, as the landing's footer does;
   - authorized domain `askit.site`, which covers `clerk.askit.site`;
   - no logo for now: a logo needs brand verification first.
4. **Data access:** only the basic scopes Clerk asks for, `openid`, `…/auth/userinfo.email` and `…/auth/userinfo.profile`. They aren't sensitive, so the app needs no verification.
5. **Audience:** publishing status **In production** ("Publish app"). In "Testing", only the listed test users can sign in.
6. **Clients → Create client → Web application**, right before Clerk's step below, so its secret goes straight into Clerk. Named e.g. `Askit · Clerk production`:
   - authorized JavaScript origins `https://askit.site` and `https://www.askit.site`;
   - authorized redirect URI: exactly the one Clerk's dashboard shows for Google (expected `https://clerk.askit.site/v1/oauth_callback`);
   - **copy the client id and the secret at once:** Google shows the whole secret only when it's created. A change to the client takes from 5 minutes to a few hours to apply.

**Clerk, production** (Carlos, in the dashboard, after the merge's deploy: saving it turns Google on): Configure → SSO connections → Add connection → For all users → Google.
- "Enable for sign-up and sign-in" and "Use custom credentials" on; the client id and the secret pasted there. The secret goes from Google straight to Clerk: never through a chat, the repo or an app's variables.
- "Always show account selector prompt" on, so a person with several Google accounts picks one; "Block email subaddresses" as it comes (on).
- Claude then checks through Clerk's MCP, read-only, that `connection_oauth_google` is enabled with a client id (the secret shows redacted). Without its own client, production refuses Google (checked by a dry run on 2026-11-30).

**Brand verification** (recommended): until Google verifies the brand, its screen names the domain, `clerk.askit.site`, instead of «Askit».
1. Google Search Console → add the domain property `askit.site` → a `TXT` record `google-site-verification=…` in Hostinger, then added to the table below.
2. Google Auth Platform → Branding → "Verify branding". The automatic check takes minutes; a manual review, 2–3 business days.

**Development:** nothing in Google Cloud. The account chooser can't be set with shared credentials. Legal consent is on since 2026-11-30 (10a), with production's URLs, so the consent step Clerk shows after Google can be tried before production.

**What a Google account is,** measured in development on 2026-11-30: Clerk asks it for no password (`passwordEnabled: false`, though both instances require one for an email sign-up); it keeps Google's name and photo, which Account → Profile shows; the session token's `email` is the Google address; and `fva` counts the Google sign-in as a first factor (`[1, -1]` a minute after it). Past 10 minutes, deleting an account with only Google asks for a code to its address, and it works. An account made by email that then signs in with Google with the same address stays the same Clerk user, now linked to Google.

**Keep in mind:**
- **Email codes stay on in both instances.** Clerk never reverifies with Google, so an account with only Google confirms its deletion with a code to its address (ADR 0011, 0012).
- **Google deletes an OAuth client unused for six months** (restorable for about 30 days).
- **A new secret:** Google Auth Platform → Clients → the client → add a secret; paste it in Clerk; then disable and delete the old one in Google.
- **A failed return from Google** shows in Clerk's Application Logs as `oauth_callback.failed`, most often a redirect URI that doesn't match.

**Check:** `/es/sign-in` and `/en/sign-up` show «Continuar con Google» / "Continue with Google" above the email form; a new Google account accepts the terms on Clerk's consent step and lands in `/demo`; `https://clerk.askit.site/v1/environment` says `user_settings.social.oauth_google.enabled: true`.

## Polar (billing)

Polar is the merchant of record for the Pro plan and the source of truth for subscriptions (ADR 0010). It charges, retries failed renewals and runs the customer portal; Askit keeps a copy of each subscription from Polar's signed webhooks. Only the API calls Polar, through `askit_api/billing/polar.py`, pinned to API version **2026-10** with the `Polar-Version` header. That version is removed in April 2027: move to the next one by 2027-03-31.

- **Organizations:** a sandbox one, `askit` on `sandbox.polar.sh`, for development (created 2026-11-24), and the production one, `askit-site` on `polar.sh` (created 2026-11-25 as an individual; `askit` was taken). Production takes payments once its payout account (Stripe Connect Express, as an individual, to a bank account in pesos) and Polar's review are done. The owner's Polar login also reaches another project's organizations, in both environments: anything done through Polar's MCP or CLI names Askit's (`askit` in the sandbox, `askit-site` in production). Polar's production MCP connection is read-only, so production is set up in the dashboard.
- **Products,** in each organization:
  - **Pro:** USD 19.99 a month, recurring, no trial, visible in the portal; its description in English and Spanish.
  - **Sandbox only, "Pro daily (sandbox test)":** USD 19.99 a day, private, to test a failed renewal without waiting a month: set `POLAR_PRODUCT_ID` to it for that run.
- **Products > Discounts,** production: "Purchase test (100%)", 100% forever, one redemption, Pro only, for the purchase test (plan, 8.4 Release). Its code is in the dashboard; more are made the same way when needed.
- **Settings > Payments:** default tax behavior **Inclusive**, so USD 19.99 is the final price with taxes (plan, 10.3); the products' prices leave it unset and take the default. Checked on a sandbox checkout: total 1999, `tax_behavior: inclusive`.
- **Settings > Subscriptions:** multiple subscriptions per customer **off**.
- **Settings > Customer Portal:** plan changes **off** and pausing **off**. "Keep my plan", "Manage billing" and "Update payment" open the portal.
- **Settings > Preview Features:** **Localized Checkout** on, in both organizations, so Polar's checkout opens in the language Askit sends (`es` or `en`). It's a beta: its error messages and Polar's emails, receipts included, stay in English (an accepted exception, plan 10.3). Checked 2026-11-25: a sandbox checkout started from `/es/pro` has `locale: es`.
- **Access token** (Settings > Access Tokens), one per organization, with `checkouts:read`, `checkouts:write`, `subscriptions:read`, `customer_sessions:write` and `customers:write` (8.7 deletes customers). The development one, `askit-api-local`, expires 90 days after 2026-11-24. Polar shows a token once: if it's lost, create another and revoke the old one.
- **Webhook endpoint** (Settings > Webhooks), production only: URL `https://api.askit.site/billing/webhooks/polar`, format **Raw**, API version **2026-10**, events `subscription.created`, `.updated`, `.active`, `.canceled`, `.uncanceled`, `.cycled`, `.revoked`, `.past_due`, `.paused` and `.resumed`. Polar generates its secret (Standard Webhooks, `whsec_…`): it goes in `POLAR_WEBHOOK_SECRET`. The route isn't in `/openapi.json`, and without the four `POLAR_*` it answers 404.
- **Local development:** the Polar CLI (`npm install -g @polar-sh/cli`, then `polar auth login --sandbox`) forwards the sandbox's events to the local API: `polar webhook listen --org askit http://127.0.0.1:8000/billing/webhooks/polar`. It prints the secret to put in `apps/api/.env` as `POLAR_WEBHOOK_SECRET`; it signs with Polar's first scheme (the secret's own bytes), which the API also accepts, as Polar's SDKs do. It forwards only while it runs: an event that arrives while it or the API is down is lost, and `/pro/setup?checkout_id=…` copies that checkout's subscription again. Test cards: `4242 4242 4242 4242` pays, `4000 0027 6000 3184` asks for 3D Secure, `4000 0017 0000 0003` is a Colombian card, `4000 0000 0000 0341` attaches but fails every charge.
- **A failed renewal without waiting** (sandbox only): make `0341` the subscription's default card in the portal, then set its `current_billing_period_end` a few minutes ahead (`PATCH /v1/subscriptions/{id}`). Polar cycles it then and charges about 15 minutes later: the charge fails and `subscription.past_due` arrives. Making a working card the default retries it at once.
- **Revoking a subscription** (ending it now) from the dashboard: Sales > Subscriptions > the subscription > ⋯ > Cancel Subscription > Cancellation Date **Immediately**. One already canceled at period end shows no such option: Uncancel it first, then cancel it immediately.
- **Polar's review:** approved on 2026-11-25. Its domain check is the TXT record `_polar-challenge.askit.site` in Hostinger: keep it, Polar checks it again.
- **Who can buy:** until Polar approves the account, `BILLING_ENABLED=false` and only `BILLING_TESTER_IDS`. Billing opens with `BILLING_ENABLED=true` (Railway), `LANDING_MODE=pro` (Vercel) and a Vercel redeploy. **Open since 2026-11-26:** production has both. Closing it again is the reverse: `BILLING_ENABLED=false` and `LANDING_MODE=live`, with the Vercel redeploy. A redeploy from Vercel's dashboard may ask for an email code (identity check).

**Check:** `curl -X POST https://api.askit.site/billing/webhooks/polar` answers 403 `WEBHOOK_SIGNATURE_INVALID`; Polar's webhook page shows deliveries answered 202; `/openapi.json` lists `/billing/status`, `/billing/checkout`, `/billing/checkout/confirm` and `/billing/portal`.

## Cloudflare R2 (original files)

The API keeps the original of every uploaded document, so it can be re-indexed when chunking or the embedding model changes (rules, 16). Only the API touches R2; the web never holds its keys.

- **Account:** the owner's Cloudflare account, with the R2 subscription (free tier: 10 GB of storage, 1 million Class A and 10 million Class B operations a month; billed only above that).
- **Buckets:** both **private** (no public access, no custom domain), location automatic (Eastern North America), Standard storage class.
  - `askit-documents-dev`: local development.
  - `askit-documents`: production.
- **Object keys:** `businesses/<business_id>/documents/<document_id>`, never the file name. Deleting a document deletes its object.
- **Tokens:** Account API tokens (R2 → Manage API tokens), permission **Object Read & Write**, each scoped to **one bucket**:
  - `askit-api-dev`: only `askit-documents-dev`, for `apps/api/.env`.
  - The production token, only `askit-documents`, for Railway (created at the close of Phase 4).
- **Secret handling:** Cloudflare shows the secret once. If it is lost, roll the token, then update `.env` or Railway.
- **Endpoint:** `https://<R2_ACCOUNT_ID>.r2.cloudflarestorage.com`, region `auto` (built by the API from `R2_ACCOUNT_ID`).

**Check:** with the token's keys, putting, reading and deleting a small object works in its bucket, and putting one in the other bucket returns `AccessDenied`.

## Voyage AI (embeddings)

The API turns every chunk into a vector with Voyage `voyage-4` (1024 dimensions), so documents can be searched by meaning (plan, 7.1). Only the API calls Voyage; the web never holds its key.

- **Account:** the owner's Voyage AI account (dashboard.voyageai.com). The first 200 million `voyage-4` tokens are free, then USD 0.06 per million.
- **Payment method:** required before production.
  - Without one, the account gets only 3 requests and 10,000 tokens a minute, too little for long documents.
  - With one (usage tier 1), `voyage-4` allows 2,000 requests and 8 million tokens a minute, and the free tokens still apply.
- **Training opt-out** (before the demo opens, plan 7j): by default, Voyage may use what its API receives to train its models. Organization → Terms of Service → switch «Opted In» to «Opted Out» (it needs the payment method). Voyage then keeps no data, and the dashboard can't switch it back (legal@voyageai.com). The privacy and data policies say Askit asked for this. Done on 2026-11-12: the switch shows «Opted Out» and is locked.
- **Keys** (Voyage dashboard → API keys), so each one can be revoked on its own:
  - one for development, in `apps/api/.env`;
  - one for production, in Railway, created at the close of Phase 4.
- **Calls:** the HTTP API directly (`askit_api.embeddings.voyage`), up to 128 chunks per request. Rate limits (429), server errors and network failures are retried after 2, 10 and 30 seconds. If they keep failing, the document goes back to the queue (ADR 0003).
- **Changing the model:** documents and questions must use the same model, which every chunk records. A new model means re-embedding every chunk from the originals in R2. Uncovered groups record their anchor's model too: a new model's refusals start new groups until the old ones are re-anchored (a follow-up of 8.5).

**Check:** a document uploaded in the dashboard reaches `ready`, and the API log shows `voyage_embeddings texts=… tokens=…` lines and no `voyage_retry`.

## DeepSeek (answers)

The API writes each answer with DeepSeek, from the passages the search found (plan, Phase 5). Only the API calls DeepSeek; the web never holds its key.

- **Account:** the owner's DeepSeek account (platform.deepseek.com). Prepaid: when the balance runs out, DeepSeek answers `402` and Test my bot shows its error until the balance is topped up. About USD 5 covers thousands of answers (plan, 10.3).
- **Where and what for** (plan 7j): DeepSeek stores what it receives in China, and its privacy policy lists training its models among its purposes, with an opt-out. Before the demo opens, write to privacy@deepseek.com from the account's email asking it not to use the account's API data for training. The privacy and data policies say both things. Sent on 2026-11-12 from the account's email; DeepSeek's reply is pending.
- **Model:** `DEEPSEEK_MODEL`, `deepseek-flash` by default. The API only accepts models whose price it knows (`askit_api.llm.pricing`); a price change means updating that table.
- **Keys** (DeepSeek platform → API keys), so each one can be revoked on its own:
  - one for development, in `apps/api/.env`;
  - one for production, in Railway, created at the close of Phase 5.
- **Calls:** the HTTP API directly (`askit_api.llm.deepseek`), with JSON output and thinking off. Rate limits (429), server errors and network failures are retried after 1 and 3 seconds; a `402` or a bad key is not.
- **Cost:** each answer stores its cost in micro-USD, at the peak or off-peak price of the moment it was written.

**Check:** a question in Test my bot gets an answer with its source, and the API log shows a `deepseek_completion` line with its tokens and no `deepseek_retry`.

## Hostinger (domain and DNS)

`askit.site` was bought at Hostinger (renewal around October 18–20, 2027). Its DNS zone stays at Hostinger.

| Type | Name | Value | For |
|---|---|---|---|
| `A` | `@` | The IP Vercel shows for the domain (e.g. `216.198.79.1`) | Web |
| `CNAME` | `www` | `askit.site` (resolves to Vercel's IP; Vercel also accepts the target it shows) | Web |
| `TXT` | `_vercel` | `vc-domain-verify=askit.site,…` and `vc-domain-verify=www.askit.site,…` (two records) | Vercel domain check: the domain was linked to another Vercel account before |
| `CNAME` | `api` | The target Railway shows (e.g. `xxxxxxxx.up.railway.app`) | API |
| `TXT` | `_railway-verify.api` | The value Railway shows | API domain check |
| `MX` / `TXT` | `@` | The records of the email forwarding service (below) | Email |
| `CNAME` | `clerk` | `frontend-api.clerk.services` | Clerk sign-in (Frontend API) |
| `CNAME` | `accounts` | `accounts.clerk.services` | Clerk Account Portal |
| `CNAME` | `clkmail` | `mail.ghdm3w4uuhld.clerk.services` | Clerk's emails (codes, invitations) |
| `CNAME` | `clk._domainkey` | `dkim1.ghdm3w4uuhld.clerk.services` | Signature of Clerk's emails (DKIM) |
| `CNAME` | `clk2._domainkey` | `dkim2.ghdm3w4uuhld.clerk.services` | Signature of Clerk's emails (DKIM) |
| `TXT` | `resend._domainkey` | The key Resend shows (`p=MIGfMA0…`) | Signature of the emails sent with Resend (DKIM) |
| `CNAME` | `send` | `send.forge.rmta.net` (TTL 3600) | Resend's sending infrastructure. Needed: don't remove it |
| `CNAME` | `rsend` | `rsend.forge.rmta.net` (TTL 3600) | Resend's return path (`rsend.askit.site`): the SPF of its emails. Needed too |
| `TXT` | `_dmarc` | `v=DMARC1; p=none;` | DMARC, in monitoring mode: it rejects nothing |

Nameservers stay Hostinger's (`artemis`/`hermes.dns-parking.com`). The default parking `A` record for `@` was replaced with Vercel's. Use TTL 300 while changing records.

The `ghdm3w4uuhld` part of Clerk's records belongs to its production instance: a new instance shows new values.

**Check:** `nslookup askit.site 1.1.1.1` returns Vercel's IP, `nslookup api.askit.site 1.1.1.1` returns Railway's target and `nslookup clerk.askit.site 1.1.1.1` returns `frontend-api.clerk.services`.

## Email forwarding (`hola@askit.site`)

`hola@askit.site` is the public contact address and the channel for data requests (Ley 1581), so it must always reach the owner. It only forwards: it is not a mailbox. Sending from it goes through Resend (below), so replies to the launch email reach the owner here too.

- **Service:** ImprovMX (free plan), account of the owner's Gmail. Domain `askit.site` with the catch-all alias `*@askit.site` → the owner's Gmail (covers `hola@`).
- **Records in Hostinger:**

| Type | Name | Priority | Value |
|---|---|---|---|
| `MX` | `@` | 10 | `mx1.improvmx.com` |
| `MX` | `@` | 20 | `mx2.improvmx.com` |
| `TXT` | `@` | — | `v=spf1 include:spf.improvmx.com ~all` |

- The free plan only receives. Replying by hand as `hola@askit.site` needs SMTP (ImprovMX Premium or Resend's).
- Resend leaves these records alone: its emails use the return path `rsend.askit.site`, so the root keeps ImprovMX's MX and SPF. **Never add the MX on `@` that Resend offers under «Enable receiving»:** it would take `hola@askit.site` away from ImprovMX.

**Check:** an email sent to `hola@askit.site` from another account arrives in the owner's inbox.

## Resend (sending email)

Askit sends two kinds of email, both from the API's code; the web never holds a Resend key:

- **The waitlist's launch email,** the day the demo opens (plan, 7k), through `scripts/send_launch_email.py`.
- **The limit warnings** (plan, 8.6b): when a business's customers reach 80 % and then 100 % of the period's questions, its owner gets one email per level and period, at the email the account stored, in its language (English if it has none). The API sends them in the background after a link or widget answer, with `RESEND_API_KEY` from Railway. Each is claimed in `monthly_question_counts` before it goes, so it goes at most once; if Resend refuses it, the dashboard's notice remains. Its logs carry only ids and reasons (`limit_warning_sent`, `limit_warning_skipped reason=no_email`, `limit_warning_failed`), never the address.

- **Account:** the owner's Resend account, free plan: 100 emails a day and 3,000 a month. It also holds the owner's other projects' domains.
- **Retention:** Resend keeps each sent email (its content, metadata, events and logs) 30 days, on every plan (its docs, read 2026-11-29). The privacy and data policies say so for a deleted account's emails (8.7f): if Resend's retention changes, they change too.
- **Domain:** `askit.site`, region North Virginia (us-east-1), the one the privacy and data policies name; return path `rsend.askit.site` (7k's test emails went through it), with `send` as its sending infrastructure. Verified on 2026-11-12. Its DNS records are in the Hostinger table above, and both CNAMEs are needed.
  - **Tracking:** opens and clicks are off (no tracking subdomain), as the privacy policy says.
  - **Receiving:** off. The root's MX stays ImprovMX's (above).
- **Sender:** `Askit <hola@askit.site>` (`EMAIL_FROM`, the default). Replies reach the owner through the forwarding.
- **Keys** (Resend → API Keys), permission «Sending access», domain `askit.site` only:
  - `askit-dev`, in `apps/api/.env` (`RESEND_API_KEY`), for test sends and the local warnings;
  - a production key in Railway's `RESEND_API_KEY`, for the limit warnings (8.6), created before 8.6's merge. The launch send's old key `askit-prod-launch` is deleted then.
- **The warnings' test send:** `scripts/send_limit_warning.py --test-to <address>` sends both warnings in Spanish and English (4 emails) with the real texts, touching no business; `--ending` sends the texts of a plan canceled for its period's end. In production, from the API's container (Railway > the service > Console): `uv run python scripts/send_limit_warning.py --test-to <the owner's address>`. Locally: `uv run --env-file .env python scripts/send_limit_warning.py --test-to …`.
- **The launch send, at the close** (owner role, against Neon `main`, after `LANDING_MODE=live`):

```bash
cd apps/api
MIGRATIONS_DATABASE_URL="postgresql://askit_owner:…" RESEND_API_KEY="re_…" DEMO_QUESTIONS_PER_DAY=10 \
  uv run python scripts/send_launch_email.py --dry-run     # who is left, per language
MIGRATIONS_DATABASE_URL="…" RESEND_API_KEY="…" DEMO_QUESTIONS_PER_DAY=10 \
  uv run python scripts/send_launch_email.py --test-to <the owner's address>
MIGRATIONS_DATABASE_URL="…" RESEND_API_KEY="…" DEMO_QUESTIONS_PER_DAY=10 \
  uv run python scripts/send_launch_email.py --send        # up to 100; run again the next day for more
```

- **Deliverability:** the first test (2026-11-12) passed SPF and DKIM but landed in Gmail's spam: the domain had just started sending. It was marked as not spam in the owner's account. The close's test, the same day, reached the inbox in both languages.
- **The close (2026-11-12):** production's waitlist held only two test entries at `example.com`, which Resend refuses (422). They were deleted, so no launch email was sent. The production key `askit-prod-launch` can be deleted.

**Check:** `--test-to` reaches the inbox in Spanish and English, «firmado por: askit.site» in Gmail's details; after `--send`, Resend's Emails page shows them delivered and `--dry-run` says nobody is left.
