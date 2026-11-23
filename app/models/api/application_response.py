
from datetime import datetime
from typing import Literal, Optional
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

ReviewStatus = Literal[
    "pending",
    "reviewing",
    "shortlisted",
    "rejected",
    "hired",
]


class CandidateSummary(BaseModel):
    id: UUID
    full_name: str
    email: Optional[str] = None
    phone: Optional[str] = None
    years_of_experience: Optional[int] = None
    skills: list[str] = []

    model_config = ConfigDict(from_attributes=True)


class ApplicationListItem(ApplicationResponse):
    candidate: CandidateSummary


class ApplicationReviewUpdate(BaseModel):
    review_status: ReviewStatus
