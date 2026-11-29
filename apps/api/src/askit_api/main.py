import asyncio
import logging
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager, suppress
from datetime import timedelta
from typing import Final

import httpx
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from askit_api.account.constants import EXPORT_WINDOW, EXPORTS_PER_HOUR
from askit_api.account.router import router as account_router
from askit_api.assistant.router import router as assistant_router
from askit_api.billing.polar import PolarPayments
from askit_api.billing.router import router as billing_router
from askit_api.businesses.router import router as businesses_router
from askit_api.chat.router import router as chat_router
from askit_api.conversations.router import router as conversations_router
from askit_api.core.auth import JwksSigningKeySource
from askit_api.core.config import Settings
from askit_api.core.db import create_engine, create_session_factory
from askit_api.core.errors import UnexpectedErrorMiddleware, register_exception_handlers
from askit_api.core.logging import configure_logging
from askit_api.core.monitoring import init_monitoring
from askit_api.core.rate_limit import (
    IDLE_KEYS_SWEEP_INTERVAL,
    ForgetsIdleKeys,
    SlidingWindowRateLimiter,
    forget_idle_keys_every,
)
from askit_api.core.request_limits import RequestSizeLimitMiddleware
from askit_api.core.security_headers import SecurityHeadersMiddleware
from askit_api.demo.constants import IP_WINDOW, QUESTIONS_PER_IP
from askit_api.demo.router import router as demo_router
from askit_api.documents.constants import BYTES_PER_MB, EMBEDDING_DIMENSIONS
from askit_api.documents.router import router as documents_router
from askit_api.email.base import EmailSender
from askit_api.email.resend import ResendEmailSender
from askit_api.embeddings.voyage import VoyageEmbeddings
from askit_api.eval.router import router as eval_router
from askit_api.limits.spam import SpamGuard
from askit_api.llm.deepseek import DeepSeekLlm
from askit_api.llm.pricing import DeepSeekModel
from askit_api.storage.r2 import R2Storage
from askit_api.suggestions.router import router as suggestions_router
from askit_api.uncovered.router import router as uncovered_router
from askit_api.usage.router import overview_router
from askit_api.usage.router import router as usage_router
from askit_api.visitor.constants import LINK_IP_WINDOW, LINK_QUESTIONS_PER_IP
from askit_api.visitor.router import router as visitor_router
from askit_api.visitor.router import widget_router as visitor_widget_router
from askit_api.waitlist.constants import SIGNUP_WINDOW, SIGNUPS_PER_IP
from askit_api.waitlist.router import router as waitlist_router
from askit_api.widget.constants import LOGO_IP_WINDOW, LOGO_REQUESTS_PER_IP
from askit_api.widget.router import logos_router
from askit_api.widget.router import router as widget_router

logger = logging.getLogger(__name__)

# Room for the multipart envelope around the largest valid upload.
UPLOAD_OVERHEAD_BYTES: Final = 64 * 1024


