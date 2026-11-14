from datetime import date
from uuid import UUID

from sqlalchemy import CheckConstraint, Date, ForeignKey, Integer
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
