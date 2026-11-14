"""What the owner writes in the Assistant, and what the dashboard gets back.

Every check of a field raises on that field, never on a part of it, so a 422
names `name`, `greeting_en`, `greeting_es` or `contact` (core.errors), and
never the rejected text."""

from typing import Annotated, Self

from pydantic import AfterValidator, BaseModel, ConfigDict, model_validator

from askit_api.assistant.constants import (
    CONTACT_VALUE_MAX_CHARS,
    GREETING_MAX_CHARS,
    NAME_MAX_CHARS,
)
from askit_api.assistant.helpers import is_contact_value, owner_text
from askit_api.chat.constants import ContactKind


def _name(value: str | None) -> str | None:
    return None if value is None else owner_text(value, max_chars=NAME_MAX_CHARS)


def _greeting(value: str | None) -> str | None:
    if value is None:
        return None
    return owner_text(value, max_chars=GREETING_MAX_CHARS, allows_line_breaks=True)


# One line, the same in both languages.
type BusinessName = Annotated[str | None, AfterValidator(_name)]
# The chat's first message in one language; it may have line breaks.
type Greeting = Annotated[str | None, AfterValidator(_greeting)]


class ContactChannelIn(BaseModel):
    model_config = ConfigDict(extra="forbid")

    kind: ContactKind
    # A number with "+" and its country code, an email address, or a web
    # address starting with http:// or https://.
    value: str

    @model_validator(mode="after")
    def check_value(self) -> Self:
        value = owner_text(self.value, max_chars=CONTACT_VALUE_MAX_CHARS)
        if value is None:
            raise ValueError("no value")
        if not is_contact_value(self.kind, value):
            raise ValueError(f"not a {self.kind} value")
        self.value = value
        return self


class AssistantIn(BaseModel):
    """Everything the Assistant's form saves at once (design 2d). A blank text
    is stored as null."""

    model_config = ConfigDict(extra="forbid")

    name: BusinessName
    greeting_en: Greeting
    greeting_es: Greeting
    # Null: no channel, and a refusal only says the answer isn't there.
    contact: ContactChannelIn | None


class ContactChannelOut(BaseModel):
    kind: ContactKind
    value: str


class RepliesOut(BaseModel):
    """What a customer gets when the assistant can't answer, with the
    business's name and channel as saved: the preview shows them (design 2d)."""

    # On topic, but not in the documents: it ends with the channel, if any.
    not_documented: str
    # Nothing to do with the business: it names the business, never the channel.
    off_topic: str


class RepliesByLocaleOut(BaseModel):
    en: RepliesOut
    es: RepliesOut


class AssistantOut(BaseModel):
    """The Assistant's settings (plan, 5.6). Null where the owner wrote nothing:
    the replies then say "this business", and the chat greets with Askit's
    greeting."""

    name: str | None
    greeting_en: str | None
    greeting_es: str | None
    contact: ContactChannelOut | None
    replies: RepliesByLocaleOut
