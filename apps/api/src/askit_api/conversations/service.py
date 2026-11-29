from collections.abc import Sequence
from dataclasses import dataclass
from uuid import UUID

from pydantic import TypeAdapter
from sqlalchemy.ext.asyncio import AsyncSession

from askit_api.conversations import repository
from askit_api.conversations.constants import CONVERSATIONS_PAGE_SIZE, ConversationChannel
from askit_api.conversations.exceptions import ConversationNotFoundError
from askit_api.conversations.helpers import (
    ConversationCursor,
    decode_cursor,
    encode_cursor,
    refusal_kind,
)
from askit_api.conversations.models import Conversation, Message
from askit_api.conversations.repository import NewMessage
from askit_api.conversations.schemas import (
    AnswerFilter,
    CitationOut,
    ConversationListOut,
    ConversationOut,
    ConversationSummaryOut,
    LatestQuestionOut,
    MessageOut,
    UncoveredNoteOut,
)
from askit_api.core.i18n import Locale
from askit_api.uncovered import repository as uncovered_repository

# Stored values read back through the same validation as the API's output.
CITATIONS: TypeAdapter[list[CitationOut]] = TypeAdapter(list[CitationOut])
CHANNEL: TypeAdapter[ConversationChannel] = TypeAdapter(ConversationChannel)
LANGUAGE: TypeAdapter[Locale] = TypeAdapter(Locale)


@dataclass(frozen=True)
class RecordedMessage:
    conversation_id: UUID
    message_id: UUID


class ConversationsService:
    """The session must be bound to the business (ADR 0001)."""

    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def check_conversation(
        self, business_id: UUID, conversation_id: UUID, channel: ConversationChannel
    ) -> None:
        """Raises ConversationNotFoundError unless it's a conversation of this
        business in this channel."""
        conversation = await repository.find_conversation(
            self._session, business_id, conversation_id
        )
        if conversation is None or conversation.channel != channel:
            raise ConversationNotFoundError()

    async def record_message(
        self,
        business_id: UUID,
        conversation_id: UUID | None,
        message: NewMessage,
        channel: ConversationChannel,
    ) -> RecordedMessage:
        """Stores the question and its answer in its own transaction: in a new
        conversation of `channel` without `conversation_id`, else at the end
        of that one."""
        if conversation_id is None:
            conversation = await repository.add_conversation(self._session, business_id, channel)
        else:
            # Locked, so two questions at once can't take the same position.
            found = await repository.find_conversation(
                self._session, business_id, conversation_id, for_update=True
            )
            if found is None or found.channel != channel:
                raise ConversationNotFoundError()
            conversation = found
        message_id = await repository.add_message(self._session, conversation, message)
        await self._session.commit()
        return RecordedMessage(conversation_id=conversation.id, message_id=message_id)

    # Before `list`, which hides the built-in in the class's annotations.
    async def latest_questions(
        self, business_id: UUID, *, channels: Sequence[str], limit: int
    ) -> list[LatestQuestionOut]:
        """The most recent questions asked in `channels` (Overview, plan 8.6)."""
        found = await repository.list_latest_questions(
            self._session, business_id, channels=channels, limit=limit
        )
        return [
            LatestQuestionOut(
                message_id=message.id,
                conversation_id=message.conversation_id,
                channel=CHANNEL.validate_python(channel),
                question=message.question,
                language=LANGUAGE.validate_python(message.language),
                refusal_kind=refusal_kind(message.refusal_reason),
                asked_at=message.created_at,
            )
            for channel, message in found
        ]

    async def all_messages(self, business_id: UUID) -> list[tuple[Conversation, Message]]:
        """Every question and answer of the business with its conversation,
        for the account's export (plan, 8.7d)."""
        return await repository.list_all_messages(self._session, business_id)

    async def list(
        self,
        business_id: UUID,
        *,
        channel: str | None,
        answer: AnswerFilter | None,
        before: str | None,
    ) -> ConversationListOut:
        """A page of the list: from the start, or after the conversation the
        cursor `before` names. Raises ValueError for a cursor that isn't one."""
        summaries = await repository.list_conversations(
            self._session,
            business_id,
            channel=channel,
            answer=answer,
            before=decode_cursor(before) if before is not None else None,
            # One more than a page tells whether there's another.
            limit=CONVERSATIONS_PAGE_SIZE + 1,
        )
        page = summaries[:CONVERSATIONS_PAGE_SIZE]
        last = page[-1] if len(summaries) > CONVERSATIONS_PAGE_SIZE else None
        return ConversationListOut(
            conversations=[
                ConversationSummaryOut.model_validate(summary, from_attributes=True)
                for summary in page
            ],
            next_cursor=(
                encode_cursor(ConversationCursor(updated_at=last.updated_at, id=last.id))
                if last is not None
                else None
            ),
        )

    async def get(self, business_id: UUID, conversation_id: UUID) -> ConversationOut:
        """The conversation's questions in order; each refused one says the
        uncovered group it joined, if any (plan, 8.5d3)."""
        conversation = await repository.find_conversation(
            self._session, business_id, conversation_id
        )
        if conversation is None:
            raise ConversationNotFoundError()
        messages = await repository.list_messages(self._session, business_id, conversation_id)
        groups = {
            group.message_id: UncoveredNoteOut.model_validate(group, from_attributes=True)
            for group in await uncovered_repository.find_message_groups(
                self._session,
                business_id,
                [message.id for message in messages if not message.answerable],
            )
        }
        return ConversationOut(
            id=conversation.id,
            channel=CHANNEL.validate_python(conversation.channel),
            created_at=conversation.created_at,
            updated_at=conversation.updated_at,
            messages=[
                MessageOut(
                    id=message.id,
                    question=message.question,
                    answerable=message.answerable,
                    refusal_kind=refusal_kind(message.refusal_reason),
                    uncovered=groups.get(message.id),
                    answer=message.answer,
                    language=LANGUAGE.validate_python(message.language),
                    citations=CITATIONS.validate_python(message.citations),
                    without_documents_answer=_answer_without_documents(message.without_documents),
                    created_at=message.created_at,
                )
                for message in messages
            ],
        )


def _answer_without_documents(stored: dict[str, object] | None) -> str | None:
    answer = stored.get("answer") if stored is not None else None
    return answer if isinstance(answer, str) else None
