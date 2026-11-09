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
