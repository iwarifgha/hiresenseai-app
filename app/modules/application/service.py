from uuid import UUID

from fastapi import HTTPException
from sqlalchemy.orm import Session, selectinload

from app.modules.application.model import ApplicationReviewUpdate
from app.modules.application.schema import Application
from app.modules.candidate.schema import Candidate
from app.modules.job.schema import Job


def get_job_applications(
    db: Session,
    job_id: UUID,
    user_id: UUID,
    skip: int = 0,
    limit: int = 20,
    review_status: str | None = None,
    min_score: float | None = None,
    search_query: str | None = None,
):
    # Verify job ownership.
    job = (
        db.query(Job)
        .filter(
            Job.id == job_id,
            Job.created_by == user_id,
        )
        .first()
    )

    if not job:
        raise HTTPException(status_code=404, detail="Job not found.")

    # Build the application query.
    query = (
        db.query(Application)
        .join(Candidate, Application.candidate_id == Candidate.id)
        .filter(Application.job_id == job_id)
    )

    # Apply review status filter.
    if review_status:
        allowed_statuses = {
            "pending",
            "reviewing",
            "shortlisted",
            "rejected",
            "hired",
        }

        if review_status not in allowed_statuses:
            raise HTTPException(status_code=400, detail="Invalid review status.")

        query = query.filter(Application.review_status == review_status)

    # Apply minimum match score.
    if min_score is not None:
        query = query.filter(Application.match_score >= min_score)

    # Search candidate name or email.
    if search_query:
        search_term = f"%{search_query}%"
        query = query.filter(
            Candidate.full_name.ilike(search_term) | Candidate.email.ilike(search_term)
        )

    # Return paginated results.
    return (
        query.order_by(Application.match_score.desc())
        .offset(max(skip, 0))
        .limit(min(max(limit, 1), 100))
        .all()
    )


def get_application(db: Session, application_id: UUID, user_id: UUID):
    application = (
        db.query(Application)
        .join(Job, Application.job_id == Job.id)
        .join(Candidate, Application.candidate_id == Candidate.id)
        .filter(
            Application.id == application_id,
            Job.created_by == user_id,
            Candidate.created_by == user_id,
        )
        .first()
    )

    if not application:
        raise HTTPException(status_code=404, detail="Application not found.")

    return application


def update_application_review(
    db: Session,
    application_id: UUID,
    review_data: ApplicationReviewUpdate,
    user_id: UUID,
):
    application = (
        db.query(Application)
        .join(Job, Application.job_id == Job.id)
        .filter(
            Application.id == application_id,
            Job.created_by == user_id,
        )
        .first()
    )

    if not application:
        raise HTTPException(status_code=404, detail="Application not found.")

    application.review_status = review_data.review_status

    db.commit()
    db.refresh(application)

    return application
