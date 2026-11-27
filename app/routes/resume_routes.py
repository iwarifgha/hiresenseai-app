from fastapi import (
    APIRouter,
    Depends,
    Header,
    File,
    HTTPException,
    UploadFile,
    status,
)
from sqlalchemy.orm import Session

from uuid import UUID

from app.database import get_db

from app.models.api.resume_model import ResumeResponse

from app.services import resume_service

from app.util.functions import get_current_user
from app.models.database.user_model import User

router = APIRouter(prefix="/api/v1/resumes", tags=["Resumes"])


# upload resume file. remember resumes are tied to candidates and created by a recruiter
@router.post(
    "/{candidate_id}/upload",
    response_model=ResumeResponse,
    status_code=status.HTTP_201_CREATED,
)
def upload_resume(
    candidate_id: UUID,
    file: UploadFile = File(...),
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
   return resume_service.upload_candidate_resume(
        candidate_id,
        file,
        db,
        user
    )

@router.get("/{resume_id}/access")
def get_resume_access(
    resume_id: UUID,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return resume_service.get_resume_access_url(
        resume_id=resume_id,
        db=db,
        current_user=user,
    )
