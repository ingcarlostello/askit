# Askit

A RAG customer service chatbot that answers only from each business's documents, cites the source, and says "That's not in my database" when it doesn't know. Live at [askit.site](https://askit.site).

## Structure

```
askit/
├── apps/
│   ├── web/    Next.js + TypeScript + next-intl (en/es) → Vercel (Root Directory: apps/web)
│   └── api/    Python + FastAPI, managed with uv   → Railway (Root Directory: apps/api)
├── docs/       project docs (e.g. DEPLOYMENT.md)
├── eval/       evaluation question set and scripts
└── README.md
```

A simple monorepo with no Turborepo or Nx: the two apps use different languages and share no packages. Each app has its own dependencies, `.env.example` and deployment.

## Requirements

- Node.js 22+ and npm
- Python 3.13+ and [uv](https://docs.astral.sh/uv/)

## Run locally

In one terminal:

```bash
cd apps/api
uv sync
cp .env.example .env
uv run --env-file .env uvicorn app.main:app --reload
```

In another:

```bash
cd apps/web
npm install
cp .env.example .env.local
npm run dev
```

- Web: http://localhost:3000 (redirects to `/en` or `/es`)
- API: http://localhost:8000/health

See [apps/web/README.md](apps/web/README.md) and [apps/api/README.md](apps/api/README.md) for each app's scripts and checks.
