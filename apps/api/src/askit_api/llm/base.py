from dataclasses import dataclass
from typing import Protocol


class LlmError(Exception):
    """The provider failed after its own retries, or answered something that
    isn't a completion. The message names a status or a reason, never the
    prompt or the answer (rules, 16)."""


@dataclass(frozen=True)
class LlmCompletion:
    """The model's reply, with what each question records about the call
    (rules, 17): model, tokens and latency."""

    # The JSON the model wrote. It can be blank or invalid: the caller
    # validates it (rules, 7 and 17).
    content: str
    # The model that answered, as the provider names it.
    model: str
    # "stop" when the model finished, "length" when max_tokens cut it off.
    finish_reason: str
    input_tokens: int
    # Part of the input the provider served from its cache, billed lower.
    cached_input_tokens: int
    output_tokens: int
    # The whole call, retries included.
    latency_ms: int


class LlmProvider(Protocol):
    """Writes the answers (rules, 2 and 17). The rest of the code depends on
    this protocol, never on a provider's API."""

    @property
    def model(self) -> str: ...

    async def complete_json(self, *, system: str, user: str, max_tokens: int) -> LlmCompletion:
        """One reply in JSON mode: the prompts must ask for JSON and show its
        shape. Raises LlmError."""
        ...
