import logging
import time
from dataclasses import dataclass
from datetime import UTC, datetime
from typing import Protocol
from uuid import UUID

from pydantic import TypeAdapter, ValidationError
from sqlalchemy.ext.asyncio import AsyncSession

from askit_api.core.i18n import Locale
from askit_api.llm.base import LlmCompletion, LlmError, LlmProvider
from askit_api.llm.pricing import TokenPrices, call_cost_micro_usd
from askit_api.prompts.loader import load_prompt
from askit_api.suggestions import repository
from askit_api.suggestions.constants import (
    MAX_SUGGESTION_ATTEMPTS,
    SAMPLE_MAX_CHARS,
    SAMPLE_PASSAGES,
    SUGGESTIONS_MAX_TOKENS,
    SUGGESTIONS_PROMPT,
)
from askit_api.suggestions.helpers import accept_suggestions, build_user_message, fit_passages
from askit_api.suggestions.models import SuggestedQuestions
from askit_api.suggestions.schemas import ModelSuggestions, OwnerQuestion, SuggestedQuestion

logger = logging.getLogger(__name__)


class OwnerQuestionsSource(Protocol):
    """Where the questions the owner wrote come from: the Assistant's settings
    (assistant.service), so this module never imports the Assistant."""

    async def owner_questions(self, business_id: UUID) -> list[OwnerQuestion] | None:
        """None while the owner uses Askit's; [] when they want none."""
        ...


# Stored questions read back through the same validation they were written with.
QUESTIONS: TypeAdapter[list[SuggestedQuestion]] = TypeAdapter(list[SuggestedQuestion])


@dataclass
class _Usage:
    """The calls behind one set of questions, the retry included (rules, 17)."""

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


class SuggestionsService:
    """The questions a customer can ask with a click (plan, Phase 5): the ones
    the owner wrote (8.1c), or else the ones Askit suggests from the business's
    documents. The session must be bound to the business (ADR 0001)."""

    def __init__(
        self,
        session: AsyncSession,
        llm: LlmProvider,
        *,
        prices: TokenPrices,
        owner_questions: OwnerQuestionsSource,
    ) -> None:
        self._session = session
        self._llm = llm
        self._prices = prices
        self._owner_questions = owner_questions

    async def suggested_questions(self, business_id: UUID, locale: Locale) -> list[str]:
        """The questions in `locale`. The owner's replace Askit's, with no model
        call, and stay when the documents change; each one shows in the other
        language when it has none in `locale`."""
        owner = await self._owner_questions.owner_questions(business_id)
        if owner is not None:
            return [question.text(locale) for question in owner]
        return [question.text(locale) for question in await self.generated(business_id)]

    async def generated(self, business_id: UUID) -> list[SuggestedQuestion]:
        """Askit's own, the ones written for the business's passages as they
        are now, with this prompt. When there are none yet (a document changed,
        or the prompt did), the model writes them first: one call, made by
        whoever asks first. None without passages, nor when the model can't be
        reached; then the next call tries again."""
        # Read before the passages it describes: if a document changes in
        # between, the questions are written again next time, never kept stale.
        fingerprint = await repository.passages_fingerprint(self._session, business_id)
        if fingerprint is None:
            return []
        found = await self._find(business_id, fingerprint)
        if found is None:
            found = await self._write(business_id, fingerprint)
        if found is None:
            return []
        return QUESTIONS.validate_python(found.questions)

    async def stored(self, business_id: UUID) -> list[SuggestedQuestion]:
        """Askit's own as they're stored, never written now: a visitor's page
        doesn't make the model write them (plan, 8.2). None until the owner's
        dashboard wrote a set for the passages as they are now."""
        fingerprint = await repository.passages_fingerprint(self._session, business_id)
        found = None if fingerprint is None else await self._find(business_id, fingerprint)
        return [] if found is None else QUESTIONS.validate_python(found.questions)

    async def _find(self, business_id: UUID, fingerprint: str) -> SuggestedQuestions | None:
        return await repository.find_suggestions(
            self._session, business_id, fingerprint=fingerprint, prompt_version=SUGGESTIONS_PROMPT
        )

    async def _write(self, business_id: UUID, fingerprint: str) -> SuggestedQuestions | None:
        """A new set from a sample of the passages, stored with its usage. A
        reply that is still invalid after the retry is stored as an empty set:
        the same passages would get the same reply."""
        sample = await repository.sample_passages(self._session, business_id, limit=SAMPLE_PASSAGES)
        passages = fit_passages(sample, SAMPLE_MAX_CHARS)
        # Ends the read transaction, so no database connection waits while the
        # model writes; the set is stored in a transaction of its own.
        await self._session.commit()
        started = time.perf_counter()
        usage = _Usage()
        try:
            output = await self._ask(build_user_message(passages), usage)
        except LlmError as error:
            logger.warning("suggestions_failed reason=%s", error)
            return None
        questions = accept_suggestions(output, len(passages)) if output is not None else []
        suggestions = SuggestedQuestions(
            business_id=business_id,
            passages_fingerprint=fingerprint,
            questions=[question.model_dump() for question in questions],
            model=self._llm.model,
            prompt_version=SUGGESTIONS_PROMPT,
            llm_calls=usage.llm_calls,
            input_tokens=usage.input_tokens,
            cached_input_tokens=usage.cached_input_tokens,
            output_tokens=usage.output_tokens,
            cost_micro_usd=usage.cost_micro_usd,
            latency_ms=round((time.perf_counter() - started) * 1000),
        )
        await repository.add_suggestions(self._session, suggestions)
        await self._session.commit()
        logger.info(
            "suggestions_written count=%s passages=%s llm_calls=%s cost_micro_usd=%s",
            len(questions),
            len(passages),
            usage.llm_calls,
            usage.cost_micro_usd,
        )
        return suggestions

    async def _ask(self, user: str, usage: _Usage) -> ModelSuggestions | None:
        """The model's reply, with one retry; None if both replies are invalid.
        Each call's cost goes into `usage` at the price of its time."""
        for attempt in range(1, MAX_SUGGESTION_ATTEMPTS + 1):
            completion = await self._llm.complete_json(
                system=load_prompt(SUGGESTIONS_PROMPT), user=user, max_tokens=SUGGESTIONS_MAX_TOKENS
            )
            usage.add(completion, call_cost_micro_usd(completion, self._prices, datetime.now(UTC)))
            try:
                return ModelSuggestions.model_validate_json(completion.content)
            except ValidationError:
                logger.warning(
                    "suggestions_invalid_output attempt=%s finish_reason=%s",
                    attempt,
                    completion.finish_reason,
                )
        return None
