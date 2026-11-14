from datetime import datetime
from uuid import UUID

from pydantic import BaseModel


class BusinessOut(BaseModel):
    id: UUID
    created_at: datetime
    # The name the owner wrote in the Assistant; null until then.
    name: str | None
