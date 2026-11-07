import asyncio
import logging
import time
from dataclasses import dataclass
from datetime import UTC, datetime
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
    question_block,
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
from askit_api.embeddings.base import EmbeddingProvider
from askit_api.ingestion.extractors.base import BlockLocation
from askit_api.llm.base import LlmCompletion, LlmError, LlmProvider
from askit_api.llm.pricing import TokenPrices, call_cost_micro_usd
from askit_api.prompts.loader import load_prompt
from askit_api.retrieval.service import RetrievalService

logger = logging.getLogger(__name__)

LOCATION: TypeAdapter[BlockLocation] = TypeAdapter(BlockLocation)


@dataclass
class _UsageTotals:
    """The calls behind one answer, retries included."""

    model: str
    input_tokens: int = 0
    cached_input_tokens: int = 0
    output_tokens: int = 0
    cost_micro_usd: int = 0

    def add(self, completion: LlmCompletion, cost_micro_usd: int) -> None:
        self.input_tokens += completion.input_tokens
        self.cached_input_tokens += completion.cached_input_tokens
        self.output_tokens += completion.output_tokens
        self.cost_micro_usd += cost_micro_usd

    def out(self, started: float) -> CallUsageOut:
        return CallUsageOut(
            model=self.model,
            input_tokens=self.input_tokens,
            cached_input_tokens=self.cached_input_tokens,
            output_tokens=self.output_tokens,
            cost_micro_usd=self.cost_micro_usd,
            latency_ms=round((time.perf_counter() - started) * 1000),
        )


class TestChatService:
    """Answers the owner's questions in Test my bot (plan, Phase 5). The
    session must be bound to the business (ADR 0001)."""

    def __init__(
        self,
        session: AsyncSession,
        embeddings: EmbeddingProvider,
        llm: LlmProvider,
        *,
        prices: TokenPrices,
    ) -> None:
        self._retrieval = RetrievalService(session, embeddings)
        self._llm = llm
        self._prices = prices

    async def answer(self, business_id: UUID, request: TestQuestionRequest) -> TestAnswerOut:
        """Raises EmbeddingError or LlmError if a provider fails."""
        if request.mode == "documents":
            return await self._answer_with_documents(business_id, request)
        # The answer without documents needs no search: both run at once.
        answer, without_documents = await asyncio.gather(
            self._answer_with_documents(business_id, request),
            self._answer_without_documents(request.question),
        )
        return answer.model_copy(update={"without_documents": without_documents})

    async def _answer_with_documents(
        self, business_id: UUID, request: TestQuestionRequest
    ) -> TestAnswerOut:
        started = time.perf_counter()
        totals = _UsageTotals(model=self._llm.model)
        passages = await self._retrieval.retrieve(business_id, request.question)
        parsed: ModelAnswer | None = None
        if passages:
            parsed = await self._ask(
                prompt=ANSWER_PROMPT,
                user=build_user_message(passages, request.question),
                max_tokens=ANSWER_MAX_TOKENS,
                output=ModelAnswer,
                totals=totals,
            )
        checked = (
            check_answer(parsed, [passage.content for passage in passages])
            if parsed is not None
            else _refusal_reason(has_passages=bool(passages))
        )
        language = parsed.language if parsed is not None else request.locale
        if isinstance(checked, str):
            logger.info("answer_refused reason=%s passages=%s", checked, len(passages))
            answer, quotes = refusal_text(language, request.question), {}
        else:
            answer, quotes = checked.answer, checked.quotes
        return TestAnswerOut(
            answerable=not isinstance(checked, str),
            answer=answer,
            language=language,
            passages=[
                PassageOut(
                    chunk_id=passage.id,
                    document_id=passage.document_id,
                    source_name=passage.source_name,
                    location=LOCATION.validate_python(passage.location),
                    content=passage.content,
                    relevance=passage.score,
                    cited=index in quotes,
                    quote=quotes.get(index),
                )
                for index, passage in enumerate(passages)
            ],
            usage=totals.out(started),
            without_documents=None,
        )

    async def _answer_without_documents(self, question: str) -> WithoutDocumentsOut | None:
        """Only for the comparison: if it fails, the real answer still shows."""
        started = time.perf_counter()
        totals = _UsageTotals(model=self._llm.model)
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
        return WithoutDocumentsOut(answer=parsed.answer, usage=totals.out(started))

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


def _refusal_reason(*, has_passages: bool) -> RefusalReason:
    return "INVALID_OUTPUT" if has_passages else "NO_PASSAGES"
