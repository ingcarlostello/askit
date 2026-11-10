import asyncio
import logging
import time
from dataclasses import asdict, dataclass
from datetime import UTC, datetime
from typing import Final
from uuid import UUID

from pydantic import BaseModel, TypeAdapter, ValidationError
from sqlalchemy.ext.asyncio import AsyncSession

from askit_api.chat.constants import (
    ANSWER_MAX_TOKENS,
    ANSWER_PROMPT,
    ANSWER_WITHOUT_DOCUMENTS_PROMPT,
    MAX_ANSWER_ATTEMPTS,
    WITHOUT_DOCUMENTS_MAX_TOKENS,
)
from askit_api.chat.helpers import (
    RefusalReason,
    build_user_message,
    check_answer,
    detect_language,
    passages_reaching,
    question_block,
    reason_without_answer,
    refusal_text,
)
from askit_api.chat.schemas import (
    CallUsageOut,
    ModelAnswer,
    ModelAnswerWithoutDocuments,
    PassageOut,
    TestAnswerOut,
    TestQuestionRequest,
    WithoutDocumentsOut,
)
from askit_api.conversations.helpers import refusal_kind
from askit_api.conversations.repository import AnswerUsage, NewMessage
from askit_api.conversations.service import ConversationsService
from askit_api.core.i18n import Locale
from askit_api.embeddings.base import EmbeddingProvider
from askit_api.ingestion.constants import DocumentFormat
from askit_api.ingestion.extractors.base import BlockLocation
from askit_api.llm.base import LlmCompletion, LlmError, LlmProvider
from askit_api.llm.pricing import TokenPrices, call_cost_micro_usd
from askit_api.prompts.loader import load_prompt
from askit_api.retrieval.service import RetrievalService

logger = logging.getLogger(__name__)

LOCATION: TypeAdapter[BlockLocation] = TypeAdapter(BlockLocation)
FORMAT: TypeAdapter[DocumentFormat] = TypeAdapter(DocumentFormat)
# What a conversation keeps of each cited passage (conversations.schemas.CitationOut).
CITATION_FIELDS: Final = {"chunk_id", "document_id", "source_name", "location", "content", "quote"}


@dataclass
class _UsageTotals:
    """The calls behind one answer, retries included."""

    model: str
    prompt_version: str
    llm_calls: int = 0
    input_tokens: int = 0
    cached_input_tokens: int = 0
    output_tokens: int = 0
    cost_micro_usd: int = 0

    def add(self, completion: LlmCompletion, cost_micro_usd: int) -> None:
        self.llm_calls += 1
        self.input_tokens += completion.input_tokens
        self.cached_input_tokens += completion.cached_input_tokens
        self.output_tokens += completion.output_tokens
        self.cost_micro_usd += cost_micro_usd

    def usage(self, started: float) -> AnswerUsage:
        is_called = self.llm_calls > 0
        return AnswerUsage(
            model=self.model if is_called else None,
            prompt_version=self.prompt_version if is_called else None,
            llm_calls=self.llm_calls,
            input_tokens=self.input_tokens,
            cached_input_tokens=self.cached_input_tokens,
            output_tokens=self.output_tokens,
            cost_micro_usd=self.cost_micro_usd,
            latency_ms=round((time.perf_counter() - started) * 1000),
        )


@dataclass(frozen=True)
class _DocumentsAnswer:
    answerable: bool
    answer: str
    language: Locale
    refusal_reason: RefusalReason | None
    passages: list[PassageOut]
    usage: AnswerUsage


@dataclass(frozen=True)
class _AnswerWithoutDocuments:
    answer: str
    usage: AnswerUsage


