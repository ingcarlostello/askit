# askit-api

Python + FastAPI, managed with [uv](https://docs.astral.sh/uv/). Deployed on Railway with Root Directory `apps/api`. Postgres on Neon, with SQLAlchemy 2 (async) and Alembic.

## Run

```bash
uv sync
cp .env.example .env              # fill in the values
uv run --env-file .env alembic upgrade head
uv run --env-file .env uvicorn askit_api.main:create_app --factory --reload
```

Open http://localhost:8000/health (returns `{"status": "ok"}`) or http://localhost:8000/docs.

## Layout

```text
src/askit_api/
├── main.py        App factory: routers, middleware, exception handlers
├── core/          config (settings), db, errors, security, rate_limit, logging, i18n
└── waitlist/      router → service → repository, plus models, schemas, constants
migrations/        Alembic (the owner role runs them; the app connects as askit_app)
tests/             Mirrors src/
```

Each feature package has the same roles (see `.claude/rules/askit-architecture-rules.md`, section 5): the router handles HTTP only, the service holds the rules, the repository talks to Postgres.

## Database roles

- `MIGRATIONS_DATABASE_URL`: the role that owns the tables. Only Alembic uses it.
- `DATABASE_URL`: `askit_app`, which owns nothing, so it can never bypass Row-Level Security. Migrations grant it only what the API needs.

New migration: `uv run --env-file .env alembic revision -m "describe the change"`. Never edit a migration that already ran on Neon; add a new one.

## Waitlist

`POST /waitlist` is called only by the web server, never by a browser: it requires the `X-Internal-Secret` header (`INTERNAL_API_SECRET`, the same value in Vercel and Railway). The web forwards the visitor's IP in `X-Client-IP`, used only in memory to allow 5 sign-ups per IP every 10 minutes. A new email and one already on the list both get `202`, so the API never reveals who signed up. No email is sent at sign-up: the only email is the launch notice.

## Checks

```bash
uv run ruff check .
uv run ruff format --check .
uv run mypy
uv run --env-file .env pytest
```

Database tests need `TEST_DATABASE_URL` (a Neon branch reserved for tests, as the owner role); without it they are skipped and pytest says so.

## OpenAPI

The web generates its types from this API's OpenAPI. With the API running, run `npm run gen:api-types` in `apps/web` after changing a schema, and commit `src/lib/api/schema.d.ts` with the change.
