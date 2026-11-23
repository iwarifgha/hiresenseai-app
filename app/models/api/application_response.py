
from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict


class ApplicationResponse(BaseModel):
    id: UUID
    candidate_id: UUID
    job_id: UUID
    match_score: float
    matching_skills: list
    missing_requirements: list
    ai_analysis: dict
    review_status: str
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)