class TestChatService:
    """Answers the owner's questions in Test my bot (plan, Phase 5) and keeps
    them in its conversations. The session must be bound to the business
    (ADR 0001)."""

    def __init__(
        self,
        session: AsyncSession,
        embeddings: EmbeddingProvider,
        llm: LlmProvider,
        *,
        prices: TokenPrices,
        conversations: ConversationsService,
        similarity_threshold: float,
    ) -> None:
        self._similarity_threshold = similarity_threshold
        self._session = session
        self._retrieval = RetrievalService(session, embeddings)
        self._llm = llm
        self._prices = prices
        self._conversations = conversations

    async def answer(self, business_id: UUID, request: TestQuestionRequest) -> TestAnswerOut:
        """Raises ConversationNotFoundError for a conversation that isn't one
        of the business's test chats, and EmbeddingError or LlmError if a
        provider fails."""
        if request.conversation_id is not None:
            await self._conversations.check_test_conversation(business_id, request.conversation_id)
        without_documents: _AnswerWithoutDocuments | None = None
        if request.mode == "side_by_side":
            # The answer without documents needs no search: both run at once.
            answer, without_documents = await asyncio.gather(
                self._answer_with_documents(business_id, request),
                self._answer_without_documents(request.question),
            )
        else:
            answer = await self._answer_with_documents(business_id, request)
        recorded = await self._conversations.record_test_message(
            business_id,
            request.conversation_id,
            _new_message(request.question, answer, without_documents),
        )
        return TestAnswerOut(
            conversation_id=recorded.conversation_id,
            message_id=recorded.message_id,
            answerable=answer.answerable,
            refusal_kind=refusal_kind(answer.refusal_reason),
            answer=answer.answer,
            language=answer.language,
            passages=answer.passages,
            usage=_usage_out(answer.usage),
            without_documents=None
            if without_documents is None
            else WithoutDocumentsOut(
                answer=without_documents.answer, usage=_usage_out(without_documents.usage)
            ),
        )

    async def _answer_with_documents(
        self, business_id: UUID, request: TestQuestionRequest
    ) -> _DocumentsAnswer:
        started = time.perf_counter()
        totals = _UsageTotals(model=self._llm.model, prompt_version=ANSWER_PROMPT)
        passages = await self._retrieval.retrieve(business_id, request.question)
        # Ends the read transaction, so no database connection waits while the
        # model writes; the answer is stored in a transaction of its own.
        await self._session.commit()
        reaching = passages_reaching(passages, self._similarity_threshold)
        parsed: ModelAnswer | None = None
        if reaching:
            parsed = await self._ask(
                prompt=ANSWER_PROMPT,
                user=build_user_message(reaching, request.question),
                max_tokens=ANSWER_MAX_TOKENS,
                output=ModelAnswer,
                totals=totals,
            )
        checked = (
            check_answer(parsed, [passage.content for passage in reaching])
            if parsed is not None
            else reason_without_answer(len(passages), len(reaching))
        )
        language = (
            parsed.language
            if parsed is not None
            else detect_language(request.question, request.locale)
        )
        if isinstance(checked, str):
            logger.info("answer_refused reason=%s passages=%s", checked, len(passages))
            answer = refusal_text(language, request.question, checked)
            quotes, refusal_reason = {}, checked
        else:
            answer, quotes, refusal_reason = checked.answer, checked.quotes, None
        return _DocumentsAnswer(
            answerable=refusal_reason is None,
            answer=answer,
            language=language,
            refusal_reason=refusal_reason,
            passages=[
                PassageOut(
                    chunk_id=passage.id,
                    document_id=passage.document_id,
                    source_name=passage.source_name,
                    format=FORMAT.validate_python(passage.format),
                    location=LOCATION.validate_python(passage.location),
                    content=passage.content,
                    relevance=passage.score,
                    cited=index in quotes,
                    quote=quotes.get(index),
                )
                for index, passage in enumerate(passages)
            ],
            usage=totals.usage(started),
        )

    async def _answer_without_documents(self, question: str) -> _AnswerWithoutDocuments | None:
        """Only for the comparison: if it fails, the real answer still shows."""
        started = time.perf_counter()
        totals = _UsageTotals(model=self._llm.model, prompt_version=ANSWER_WITHOUT_DOCUMENTS_PROMPT)
        try:
            parsed = await self._ask(
                prompt=ANSWER_WITHOUT_DOCUMENTS_PROMPT,
                user=question_block(question),
                max_tokens=WITHOUT_DOCUMENTS_MAX_TOKENS,
                output=ModelAnswerWithoutDocuments,
                totals=totals,
            )
        except LlmError as error:
            logger.warning("answer_without_documents_failed reason=%s", error)
            return None
        if parsed is None:
            return None
        return _AnswerWithoutDocuments(answer=parsed.answer, usage=totals.usage(started))

    async def _ask[M: BaseModel](
        self, *, prompt: str, user: str, max_tokens: int, output: type[M], totals: _UsageTotals
    ) -> M | None:
        """The model's reply as `output`, with one retry; None if both replies
        are invalid. Each call's cost goes into `totals` at the price of its time."""
        for attempt in range(1, MAX_ANSWER_ATTEMPTS + 1):
            completion = await self._llm.complete_json(
                system=load_prompt(prompt), user=user, max_tokens=max_tokens
            )
            totals.add(completion, call_cost_micro_usd(completion, self._prices, datetime.now(UTC)))
            try:
                return output.model_validate_json(completion.content)
            except ValidationError:
                logger.warning(
                    "answer_invalid_output prompt=%s attempt=%s finish_reason=%s",
                    prompt,
                    attempt,
                    completion.finish_reason,
                )
        return None


def _usage_out(usage: AnswerUsage) -> CallUsageOut:
    return CallUsageOut(
        model=usage.model,
        input_tokens=usage.input_tokens,
        cached_input_tokens=usage.cached_input_tokens,
        output_tokens=usage.output_tokens,
        cost_micro_usd=usage.cost_micro_usd,
        latency_ms=usage.latency_ms,
    )


def _new_message(
    question: str, answer: _DocumentsAnswer, without_documents: _AnswerWithoutDocuments | None
) -> NewMessage:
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
