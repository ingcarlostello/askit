"""The evaluation endpoint (rules, 1 and D16). It only exists in development
(`EVAL_ENDPOINT_ENABLED`): production never registers it. It stays out of the
OpenAPI, so the web's generated types don't depend on it."""

from typing import Annotated

from fastapi import APIRouter, Depends, Request
from sqlalchemy.ext.asyncio import AsyncSession

from askit_api.assistant.service import AssistantService
from askit_api.core.config import Settings, get_settings
from askit_api.core.db import get_session
from askit_api.core.security import require_internal_caller
from askit_api.documents.router import get_embedding_provider
from askit_api.embeddings.base import EmbeddingProvider
from askit_api.eval.schemas import (
    EvalAnswerOut,
    EvalQuestionRequest,
    EvalSimilaritiesOut,
    EvalSimilaritiesRequest,
)
from askit_api.eval.service import EvalService, LlmForModel

router = APIRouter(
    prefix="/eval",
    tags=["eval"],
    include_in_schema=False,
    dependencies=[Depends(require_internal_caller)],
)


def get_llm_for_model(request: Request) -> LlmForModel:
    llm_for: LlmForModel = request.app.state.llm_for_model
    return llm_for


def get_eval_service(
    session: Annotated[AsyncSession, Depends(get_session)],
    embeddings: Annotated[EmbeddingProvider, Depends(get_embedding_provider)],
    llm_for: Annotated[LlmForModel, Depends(get_llm_for_model)],
    settings: Annotated[Settings, Depends(get_settings)],
) -> EvalService:
    return EvalService(
        session,
        embeddings,
        llm_for,
        voices=AssistantService(session),
        default_model=settings.deepseek_model,
        default_threshold=settings.similarity_threshold,
    )


@router.post("/ask")
async def ask(
    body: EvalQuestionRequest, service: Annotated[EvalService, Depends(get_eval_service)]
) -> EvalAnswerOut:
    """Answers like the chat, with the top-k, similarity threshold and model
    asked for, and stores nothing. Called by the scripts in `eval/`, with the
    internal secret, never by a browser."""
    return await service.ask(body)


@router.post("/similarities")
async def similarities(
    body: EvalSimilaritiesRequest, service: Annotated[EvalService, Depends(get_eval_service)]
) -> EvalSimilaritiesOut:
    """How alike each pair of questions is, with the chat's own question
    vectors. Called by `eval/grouping.py` to measure the cut that groups
    uncovered questions (plan, 8.5a1)."""
    return await service.similarities(body)
