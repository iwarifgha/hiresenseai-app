from fastapi import APIRouter, Depends, Header, HTTPException
from sqlalchemy.orm import Session

from uuid import UUID

from app.database import get_db

from app.models.api.job_model import (
    JobCreateRequest,
    JobUpdateRequest,
    JobResponse
)

from app.services import job_service


router = APIRouter(
    prefix="/api/v1/jobs",
    tags=["Jobs"]
)


# CREATE JOB
@router.post(
    "/",
    response_model=JobResponse,
    status_code=201
)
def create_job(
    job_data: JobCreateRequest,
    user_id: UUID = Header(alias="X-User-ID"),
    db: Session = Depends(get_db)
):

    return job_service.create_job(
        db,
        job_data,
        user_id
    )


# GET ALL JOBS
@router.get(
    "/",
    response_model=list[JobResponse]
)
def get_jobs(
    skip: int = 0,
    limit: int = 20,
    db: Session = Depends(get_db)
):

    return job_service.get_all_jobs(
        db,
        skip,
        limit
    )


# GET SINGLE JOB
@router.get(
    "/{job_id}",
    response_model=JobResponse
)
def get_job(
    job_id: UUID,
    db: Session = Depends(get_db)
):

    return job_service.get_job_by_id(
        db,
        job_id
    )


# UPDATE JOB
@router.patch(
    "/{job_id}",
    response_model=JobResponse
)
def update_job(
    job_id: UUID,
    job_data: JobUpdateRequest,
    db: Session = Depends(get_db)
):

    return job_service.update_job(
        db,
        job_id,
        job_data
    )


# CLOSE JOB
@router.patch(
    "/{job_id}/close",
    response_model=JobResponse
)
def close_job(
    job_id: UUID,
    db: Session = Depends(get_db)
):

    return job_service.close_job(
        db,
        job_id
    )