def create_app(settings: Settings | None = None) -> FastAPI:
    """App factory. Run it with `uvicorn askit_api.main:create_app --factory`."""
    settings = settings or Settings()
    configure_logging()
    init_monitoring(
        settings.sentry_dsn, settings.sentry_environment, release=settings.railway_git_commit_sha
    )
    # The engine connects lazily, on the first query.
    engine = create_engine(settings.database_url)
    # One HTTP client for the external APIs; it also opens connections lazily.
    http_client = httpx.AsyncClient()
    # Keyed by the visitor's IP, which the policies say is kept for a short time.
    waitlist_rate_limiter = SlidingWindowRateLimiter(SIGNUPS_PER_IP, SIGNUP_WINDOW)
    demo_rate_limiter = SlidingWindowRateLimiter(QUESTIONS_PER_IP, IP_WINDOW)
    # Keyed by the business and the visitor's IP.
    link_rate_limiter = SlidingWindowRateLimiter(LINK_QUESTIONS_PER_IP, LINK_IP_WINDOW)
    # Keyed by the visitor's IP, as askit.site's server forwards it.
    logo_rate_limiter = SlidingWindowRateLimiter(LOGO_REQUESTS_PER_IP, LOGO_IP_WINDOW)
    # Keyed by the account: Account's export (plan, 8.7d).
    export_rate_limiter = SlidingWindowRateLimiter(EXPORTS_PER_HOUR, EXPORT_WINDOW)
    # Holds visitors and IPs only while they can still be blocked (plan, 10.3).
    spam_guard = SpamGuard(timedelta(minutes=settings.spam_block_minutes))
    limiters: list[ForgetsIdleKeys] = [
        waitlist_rate_limiter,
        demo_rate_limiter,
        link_rate_limiter,
        logo_rate_limiter,
        export_rate_limiter,
        spam_guard,
    ]

    @asynccontextmanager
    async def lifespan(_app: FastAPI) -> AsyncIterator[None]:
        sweep = asyncio.create_task(forget_idle_keys_every(IDLE_KEYS_SWEEP_INTERVAL, limiters))
        yield
        sweep.cancel()
        with suppress(asyncio.CancelledError):
            await sweep
        await http_client.aclose()
        await engine.dispose()

    app = FastAPI(
        title="Askit API",
        lifespan=lifespan,
        # Development only: in production they don't exist (plan, 8.2c).
        docs_url="/docs" if settings.api_docs_enabled else None,
        redoc_url="/redoc" if settings.api_docs_enabled else None,
    )
    app.state.settings = settings
    app.state.session_factory = create_session_factory(engine)
    app.state.waitlist_rate_limiter = waitlist_rate_limiter
    app.state.demo_rate_limiter = demo_rate_limiter
    app.state.link_rate_limiter = link_rate_limiter
    app.state.logo_rate_limiter = logo_rate_limiter
    app.state.export_rate_limiter = export_rate_limiter
    app.state.spam_guard = spam_guard
    # Fetches Clerk's public keys lazily, on the first dashboard request.
    app.state.signing_key_source = JwksSigningKeySource(settings.clerk_jwks_url)
    app.state.file_storage = R2Storage(
        account_id=settings.r2_account_id,
        access_key_id=settings.r2_access_key_id.get_secret_value(),
        secret_access_key=settings.r2_secret_access_key.get_secret_value(),
        bucket=settings.r2_bucket,
    )
    app.state.embedding_provider = VoyageEmbeddings(
        http_client,
        api_key=settings.voyage_api_key.get_secret_value(),
        dimensions=EMBEDDING_DIMENSIONS,
    )

    def llm_for(model: DeepSeekModel) -> DeepSeekLlm:
        return DeepSeekLlm(
            http_client, api_key=settings.deepseek_api_key.get_secret_value(), model=model
        )

    app.state.llm_provider = llm_for(settings.deepseek_model)
    # Without Polar's settings, billing isn't configured here (plan, 8.4).
    app.state.payments = (
        None if settings.polar is None else PolarPayments(http_client, settings.polar)
    )
    app.state.email_sender = _email_sender(settings, http_client)

    register_exception_handlers(app)
    # No request may be bigger than the whole storage allowance of an account.
    app.add_middleware(
        RequestSizeLimitMiddleware,
        max_bytes=settings.max_storage_mb * BYTES_PER_MB + UPLOAD_OVERHEAD_BYTES,
    )
    # Added after the size limit so it wraps it, and wraps everything else too,
    # including the 500 responses.
    app.add_middleware(UnexpectedErrorMiddleware)
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.allowed_origins,
        allow_methods=["*"],
        allow_headers=["*"],
        # The export's name, which the browser asks for directly (plan, 8.7d).
        expose_headers=["Content-Disposition"],
    )
    # Outermost, so every response gets them, the CORS preflights too.
    app.add_middleware(SecurityHeadersMiddleware)

    @app.get("/health")
    def health() -> dict[str, str]:
        return {"status": "ok"}

    app.include_router(waitlist_router)
    app.include_router(businesses_router)
    app.include_router(assistant_router)
    app.include_router(documents_router)
    app.include_router(chat_router)
    app.include_router(conversations_router)
    app.include_router(uncovered_router)
    app.include_router(usage_router)
    app.include_router(overview_router)
    app.include_router(suggestions_router)
    app.include_router(widget_router)
    app.include_router(logos_router)
    app.include_router(demo_router)
    app.include_router(visitor_router)
    app.include_router(visitor_widget_router)
    app.include_router(billing_router)
    app.include_router(account_router)
    if settings.eval_endpoint_enabled:
        # Development only: compares models, so it needs a provider for each.
        app.state.llm_for_model = llm_for
        app.include_router(eval_router)
    return app


def _email_sender(settings: Settings, http_client: httpx.AsyncClient) -> EmailSender | None:
    """Resend, for the limit warnings (plan, 8.6b). Without its key the API
    still starts, and says once that every warning is skipped."""
    if settings.resend_api_key is None:
        logger.warning("email_disabled reason=no_key")
        return None
    return ResendEmailSender(
        http_client,
        api_key=settings.resend_api_key.get_secret_value(),
        sender=settings.email_from,
    )
