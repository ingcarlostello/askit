# askit-api

Python + FastAPI, managed with [uv](https://docs.astral.sh/uv/). Deployed on Railway with Root Directory `apps/api`.

## Run

```bash
uv sync
cp .env.example .env
uv run --env-file .env uvicorn app.main:app --reload
```

Open http://localhost:8000/health (returns `{"status": "ok"}`) or http://localhost:8000/docs.

## Checks

```bash
uv run pytest
uv run ruff check .
uv run ruff format --check .
```
