"""What each LLM call costs, in integer micro-USD (rules, 14): computed once,
when the answer is written, and stored with it."""

from dataclasses import dataclass
from datetime import UTC, datetime
from typing import Final, Literal

from askit_api.llm.base import LlmCompletion

# The DeepSeek models Askit knows the price of (checked 2026-11-05, plan 10.3).
type DeepSeekModel = Literal["deepseek-flash", "deepseek-v4-pro"]

TOKENS_PER_PRICE: Final = 1_000_000


@dataclass(frozen=True)
class TokenPrices:
    """Micro-USD per million tokens, at peak hours."""

    cached_input: int
    input: int
    output: int


PEAK_PRICES: Final[dict[DeepSeekModel, TokenPrices]] = {
    "deepseek-flash": TokenPrices(cached_input=6_000, input=300_000, output=1_200_000),
    "deepseek-v4-pro": TokenPrices(cached_input=44_000, input=1_320_000, output=3_960_000),
}
# DeepSeek's peak hours, Monday to Friday; any other time costs half. Chinese
# public holidays are off-peak too, but aren't tracked: an answer on one counts
# at the peak price, never below what it cost.
PEAK_HOURS_UTC: Final = ((1, 4), (6, 10))
OFF_PEAK_DIVISOR: Final = 2


def is_peak(at: datetime) -> bool:
    utc = at.astimezone(UTC)
    return utc.weekday() < 5 and any(start <= utc.hour < end for start, end in PEAK_HOURS_UTC)


def call_cost_micro_usd(completion: LlmCompletion, prices: TokenPrices, at: datetime) -> int:
    """The cost of one call made at `at`, rounded up to the next micro-USD."""
    uncached_input = completion.input_tokens - completion.cached_input_tokens
    scaled = (
        uncached_input * prices.input
        + completion.cached_input_tokens * prices.cached_input
        + completion.output_tokens * prices.output
    )
    divisor = TOKENS_PER_PRICE * (1 if is_peak(at) else OFF_PEAK_DIVISOR)
    return -(-scaled // divisor)
