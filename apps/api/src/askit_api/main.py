from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from askit_api.businesses.router import router as businesses_router
from askit_api.core.auth import JwksSigningKeySource
from askit_api.core.config import Settings
from askit_api.core.db import create_engine, create_session_factory
from askit_api.core.errors import UnexpectedErrorMiddleware, register_exception_handlers
from askit_api.core.logging import configure_logging
from askit_api.core.rate_limit import SlidingWindowRateLimiter
from askit_api.waitlist.constants import SIGNUP_WINDOW, SIGNUPS_PER_IP
from askit_api.waitlist.router import router as waitlist_router


def create_app(settings: Settings | None = None) -> FastAPI:
    """App factory. Run it with `uvicorn askit_api.main:create_app --factory`."""
    settings = settings or Settings()
    configure_logging()
    # The engine connects lazily, on the first query.
    engine = create_engine(settings.database_url)

    @asynccontextmanager
    async def lifespan(_app: FastAPI) -> AsyncIterator[None]:
        yield
        await engine.dispose()

    app = FastAPI(title="Askit API", lifespan=lifespan)
    app.state.settings = settings
    app.state.session_factory = create_session_factory(engine)
    app.state.waitlist_rate_limiter = SlidingWindowRateLimiter(SIGNUPS_PER_IP, SIGNUP_WINDOW)
    # Fetches Clerk's public keys lazily, on the first dashboard request.
    app.state.signing_key_source = JwksSigningKeySource(settings.clerk_jwks_url)

    register_exception_handlers(app)
    # Added last so it wraps everything, including the 500 responses.
    app.add_middleware(UnexpectedErrorMiddleware)
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.allowed_origins,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    @app.get("/health")
    def health() -> dict[str, str]:
        return {"status": "ok"}

    app.include_router(waitlist_router)
    app.include_router(businesses_router)
    return app
