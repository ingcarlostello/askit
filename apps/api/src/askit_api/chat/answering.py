"""The answer with a business's documents (plan, Phases 5 and 6): the search,
the similarity threshold, the model and the citation check. It stores nothing:
Test my bot keeps its answers in its conversations, and the evaluation (Phase 7)
only measures them."""

import logging
import time
from dataclasses import dataclass
from datetime import UTC, datetime
from typing import Protocol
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
    ReplyVoice,
    build_user_message,
    check_answer,
    detect_language,
    passages_reaching,
    question_block,
    reason_without_answer,
    refusal_text,
)
from askit_api.chat.schemas import ModelAnswer, ModelAnswerWithoutDocuments, PassageOut
from askit_api.conversations.repository import AnswerUsage
from askit_api.core.config import Settings
from askit_api.core.i18n import Locale
from askit_api.embeddings.base import EmbeddingProvider
from askit_api.ingestion.constants import DocumentFormat
from askit_api.ingestion.extractors.base import BlockLocation
from askit_api.llm.base import LlmCompletion, LlmError, LlmProvider
from askit_api.llm.pricing import PEAK_PRICES, TokenPrices, call_cost_micro_usd
from askit_api.prompts.loader import load_prompt
from askit_api.retrieval.constants import DEFAULT_TOP_K
from askit_api.retrieval.service import RetrievalService, elapsed_ms

logger = logging.getLogger(__name__)

LOCATION: TypeAdapter[BlockLocation] = TypeAdapter(BlockLocation)
FORMAT: TypeAdapter[DocumentFormat] = TypeAdapter(DocumentFormat)


@dataclass(frozen=True)
class AnswerConfig:
    """How a question is answered. The API's settings give it; the evaluation
    changes it to compare configurations (rules, 1)."""

    top_k: int
    similarity_threshold: float
    # The price of the model the provider calls.
    prices: TokenPrices


class ReplyVoiceSource(Protocol):
    """Where the fixed replies get the business's name and contact channel
    (design 2d). The Assistant's settings give them (assistant.service), so
    this module never imports the Assistant."""

    async def reply_voice(self, business_id: UUID) -> ReplyVoice: ...


def answer_config_from(settings: Settings) -> AnswerConfig:
    """The configuration every chat answers with: the API's own settings."""
    return AnswerConfig(
        top_k=DEFAULT_TOP_K,
        similarity_threshold=settings.similarity_threshold,
        prices=PEAK_PRICES[settings.deepseek_model],
    )


@dataclass(frozen=True)
class AnswerTimings:
    """Where an answer's time went, in milliseconds. `total_ms` is the answer's
    latency: from the question's embedding to the citation check."""

    embedding_ms: int
    search_ms: int
    # Every call to the model, retries and their pauses included.
    model_ms: int
    total_ms: int


@dataclass(frozen=True)
class DocumentsAnswer:
    answerable: bool
    answer: str
    language: Locale
    refusal_reason: RefusalReason | None
    passages: list[PassageOut]
    usage: AnswerUsage
    timings: AnswerTimings
    # The question's vector and its model, from the search: a refusal joins its
    # uncovered group with it (plan, 8.5a2). Never logged.
    question_embedding: list[float]
    embedding_model: str


@dataclass(frozen=True)
class AnswerWithoutDocuments:
    answer: str
    usage: AnswerUsage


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
    model_ms: int = 0

    def add(self, completion: LlmCompletion, cost_micro_usd: int) -> None:
        self.llm_calls += 1
        self.input_tokens += completion.input_tokens
        self.cached_input_tokens += completion.cached_input_tokens
        self.output_tokens += completion.output_tokens
        self.cost_micro_usd += cost_micro_usd
        self.model_ms += completion.latency_ms

    def usage(self, latency_ms: int) -> AnswerUsage:
        is_called = self.llm_calls > 0
        return AnswerUsage(
            model=self.model if is_called else None,
            prompt_version=self.prompt_version if is_called else None,
            llm_calls=self.llm_calls,
            input_tokens=self.input_tokens,
            cached_input_tokens=self.cached_input_tokens,
            output_tokens=self.output_tokens,
            cost_micro_usd=self.cost_micro_usd,
            latency_ms=latency_ms,
        )


class AnswerService:
    """Answers one question with a business's documents, or without any for the
    comparison in Test my bot. The session must be bound to the business (ADR
    0001)."""

    def __init__(
        self,
        session: AsyncSession,
        embeddings: EmbeddingProvider,
        llm: LlmProvider,
        config: AnswerConfig,
        *,
        voices: ReplyVoiceSource,
    ) -> None:
        self._session = session
        self._retrieval = RetrievalService(session, embeddings)
        self._llm = llm
        self._config = config
        self._voices = voices

    async def answer(self, business_id: UUID, question: str, locale: Locale) -> DocumentsAnswer:
        """`locale` is the refusal's language when the question's is unknown.
        Raises EmbeddingError or LlmError if a provider fails."""
        started = time.perf_counter()
        totals = _UsageTotals(model=self._llm.model, prompt_version=ANSWER_PROMPT)
        found = await self._retrieval.retrieve(business_id, question, top_k=self._config.top_k)
        passages = found.passages
        # Read with the passages, in case the answer becomes a refusal.
        voice = await self._voices.reply_voice(business_id)
        # Ends the read transaction, so no database connection waits while the
        # model writes; the caller stores the answer in a transaction of its own.
        await self._session.commit()
        reaching = passages_reaching(passages, self._config.similarity_threshold)
        parsed: ModelAnswer | None = None
        if reaching:
            parsed = await self._ask(
                prompt=ANSWER_PROMPT,
                user=build_user_message(reaching, question),
                max_tokens=ANSWER_MAX_TOKENS,
                output=ModelAnswer,
                totals=totals,
            )
        checked = (
            check_answer(parsed, [passage.content for passage in reaching])
            if parsed is not None
            else reason_without_answer(len(passages), len(reaching))
        )
        language = parsed.language if parsed is not None else detect_language(question, locale)
        if isinstance(checked, str):
            logger.info("answer_refused reason=%s passages=%s", checked, len(passages))
            answer = refusal_text(language, question, checked, voice=voice)
            quotes, refusal_reason = {}, checked
        else:
            answer, quotes, refusal_reason = checked.answer, checked.quotes, None
        total_ms = elapsed_ms(started, time.perf_counter())
        return DocumentsAnswer(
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
            usage=totals.usage(total_ms),
            timings=AnswerTimings(
                embedding_ms=found.embedding_ms,
                search_ms=found.search_ms,
                model_ms=totals.model_ms,
                total_ms=total_ms,
            ),
            question_embedding=found.embedding,
            embedding_model=found.embedding_model,
        )

    async def answer_without_documents(self, question: str) -> AnswerWithoutDocuments | None:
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
        return AnswerWithoutDocuments(
            answer=parsed.answer, usage=totals.usage(elapsed_ms(started, time.perf_counter()))
        )

    async def _ask[M: BaseModel](
        self, *, prompt: str, user: str, max_tokens: int, output: type[M], totals: _UsageTotals
    ) -> M | None:
        """The model's reply as `output`, with one retry; None if both replies
        are invalid. Each call's cost goes into `totals` at the price of its time."""
        for attempt in range(1, MAX_ANSWER_ATTEMPTS + 1):
            completion = await self._llm.complete_json(
                system=load_prompt(prompt), user=user, max_tokens=max_tokens
            )
            totals.add(
                completion, call_cost_micro_usd(completion, self._config.prices, datetime.now(UTC))
            )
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
