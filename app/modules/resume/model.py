
from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict


class ResumeResponse(BaseModel):
    id: UUID
    candidate_id: UUID
    file_url: str
    extraction_status: str
    uploaded_at: datetime
    ai_extraction_status: str
    model_config = ConfigDict(from_attributes=True)
