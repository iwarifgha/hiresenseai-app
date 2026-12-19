from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from uuid import UUID

from app.database.database import get_db

from app.modules.candidate.model import CandidateRequest, CandidateResponse

from app.modules.candidate import service as candidate_service
from app.shared_util.functions import get_current_user
from app.modules.auth.schema import User

router = APIRouter(prefix="/api/v1/candidates", tags=["Candidates"])


# CREATE CANDIDATE
@router.post("/", response_model=CandidateResponse, status_code=201)
def create_candidate(
    candidate_data: CandidateRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return candidate_service.create_candidate(db, candidate_data, current_user.id)


# GET ALL CANDIDATES
@router.get("/", response_model=list[CandidateResponse])
def get_candidates(
    skip: int = 0,
    limit: int = 20,
    q: str | None = None,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):

    return candidate_service.search_candidates(
        db,
        user.id,
        skip,
        limit,
        q,
    )


# GET SINGLE CANDIDATE
@router.get("/{candidate_id}", response_model=CandidateResponse)
def get_candidate(
    candidate_id: UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):

    return candidate_service.get_candidate_by_id(db, candidate_id, current_user.id)
