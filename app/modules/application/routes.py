from uuid import UUID

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.database.database import get_db
from app.modules.application.model import (
    ApplicationListItem,
    ApplicationResponse,
    ApplicationReviewUpdate,
)
from app.modules.auth.schema import User
from app.modules.application import service as application_service
from app.shared_util.functions import get_current_user

router = APIRouter(
    prefix="/api/v1/applications",
    tags=["Applications"],
)


# GET APPLICATIONS FOR A JOB
@router.get(
    "/{job_id}/jobs",
    response_model=list[ApplicationListItem],
)
def get_job_applications(
    job_id: UUID,
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=20, ge=1, le=100),
    review_status: str | None = None,
    min_score: float | None = Query(default=None, ge=0, le=100),
    search_query: str | None = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return application_service.get_job_applications(
        db=db,
        job_id=job_id,
        user_id=current_user.id,
        skip=skip,
        limit=limit,
        review_status=review_status,
        min_score=min_score,
        search_query=search_query,
    )


# GET ONE APPLICATION
@router.get(
    "/{application_id}",
    response_model=ApplicationListItem,
)
def get_application(
    application_id: UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return application_service.get_application(
        db=db,
        application_id=application_id,
        user_id=current_user.id,
    )


# UPDATE APPLICATION REVIEW STATUS
@router.patch(
    "/{application_id}/review",
    response_model=ApplicationResponse,
)
def update_application_review(
    application_id: UUID,
    review_data: ApplicationReviewUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return application_service.update_application_review(
        db=db,
        application_id=application_id,
        review_data=review_data,
        user_id=current_user.id,
    )
