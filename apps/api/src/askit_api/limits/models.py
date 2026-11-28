from datetime import date, datetime
from uuid import UUID

from sqlalchemy import CheckConstraint, Date, DateTime, ForeignKey, Integer
from sqlalchemy.orm import Mapped, mapped_column

from askit_api.core.db import Base


class TestQuestionCount(Base):
    """How many questions a business asked Test my bot on one UTC day (plan,
    10.3). Counted from 8.1d; created with the Assistant's migration (0009).

    Row-Level Security: the app role only sees and writes the rows of the
    business bound to the transaction (core.db.bind_business).
    """

    # A model, not a test class for pytest.
    __test__ = False

    __tablename__ = "test_question_counts"
    __table_args__ = (CheckConstraint("questions >= 0", name="questions_not_negative"),)

    business_id: Mapped[UUID] = mapped_column(
        ForeignKey("businesses.id", ondelete="CASCADE"), primary_key=True
    )
    day: Mapped[date] = mapped_column(Date, primary_key=True)
    questions: Mapped[int] = mapped_column(Integer)


class MonthlyQuestionCount(Base):
    """How many questions a business's customers asked in one period (plan,
    10.3): the calendar month in UTC until 8.4 brings Polar's billing cycle.
    Created with the link's migration (0010); counted from 8.2c.

    Row-Level Security as for TestQuestionCount.
    """

    __tablename__ = "monthly_question_counts"
    __table_args__ = (
        CheckConstraint("questions >= 0", name="questions_not_negative"),
        CheckConstraint("period_end > period_start", name="period_forward"),
    )

    business_id: Mapped[UUID] = mapped_column(
        ForeignKey("businesses.id", ondelete="CASCADE"), primary_key=True
    )
    period_start: Mapped[datetime] = mapped_column(DateTime(timezone=True), primary_key=True)
    period_end: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    questions: Mapped[int] = mapped_column(Integer)
    # When the period's 80 % and 100 % warnings were claimed (plan, 8.6b): each
    # email goes at most once a period. Empty until then (migration 0014).
    limit_80_notified_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    limit_100_notified_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
