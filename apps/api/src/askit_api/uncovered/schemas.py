from datetime import datetime
from typing import Annotated, Self
from uuid import UUID

from pydantic import BaseModel, ConfigDict, StringConstraints, model_validator

from askit_api.chat.constants import QUESTION_MAX_CHARS
from askit_api.conversations.schemas import RefusalKind
from askit_api.core.i18n import Locale
from askit_api.documents.schemas import DocumentErrorCode, DocumentStatus
from askit_api.uncovered.constants import (
    FAQ_ANSWER_MAX_CHARS,
    GroupStatus,
    OwnerAction,
    ResolvedBy,
    UncoveredChannel,
)


class AnswerRequest(BaseModel):
    """The owner's answer in "Answer it", saved as an FAQ (plan, 8.5b2)."""

    model_config = ConfigDict(extra="forbid")

    # The question as the owner left it, on one line: the FAQ's name and its
    # heading.
    question: Annotated[
        str,
        StringConstraints(
            strip_whitespace=True,
            min_length=1,
            max_length=QUESTION_MAX_CHARS,
            pattern=r"^[^\x00-\x1f\x7f]+$",
        ),
    ]
    answer: Annotated[
        str,
        StringConstraints(strip_whitespace=True, min_length=1, max_length=FAQ_ANSWER_MAX_CHARS),
    ]


class StateRequest(BaseModel):
    """What the owner does with a group besides answering it."""

    model_config = ConfigDict(extra="forbid")

    action: OwnerAction
    # Only to move it: the list it goes to.
    kind: RefusalKind | None = None

    @model_validator(mode="after")
    def _kind_only_to_move(self) -> Self:
        if (self.action == "move") != (self.kind is not None):
            raise ValueError("a list goes with move, and only with it")
        return self


class OpenCountsOut(BaseModel):
    """Each list's open groups, whatever the period: the tabs' counts."""

    not_documented: int
    off_topic: int


class GroupSummaryOut(BaseModel):
    """A row of the list, counted over the list's period."""

    id: UUID
    # The group's first question, which names it, and its language.
    question: str
    question_language: Locale
    # Its questions: how many, the last one's time, and where and in which
    # languages they came.
    times: int
    last_asked_at: datetime
    channels: list[UncoveredChannel]
    languages: list[Locale]
    # How it was last resolved; on an open group, it was asked again since.
    resolved_by: ResolvedBy | None
    is_asked_again: bool
    # Every question of the group was refused by the threshold, so the
    # assistant didn't read it.
    is_threshold_only: bool
    hits_since_resolved: int
    # When it was last dismissed, resolved or reopened.
    status_changed_at: datetime


class GroupListOut(BaseModel):
    # The business has a group, in any list, status or time: with none, the
    # section shows its first use.
    has_groups: bool
    open_counts: OpenCountsOut
    # The period's most asked first, then the most recently asked.
    groups: list[GroupSummaryOut]
    # More groups matched than the list holds.
    has_more: bool


class HourCountOut(BaseModel):
    # The hour's start, in UTC.
    hour: datetime
    count: int


class HourCountsOut(BaseModel):
    """A list's questions per hour, oldest first, for the map; the web adds
    them into the owner's local days. Hours with none are left out."""

    hours: list[HourCountOut]


class FaqOut(BaseModel):
    """The FAQ that "Answer it" saved, as Documents shows it."""

    id: UUID
    file_name: str
    status: DocumentStatus
    error_code: DocumentErrorCode | None
    chunk_count: int


class WordingOut(BaseModel):
    """One of the group's questions, as it was asked."""

    message_id: UUID
    conversation_id: UUID
    question: str
    channel: UncoveredChannel
    language: Locale
    asked_at: datetime


class GroupOut(GroupSummaryOut):
    """A group's detail: the whole group, whatever the list's period."""

    # The list it's in: the owner's choice, else the one its refusals gave.
    kind: RefusalKind
    status: GroupStatus
    # None until "Answer it" saves one, and once the owner deletes it.
    faq: FaqOut | None
    # The most recent first, up to WORDINGS_MAX of them.
    wordings: list[WordingOut]
