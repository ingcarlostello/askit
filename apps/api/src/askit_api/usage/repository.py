"""Usage's reads over a period's messages. Every function takes the business
and filters by it in SQL, in each table it reads, on top of Row-Level Security
(rules, 16). ix_messages_business_id_created_at (migration 0014) serves them."""

from datetime import datetime
from uuid import UUID

from sqlalchemy import ColumnElement, and_, func, select
from sqlalchemy.ext.asyncio import AsyncSession

from askit_api.conversations.models import Conversation, Message
from askit_api.limits.helpers import Period
from askit_api.usage.helpers import CUSTOMER_CHANNELS, QuestionGroup


def _in_period(business_id: UUID, period: Period) -> ColumnElement[bool]:
    return and_(
        Message.business_id == business_id,
        Conversation.business_id == business_id,
        Message.created_at >= period.start,
        Message.created_at < period.end,
    )


_OF_ITS_CONVERSATION = and_(
    Conversation.business_id == Message.business_id, Conversation.id == Message.conversation_id
)


async def count_questions(
    session: AsyncSession, business_id: UUID, period: Period
) -> list[QuestionGroup]:
    """The period's questions in every channel, counted by channel, language
    and refusal reason."""
    statement = (
        select(Conversation.channel, Message.language, Message.refusal_reason, func.count())
        .join(Conversation, _OF_ITS_CONVERSATION)
        .where(_in_period(business_id, period))
        .group_by(Conversation.channel, Message.language, Message.refusal_reason)
    )
    rows = await session.execute(statement)
    return [
        QuestionGroup(channel, language, refusal_reason, questions)
        for channel, language, refusal_reason, questions in rows
    ]


async def customer_question_times(
    session: AsyncSession, business_id: UUID, period: Period
) -> list[datetime]:
    """When each of the period's link and widget questions came: at most the
    period's limit, so they're added into the owner's days in Python, exactly
    in any time zone."""
    statement = (
        select(Message.created_at)
        .join(Conversation, _OF_ITS_CONVERSATION)
        .where(_in_period(business_id, period), Conversation.channel.in_(CUSTOMER_CHANNELS))
    )
    return list((await session.scalars(statement)).all())
