from fastapi import APIRouter, Depends, Header
from sqlalchemy.orm import Session

from uuid import UUID

from app.database.database import get_db

from app.modules.job.model import JobCreateRequest, JobUpdateRequest, JobResponse

from app.modules.job import service as job_service
from app.shared_util.functions import get_current_user
from app.modules.auth.schema import User
from app.modules.application.model import ApplicationResponse

router = APIRouter(prefix="/api/v1/jobs", tags=["Jobs"])


# CREATE JOB
@router.post("/", response_model=JobResponse, status_code=201)
def create_job(
    job_data: JobCreateRequest,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):

    return job_service.create_job(db, job_data, user.id)


# GET ALL JOBS
@router.get("/", response_model=list[JobResponse])
def get_jobs(
    skip: int = 0,
    limit: int = 20,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):

    return job_service.get_all_jobs(
        db,
        current_user.id,
        skip,
        limit,
    )


# GET SINGLE JOB
@router.get("/{job_id}", response_model=JobResponse)
def get_job(
    job_id: UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return job_service.get_job_by_id(db, job_id, current_user.id)


# UPDATE JOB
@router.patch("/{job_id}", response_model=JobResponse)
def update_job(
    job_id: UUID,
    job_data: JobUpdateRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):

    return job_service.update_job(db, job_id, job_data, current_user.id)


# CLOSE JOB
@router.patch("/{job_id}/close", response_model=JobResponse)
def close_job(
    job_id: UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return job_service.close_job(db, job_id, current_user.id)


@router.post(
    "/{job_id}/candidates/{candidate_id}/match",
    response_model=ApplicationResponse,
)
def match_candidate(
    job_id: UUID,
    candidate_id: UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return job_service.match_candidate_to_job(
        job_id,
        candidate_id,
        db,
        current_user,
    )
