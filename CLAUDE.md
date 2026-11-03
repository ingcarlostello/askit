# CLAUDE.md

Guidance for Claude Code when working in this repository.

## Project

Askit: a RAG customer service chatbot that answers only from each business's documents, cites the source, and says "That's not in my database" when it doesn't know. Live at askit.site.

## Structure

A simple monorepo with no Turborepo or Nx. The two apps share no packages.

- `apps/web/`: Next.js + TypeScript + next-intl (en/es). Deployed to Vercel. See `apps/web/AGENTS.md` and `apps/web/README.md`.
- `apps/api/`: Python + FastAPI, managed with uv. Deployed to Railway. See `apps/api/README.md`.
- `docs/`: project documentation.
- `eval/`: evaluation question set and scripts.

## Requirements

- Node.js 22+ and npm
- Python 3.13+ and uv

## Run locally

API:

```bash
cd apps/api
uv sync
cp .env.example .env
uv run --env-file .env uvicorn app.main:app --reload
```

Web:

```bash
cd apps/web
npm install
cp .env.example .env.local
npm run dev
```

- Web: http://localhost:3000 (redirects to `/en` or `/es`)
- API: http://localhost:8000/health

## Rules

- **Git is forbidden.** You are not allowed to do anything related to git: no `git add`, no commits, no push, no pull, no branches, no merge, no rebase, no stash, and no other git command (including through GitHub tools). Nothing. The user handles version control.
