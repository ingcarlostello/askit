from collections.abc import Callable

from sqlalchemy.ext.asyncio import AsyncSession

from askit_api.businesses.service import BusinessService
from askit_api.chat.answering import AnswerConfig, AnswerService, ReplyVoiceSource
from askit_api.chat.constants import ANSWER_PROMPT
from askit_api.chat.service import usage_out
from askit_api.conversations.helpers import refusal_kind
from askit_api.core.db import bind_business
from askit_api.embeddings.base import EmbeddingProvider
from askit_api.eval.exceptions import BusinessNotFoundError
from askit_api.eval.schemas import (
    EvalAnswerOut,
    EvalConfigOut,
    EvalQuestionRequest,
    EvalSimilaritiesOut,
    EvalSimilaritiesRequest,
    EvalTimingsOut,
)
from askit_api.eval.utils import similarity_matrix
from askit_api.llm.base import LlmProvider
from askit_api.llm.pricing import PEAK_PRICES, DeepSeekModel
from askit_api.retrieval.constants import DEFAULT_TOP_K

# The provider for each model the evaluation can compare.
type LlmForModel = Callable[[DeepSeekModel], LlmProvider]


class EvalService:
    """Answers a question the way the chat does, with the configuration the
    evaluation asks for, and stores nothing (rules, 1 and D16)."""

    def __init__(
        self,
        session: AsyncSession,
        embeddings: EmbeddingProvider,
        llm_for: LlmForModel,
        *,
        voices: ReplyVoiceSource,
        default_model: DeepSeekModel,
        default_threshold: float,
    ) -> None:
        self._session = session
        self._embeddings = embeddings
        self._llm_for = llm_for
        self._voices = voices
        self._default_model = default_model
        self._default_threshold = default_threshold

    async def similarities(self, request: EvalSimilaritiesRequest) -> EvalSimilaritiesOut:
        """How alike each pair of questions is, with the vectors the chat's search
        gives them, to measure the cut that groups uncovered questions (plan,
        8.5a1). Raises EmbeddingError if Voyage fails."""
        vectors = await self._embeddings.embed_queries(request.questions)
        return EvalSimilaritiesOut(
            embedding_model=self._embeddings.model, similarities=similarity_matrix(vectors)
        )

    async def ask(self, request: EvalQuestionRequest) -> EvalAnswerOut:
        """Raises BusinessNotFoundError, and EmbeddingError or LlmError if a
        provider fails."""
        if await BusinessService(self._session).find(request.business_id) is None:
            raise BusinessNotFoundError()
        # Row-Level Security on top of the search's own filter, as in the chat.
        await bind_business(self._session, request.business_id)
        model = request.model if request.model is not None else self._default_model
        config = AnswerConfig(
            top_k=request.top_k if request.top_k is not None else DEFAULT_TOP_K,
            similarity_threshold=request.similarity_threshold
            if request.similarity_threshold is not None
            else self._default_threshold,
            prices=PEAK_PRICES[model],
        )
        answers = AnswerService(
            self._session, self._embeddings, self._llm_for(model), config, voices=self._voices
        )
        answer = await answers.answer(request.business_id, request.question, request.locale)
        return EvalAnswerOut(
            answerable=answer.answerable,
            refusal_kind=refusal_kind(answer.refusal_reason),
            refusal_reason=answer.refusal_reason,
            answer=answer.answer,
            language=answer.language,
            passages=answer.passages,
            usage=usage_out(answer.usage),
            timings=EvalTimingsOut(
                embedding_ms=answer.timings.embedding_ms,
                search_ms=answer.timings.search_ms,
                model_ms=answer.timings.model_ms,
                total_ms=answer.timings.total_ms,
            ),
            config=EvalConfigOut(
                top_k=config.top_k,
                similarity_threshold=config.similarity_threshold,
                model=model,
                prompt_version=ANSWER_PROMPT,
            ),
        )
