# Image for Railway (Root Directory apps/api). Same Python and uv as local dev.
FROM python:3.14-slim

COPY --from=ghcr.io/astral-sh/uv:0.13.7 /uv /bin/uv

WORKDIR /app
ENV UV_COMPILE_BYTECODE=1 \
    UV_LINK_MODE=copy \
    UV_NO_DEV=1 \
    UV_PYTHON_DOWNLOADS=never \
    PYTHONUNBUFFERED=1

# Dependencies first, so code changes don't reinstall them.
COPY pyproject.toml uv.lock README.md ./
RUN uv sync --locked --no-install-project

COPY src ./src
COPY migrations ./migrations
COPY alembic.ini ./
COPY scripts ./scripts
RUN uv sync --locked

ENV PATH="/app/.venv/bin:$PATH"

# Railway sets PORT. Migrations run before each deploy (the pre-deploy command
# in Railway's service settings, docs/DEPLOYMENT.md). No access log: its lines
# hold the caller's IP and the path with its query (rules, 16); Railway's own
# HTTP logs keep the requests.
CMD ["sh", "-c", "uvicorn askit_api.main:create_app --factory --host 0.0.0.0 --port ${PORT:-8000} --proxy-headers --forwarded-allow-ips '*' --no-access-log"]
