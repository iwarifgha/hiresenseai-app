from sqlalchemy.orm import Session
from sqlalchemy import desc
from fastapi import HTTPException

from uuid import UUID

from app.models.database import Job
from app.models.database import User

from app.models.api.job_model import JobCreateRequest, JobUpdateRequest


def create_job(
    db: Session,
    job_data: JobCreateRequest,
    user_id: UUID
):

    # Verify that the user exists
    user = db.query(User).filter(
        User.id == user_id
    ).first()

    if not user:
        raise HTTPException(
            status_code=404,
            detail="User not found"
        )

    # Create job object
    job = Job(
        **job_data.model_dump(),
        created_by=user.id
    )

    db.add(job)

    db.commit()

    db.refresh(job)

    return job


def get_all_jobs(
    db: Session,
    skip: int = 0,
    limit: int = 20
):

    limit = min(max(limit, 1), 100)
    skip = max(skip, 0)

    return (
        db.query(Job)
        .order_by(desc(Job.created_at))
        .offset(skip)
        .limit(limit)
        .all()
    )


def get_job_by_id(
    db: Session,
    job_id: UUID
):

    job = db.query(Job).filter(
        Job.id == job_id
    ).first()

    if not job:

        raise HTTPException(
            status_code=404,
            detail="Job not found"
        )

    return job


def update_job(
    db: Session,
    job_id: UUID,
    job_data: JobUpdateRequest
):

    job = get_job_by_id(db, job_id)

    update_data = job_data.model_dump(
        exclude_unset=True
    )

    for key, value in update_data.items():

        setattr(job, key, value)

    db.commit()

    db.refresh(job)

    return job


def close_job(
    db: Session,
    job_id: UUID
):

    job = get_job_by_id(db, job_id)

    job.status = "closed"

    db.commit()

    db.refresh(job)

    return job