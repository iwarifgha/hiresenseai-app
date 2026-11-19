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
    user_id: UUID,
    
    
):

    # # Verify that the user exists
    # user = db.query(User).filter(
    #     User.id == user_id
    # ).first()

    # if not user:
    #     raise HTTPException(
    #         status_code=404,
    #         detail="User not found"
    #     )

    # Create job object
    job = Job(
        **job_data.model_dump(),
        created_by=user_id
    )
    db.add(job)
    db.commit()
    db.refresh(job)

    return job


 

def get_all_jobs(
    db: Session,
    user_id: UUID,
    skip: int = 0,
    limit: int = 20,
):
    limit = max(1, min(limit, 100))
    skip = max(0, skip)

    return (
        db.query(Job)
        .filter(Job.created_by == user_id)
        .order_by(Job.created_at.desc())
        .offset(skip)
        .limit(limit)
        .all()
    )




 


def get_job_by_id(
    db: Session,
    job_id: UUID,
    user_id: UUID,
):
    job = (
        db.query(Job)
        .filter(
            Job.id == job_id,
            Job.created_by == user_id,
        )
        .first()
    )

    if job is None:
        raise HTTPException(status_code=404, detail="Job not found")

    return job



def update_job(
    db: Session,
    job_id: UUID,
    job_data: JobUpdateRequest,
    user_id: UUID,
):
    job = get_job_by_id(db, job_id, user_id)

    updates = job_data.model_dump(exclude_unset=True)

    for field, value in updates.items():
        setattr(job, field, value)

    db.commit()
    db.refresh(job)

    return job


def close_job(
    db: Session,
    job_id: UUID,
    user_id: UUID,
):
    job = get_job_by_id(db, job_id, user_id)

    job.status = "closed"

    db.commit()
    db.refresh(job)

    return job