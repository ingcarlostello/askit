from datetime import datetime
from uuid import UUID

from pydantic import BaseModel


class BusinessOut(BaseModel):
    id: UUID
    created_at: datetime
