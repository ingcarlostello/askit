from datetime import date

from sqlalchemy import CheckConstraint, Date, Integer, String
from sqlalchemy.orm import Mapped, mapped_column

from askit_api.businesses.constants import OWNER_USER_ID_MAX_LENGTH
from askit_api.core.db import Base


class DemoQuestionCount(Base):
    """How many questions an account asked the demo on one UTC day.

    No business_id, so no Row-Level Security: only the demo service reaches
    this table (rules, 16). The account is its Clerk user id, never a name or
    an email.
    """

    __tablename__ = "demo_question_counts"
    __table_args__ = (CheckConstraint("questions >= 0", name="questions_not_negative"),)

    user_id: Mapped[str] = mapped_column(String(OWNER_USER_ID_MAX_LENGTH), primary_key=True)
    day: Mapped[date] = mapped_column(Date, primary_key=True)
    questions: Mapped[int] = mapped_column(Integer)
