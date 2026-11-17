import logging
from uuid import UUID

from sqlalchemy.ext.asyncio import AsyncSession

from askit_api.businesses import repository
from askit_api.businesses.models import Business

logger = logging.getLogger(__name__)


class BusinessService:
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def find(self, business_id: UUID) -> Business | None:
        """A business by its id. Only for callers that never get the id from a
        person: the dashboard finds the business by its signed-in owner."""
        return await repository.find_by_id(self._session, business_id)

    async def find_demo(self, demo_slug: str) -> Business | None:
        """A demo business by its slug; never a business that isn't one."""
        return await repository.find_by_demo_slug(self._session, demo_slug)

    async def find_by_link(self, public_slug: str) -> Business | None:
        """The business whose link has that address, whether it answers or not."""
        return await repository.find_by_public_slug(self._session, public_slug)

    async def list_demo(self) -> list[Business]:
        return await repository.list_demo_businesses(self._session)

    async def ensure_for_owner(self, owner_user_id: str) -> Business:
        """The owner's business, created on their first dashboard visit.

        Temporary until Phase 8, when the business is created after payment.
        Two first requests at once still create a single business: the losing
        insert waits for the other one to commit and then finds its row.
        """
        business = await repository.find_by_owner(self._session, owner_user_id)
        if business is not None:
            return business

        created = await repository.insert_unless_owned(self._session, owner_user_id)
        if created is None:
            existing = await repository.find_by_owner(self._session, owner_user_id)
            if existing is None:
                raise RuntimeError("business vanished after a conflicting insert")
            await self._session.commit()
            return existing

        await self._session.commit()
        logger.info("business_created business_id=%s", created.id)
        return created
