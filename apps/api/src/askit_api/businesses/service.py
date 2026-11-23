import logging
from uuid import UUID

from sqlalchemy.ext.asyncio import AsyncSession

from askit_api.businesses import repository
from askit_api.businesses.exceptions import (
    InvalidLinkAddressError,
    LinkAddressAlreadySetError,
    LinkAddressTakenError,
)
from askit_api.businesses.helpers import public_slug_problem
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

    async def find_by_widget_key(self, public_key: str) -> Business | None:
        """The business whose widget's snippet has that key, whether it answers
        or not."""
        return await repository.find_by_public_key(self._session, public_key)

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

    async def set_link_address(self, business: Business, slug: str) -> None:
        """Gives the business its link's address, askit.site/c/<slug>, once
        (plan, 8.3): after that, only support changes it, as the owner role
        (scripts/set_public_link.py). Its own address again changes nothing.
        The session must be bound to the business, and the caller commits.

        Raises InvalidLinkAddressError, LinkAddressTakenError and
        LinkAddressAlreadySetError."""
        if business.public_slug == slug:
            return
        if business.public_slug is not None:
            raise LinkAddressAlreadySetError()
        problem = public_slug_problem(slug, allow_reserved=False)
        if problem is not None:
            raise InvalidLinkAddressError(problem)
        if await repository.is_slug_used(self._session, slug):
            raise LinkAddressTakenError()
        outcome = await repository.set_public_slug_once(self._session, business.id, slug)
        if outcome == "taken":
            raise LinkAddressTakenError()
        if outcome == "already_set":
            raise LinkAddressAlreadySetError()
        logger.info("link_address_set business_id=%s", business.id)
