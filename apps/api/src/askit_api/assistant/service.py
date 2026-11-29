import logging
from uuid import UUID

from pydantic import TypeAdapter
from sqlalchemy.ext.asyncio import AsyncSession

from askit_api.assistant import repository
from askit_api.assistant.models import AssistantSettings
from askit_api.assistant.schemas import (
    AssistantIn,
    AssistantOut,
    ContactChannelOut,
    RepliesByLocaleOut,
    RepliesOut,
)
from askit_api.chat.constants import OFF_TOPIC_REFUSALS, REFUSALS, ContactKind
from askit_api.chat.helpers import ContactChannel, ReplyVoice, voiced_refusal
from askit_api.core.i18n import Locale
from askit_api.suggestions.schemas import OwnerQuestion

logger = logging.getLogger(__name__)

CONTACT_KIND: TypeAdapter[ContactKind] = TypeAdapter(ContactKind)
# Stored questions read back through the shape they were written with.
OWNER_QUESTIONS: TypeAdapter[list[OwnerQuestion]] = TypeAdapter(list[OwnerQuestion])


class AssistantService:
    """The Assistant's settings (plan, 5.6; design 2d), and the voice the fixed
    replies take from them. The session must be bound to the business (ADR
    0001)."""

    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def get(self, business_id: UUID) -> AssistantOut:
        return assistant_out(await repository.find_settings(self._session, business_id))

    async def settings(self, business_id: UUID) -> AssistantSettings | None:
        """The settings as stored, for the account's export (plan, 8.7d)."""
        return await repository.find_settings(self._session, business_id)

    async def save(self, business_id: UUID, changes: AssistantIn) -> AssistantOut:
        values: repository.SettingsValues = {
            "name": changes.name,
            "greeting_en": changes.greeting_en,
            "greeting_es": changes.greeting_es,
            "contact_kind": changes.contact.kind if changes.contact is not None else None,
            "contact_value": changes.contact.value if changes.contact is not None else None,
        }
        if "suggested_questions" in changes.model_fields_set:
            questions = changes.suggested_questions
            values["suggested_questions"] = (
                None if questions is None else [question.model_dump() for question in questions]
            )
        settings = await repository.save_settings(self._session, business_id, values)
        await self._session.commit()
        # Ids only: what the owner wrote may be personal data (rules, 16).
        logger.info("assistant_saved business_id=%s", business_id)
        return assistant_out(settings)

    async def business_name(self, business_id: UUID) -> str | None:
        settings = await repository.find_settings(self._session, business_id)
        return settings.name if settings is not None else None

    async def reply_voice(self, business_id: UUID) -> ReplyVoice:
        """For the answers (chat.answering.ReplyVoiceSource)."""
        return reply_voice_of(await repository.find_settings(self._session, business_id))

    async def owner_questions(self, business_id: UUID) -> list[OwnerQuestion] | None:
        """For the suggested questions (suggestions.service.OwnerQuestionsSource)."""
        return _owner_questions(await repository.find_settings(self._session, business_id))


def reply_voice_of(settings: AssistantSettings | None) -> ReplyVoice:
    if settings is None:
        return ReplyVoice()
    return ReplyVoice(business_name=settings.name, contact=_contact_of(settings))


def assistant_out(settings: AssistantSettings | None) -> AssistantOut:
    voice = reply_voice_of(settings)
    contact = voice.contact
    return AssistantOut(
        name=voice.business_name,
        greeting_en=settings.greeting_en if settings is not None else None,
        greeting_es=settings.greeting_es if settings is not None else None,
        contact=ContactChannelOut(kind=contact.kind, value=contact.value) if contact else None,
        suggested_questions=_owner_questions(settings),
        replies=RepliesByLocaleOut(en=_replies("en", voice), es=_replies("es", voice)),
    )


def _owner_questions(settings: AssistantSettings | None) -> list[OwnerQuestion] | None:
    if settings is None or settings.suggested_questions is None:
        return None
    return OWNER_QUESTIONS.validate_python(settings.suggested_questions)


def _contact_of(settings: AssistantSettings) -> ContactChannel | None:
    if settings.contact_kind is None or settings.contact_value is None:
        return None
    return ContactChannel(
        kind=CONTACT_KIND.validate_python(settings.contact_kind), value=settings.contact_value
    )


def _replies(locale: Locale, voice: ReplyVoice) -> RepliesOut:
    """Each refusal in its first variant, as the preview shows it."""
    return RepliesOut(
        not_documented=voiced_refusal(REFUSALS[locale][0], locale, is_off_topic=False, voice=voice),
        off_topic=voiced_refusal(
            OFF_TOPIC_REFUSALS[locale][0], locale, is_off_topic=True, voice=voice
        ),
    )
