from pydantic import BaseModel

from askit_api.core.i18n import Locale


class SuggestedQuestionsOut(BaseModel):
    """Questions the business's documents answer, for a customer to ask with a
    click (design 2b), in the language asked for. Empty without ready
    documents, or when none could be written."""

    questions: list[str]


class SuggestedQuestion(BaseModel):
    """One suggestion in both languages, as stored (rules, 12)."""

    en: str
    es: str

    def text(self, locale: Locale) -> str:
        return self.en if locale == "en" else self.es


class GeneratedQuestionsOut(BaseModel):
    """Askit's own suggestions in both languages, for the Assistant's editor
    (design 2d). Empty without ready documents, or when none could be written."""

    questions: list[SuggestedQuestion]


class OwnerQuestion(BaseModel):
    """One of the questions the owner wrote, which replace Askit's (8.1c): in
    English, Spanish or both."""

    en: str | None
    es: str | None

    def text(self, locale: Locale) -> str:
        """In `locale`, or in the other language when it has none (plan, 5.6)."""
        own, other = (self.en, self.es) if locale == "en" else (self.es, self.en)
        return own or other or ""


class ModelSuggestion(BaseModel):
    # The number of the passage that answers it, from 1.
    passage: int
    en: str
    es: str


class ModelSuggestions(BaseModel):
    """What prompt suggested_questions.v1 asks the model to write, validated
    (rules, 7 and 17). An empty list is a valid reply: the passages answer
    nothing a customer would ask."""

    questions: list[ModelSuggestion]
