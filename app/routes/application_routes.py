from uuid import UUID

from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
    Query,
)
from sqlalchemy.orm import Session

from app.database import get_db
from app.util.functions import get_current_user

from app.models.database import User, Job, Candidate, Application
 

from app.models.api.application_response import (
    ApplicationListItem,
    ApplicationResponse,
    ApplicationReviewUpdate,
)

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
    # 1. Verify job ownership.
    job = db.query(Job).filter(
        Job.id == job_id,
        Job.created_by == current_user.id,
    ).first()

    if not job:
        raise HTTPException(
            status_code=404,
            detail="Job not found.",
        )

    # 2. Build the application query.
    query = (
        db.query(Application)
        .join(Candidate, Application.candidate_id == Candidate.id)
        .filter(Application.job_id == job_id)
    )

    # 3. Apply review status filter.
    if review_status:
        allowed_statuses = {
            "pending",
            "reviewing",
            "shortlisted",
            "rejected",
            "hired",
        }

        if review_status not in allowed_statuses:
            raise HTTPException(
                status_code=400,
                detail="Invalid review status.",
            )

        query = query.filter(
            Application.review_status == review_status
        )

    # 4. Apply minimum match score.
    if min_score is not None:
        query = query.filter(
            Application.match_score >= min_score
        )

    # 5. Search candidate name or email.
    if search_query:
        search_term = f"%{search_query}%"

        query = query.filter(
            Candidate.full_name.ilike(search_term)
            | Candidate.email.ilike(search_term)
        )

    # 6. Return paginated results.
    return (
        query
        .order_by(Application.match_score.desc())
        .offset(skip)
        .limit(limit)
        .all()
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
    application = (
        db.query(Application)
        .join(Job, Application.job_id == Job.id)
        .join(Candidate, Application.candidate_id == Candidate.id)
        .filter(
            Application.id == application_id,
            Job.created_by == current_user.id,
            Candidate.created_by == current_user.id,
        )
        .first()
    )

    if not application:
        raise HTTPException(
            status_code=404,
            detail="Application not found.",
        )

    return application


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
    application = (
        db.query(Application)
        .join(Job, Application.job_id == Job.id)
        .filter(
            Application.id == application_id,
            Job.created_by == current_user.id,
        )
        .first()
    )

    if not application:
        raise HTTPException(
            status_code=404,
            detail="Application not found.",
        )

    application.review_status = review_data.review_status

    db.commit()
    db.refresh(application)

    return application