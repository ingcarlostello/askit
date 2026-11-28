from datetime import datetime
from typing import Annotated

from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from askit_api.billing.router import get_billing_service
from askit_api.billing.service import BillingService
from askit_api.businesses.dependencies import DASHBOARD_ERRORS, get_current_business
from askit_api.businesses.models import Business
from askit_api.chat.router import get_test_chat_service
from askit_api.chat.service import TestChatService
from askit_api.core.config import Settings, get_settings
from askit_api.core.db import get_session
from askit_api.core.errors import INVALID_REQUEST
from askit_api.core.time_zones import TimeZoneQuery, zone
from askit_api.documents.router import get_documents_service
from askit_api.documents.service import DocumentsService
from askit_api.limits.dependencies import get_now
from askit_api.usage.schemas import MonthlyQuestionsOut, UsageOut
from askit_api.usage.service import UsageService

router = APIRouter(prefix="/usage", tags=["usage"])


def get_usage_service(
    session: Annotated[AsyncSession, Depends(get_session)],
    billing: Annotated[BillingService, Depends(get_billing_service)],
    documents: Annotated[DocumentsService, Depends(get_documents_service)],
    test_chat: Annotated[TestChatService, Depends(get_test_chat_service)],
    settings: Annotated[Settings, Depends(get_settings)],
) -> UsageService:
    return UsageService(
        session,
        billing=billing,
        documents=documents,
        test_chat=test_chat,
        monthly_limit=settings.monthly_question_limit,
    )


CurrentBusiness = Annotated[Business, Depends(get_current_business)]
Service = Annotated[UsageService, Depends(get_usage_service)]
Now = Annotated[datetime, Depends(get_now)]


@router.get("", responses=DASHBOARD_ERRORS | INVALID_REQUEST)
async def get_usage(
    business: CurrentBusiness, service: Service, now: Now, time_zone: TimeZoneQuery
) -> UsageOut:
    """The plan's three limits: the period's customer questions (link and
    widget, from the counter the limit enforces), the space the documents
    take, and Test my bot's day. Also the period's customer questions by day
    in the owner's time zone (`tz`, an IANA name), by channel, language and
    result, and the test and demo questions that don't count. No LLM cost."""
    return await service.usage(business, zone(time_zone), now)


@router.get("/notice", responses=DASHBOARD_ERRORS)
async def get_usage_notice(
    business: CurrentBusiness, service: Service, now: Now
) -> MonthlyQuestionsOut:
    """The period's customer questions against the limit, and whether they
    passed 80 % (`near`) or reached it: the dashboard's notice and bell."""
    return await service.questions(business, now)
