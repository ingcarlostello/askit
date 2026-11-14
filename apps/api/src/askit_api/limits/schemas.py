from datetime import datetime

from pydantic import BaseModel


class DailyQuotaOut(BaseModel):
    """The questions left today, for the demo's account or Test my bot's
    business (plan, 10.3)."""

    questions_per_day: int
    questions_left: int
    # The next 00:00 UTC, when the count starts again (rules, 14).
    resets_at: datetime
