import logging
import math
from datetime import datetime

from sqlalchemy.ext.asyncio import AsyncSession

from askit_api.core.errors import RateLimitedError
from askit_api.core.rate_limit import SlidingWindowRateLimiter
from askit_api.waitlist import repository
from askit_api.waitlist.constants import DATA_POLICY_VERSION, UNKNOWN_CLIENT
from askit_api.waitlist.repository import NewWaitlistEntry
from askit_api.waitlist.schemas import JoinWaitlistRequest

logger = logging.getLogger(__name__)


class WaitlistService:
    def __init__(self, session: AsyncSession, rate_limiter: SlidingWindowRateLimiter) -> None:
        self._session = session
        self._rate_limiter = rate_limiter

    async def join(
        self, request: JoinWaitlistRequest, client_ip: str | None, now: datetime
    ) -> None:
        """Adds the person to the waitlist.

        A new email and one already on the list get the same result, so the
        API never reveals who signed up. No email is sent now: the only email
        is the launch notice (plan, Phase 3).
        """
        decision = self._rate_limiter.hit(client_ip or UNKNOWN_CLIENT, now)
        if not decision.is_allowed:
            raise RateLimitedError(math.ceil(decision.retry_after.total_seconds()))

        entry_id = await repository.insert_unless_listed(
            self._session,
            NewWaitlistEntry(
                name=request.name,
                email=request.email.lower(),
                business_type=request.business_type,
                locale=request.locale,
                consented_at=now,
                policy_version=DATA_POLICY_VERSION,
            ),
        )
        await self._session.commit()
        logger.info("waitlist_join is_new=%s", entry_id is not None)
