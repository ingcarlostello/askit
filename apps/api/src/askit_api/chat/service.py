import asyncio
import logging
from dataclasses import asdict
from typing import Final
from uuid import UUID

from askit_api.chat.answering import AnswerService, AnswerWithoutDocuments, DocumentsAnswer
from askit_api.chat.schemas import (
    CallUsageOut,
    TestAnswerOut,
    TestQuestionRequest,
    WithoutDocumentsOut,
)
from askit_api.conversations.constants import TEST_CHANNEL
from askit_api.conversations.helpers import refusal_kind
from askit_api.conversations.repository import AnswerUsage, NewMessage
from askit_api.conversations.service import ConversationsService

logger = logging.getLogger(__name__)

# What a conversation keeps of each cited passage (conversations.schemas.CitationOut).
CITATION_FIELDS: Final = {"chunk_id", "document_id", "source_name", "location", "content", "quote"}


class TestChatService:
    """Answers the owner's questions in Test my bot (plan, Phase 5) and keeps
    them in its conversations. The session behind both services must be bound
    to the business (ADR 0001)."""

    def __init__(self, answers: AnswerService, conversations: ConversationsService) -> None:
        self._answers = answers
        self._conversations = conversations

    async def answer(self, business_id: UUID, request: TestQuestionRequest) -> TestAnswerOut:
        """Raises ConversationNotFoundError for a conversation that isn't one
        of the business's test chats, and EmbeddingError or LlmError if a
        provider fails."""
        if request.conversation_id is not None:
            await self._conversations.check_conversation(
                business_id, request.conversation_id, TEST_CHANNEL
            )
        without_documents: AnswerWithoutDocuments | None = None
        if request.mode == "side_by_side":
            # The answer without documents needs no search: both run at once.
            answer, without_documents = await asyncio.gather(
                self._answers.answer(business_id, request.question, request.locale),
                self._answers.answer_without_documents(request.question),
            )
        else:
            answer = await self._answers.answer(business_id, request.question, request.locale)
        recorded = await self._conversations.record_message(
            business_id,
            request.conversation_id,
            new_message(request.question, answer, without_documents),
            TEST_CHANNEL,
        )
        timings = answer.timings
        logger.info(
            "answer_timings message_id=%s embedding_ms=%s search_ms=%s model_ms=%s total_ms=%s",
            recorded.message_id,
            timings.embedding_ms,
            timings.search_ms,
            timings.model_ms,
            timings.total_ms,
        )
        return TestAnswerOut(
            conversation_id=recorded.conversation_id,
            message_id=recorded.message_id,
            answerable=answer.answerable,
            refusal_kind=refusal_kind(answer.refusal_reason),
            answer=answer.answer,
            language=answer.language,
            passages=answer.passages,
            usage=usage_out(answer.usage),
            without_documents=None
            if without_documents is None
            else WithoutDocumentsOut(
                answer=without_documents.answer, usage=usage_out(without_documents.usage)
            ),
        )


def usage_out(usage: AnswerUsage) -> CallUsageOut:
    return CallUsageOut(
        model=usage.model,
        input_tokens=usage.input_tokens,
        cached_input_tokens=usage.cached_input_tokens,
        output_tokens=usage.output_tokens,
        cost_micro_usd=usage.cost_micro_usd,
        latency_ms=usage.latency_ms,
    )


def new_message(
    question: str, answer: DocumentsAnswer, without_documents: AnswerWithoutDocuments | None
) -> NewMessage:
    """The stored question: its answer, the cited passages as they were and the
    usage record (rules, 17). No visitor data (plan, 6.1)."""
    return NewMessage(
        question=question,
        answerable=answer.answerable,
        answer=answer.answer,
        language=answer.language,
        refusal_reason=answer.refusal_reason,
        citations=[
            passage.model_dump(mode="json", include=CITATION_FIELDS)
            for passage in answer.passages
            if passage.cited
        ],
        usage=answer.usage,
        without_documents=None
        if without_documents is None
        else {"answer": without_documents.answer, **asdict(without_documents.usage)},
    )
