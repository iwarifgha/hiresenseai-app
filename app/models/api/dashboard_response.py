from datetime import datetime
from uuid import UUID

from pydantic import BaseModel


class DashboardStats(BaseModel):
    total_jobs: int
    open_jobs: int
    closed_jobs: int

    total_candidates: int

    total_applications: int
    pending_applications: int
    reviewing_applications: int
    shortlisted_applications: int
    rejected_applications: int
    hired_applications: int

    average_match_score: float


class RecentApplication(BaseModel):
    id: UUID
    job_id: UUID
    job_title: str

    candidate_id: UUID
    candidate_name: str
    candidate_email: str | None = None

    match_score: float
    review_status: str
    created_at: datetime


class DashboardResponse(BaseModel):
    stats: DashboardStats
    recent_applications: list[RecentApplication]