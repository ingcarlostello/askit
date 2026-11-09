"""Pure rules of the suggested questions (rules, 9): what the model reads, and
what Askit accepts from it."""

from collections.abc import Sequence
from dataclasses import dataclass

from askit_api.suggestions.constants import MAX_SUGGESTIONS, SUGGESTION_MAX_CHARS
from askit_api.suggestions.schemas import ModelSuggestions, SuggestedQuestion


@dataclass(frozen=True)
class SamplePassage:
    source_name: str
    content: str


def fit_passages(passages: Sequence[SamplePassage], max_chars: int) -> list[SamplePassage]:
    """The passages, in order, while their text fits in `max_chars`. The first
    one always goes, so a single long passage still gets its questions."""
    fitted: list[SamplePassage] = []
    used = 0
    for passage in passages:
        used += len(passage.content)
        if fitted and used > max_chars:
            break
        fitted.append(passage)
    return fitted


def build_user_message(passages: Sequence[SamplePassage]) -> str:
    """The numbered passages, each marked as data."""
    return "\n\n".join(
        f'<passage number="{number}" source="{passage.source_name}">\n{passage.content}\n</passage>'
        for number, passage in enumerate(passages, start=1)
    )


def accept_suggestions(output: ModelSuggestions, passage_count: int) -> list[SuggestedQuestion]:
    """The model's questions that Askit shows, at most four: each answered by a
    passage it was given, written in both languages, short enough for a pill
    and not a repeat of another."""
    accepted: list[SuggestedQuestion] = []
    seen: set[str] = set()
    for suggestion in output.questions:
        en, es = suggestion.en.strip(), suggestion.es.strip()
        keys = {en.casefold(), es.casefold()}
        if (
            not 1 <= suggestion.passage <= passage_count
            or not en
            or not es
            or max(len(en), len(es)) > SUGGESTION_MAX_CHARS
            or keys & seen
        ):
            continue
        seen |= keys
        accepted.append(SuggestedQuestion(en=en, es=es))
    return accepted[:MAX_SUGGESTIONS]
