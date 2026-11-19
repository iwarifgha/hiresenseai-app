from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import or_
from uuid import UUID

from app.database import get_db

from app.models.database import Candidate

from app.models.api.candidate_model import CandidateRequest, CandidateResponse
 


router = APIRouter(
    prefix="/api/v1/candidates",
    tags=["Candidates"]
)


# CREATE CANDIDATE
@router.post(
    "/",
    response_model=CandidateResponse,
    status_code=201
)
def create_candidate(
    candidate_data: CandidateRequest,
    db: Session = Depends(get_db)
):

    candidate = Candidate(
        **candidate_data.model_dump()
    )

    db.add(candidate)

    db.commit()

    db.refresh(candidate)

    return candidate


# GET ALL CANDIDATES
@router.get(
    "/",
    response_model=list[CandidateResponse]
)
def get_candidates(
    skip: int = 0,
    limit: int = 20,
    q: str | None = None,
    db: Session = Depends(get_db)
):

    limit = min(max(limit, 1), 100)
    skip = max(skip, 0)

    query = db.query(Candidate)

    if q:

        search_term = f"%{q}%"

        query = query.filter(
            or_(
                Candidate.full_name.ilike(search_term),
                Candidate.email.ilike(search_term)
            )
        )

    candidates = (
        query
        .order_by(Candidate.created_at.desc())
        .offset(skip)
        .limit(limit)
        .all()
    )

    return candidates


# GET SINGLE CANDIDATE
@router.get(
    "/{candidate_id}",
    response_model=CandidateResponse
)
def get_candidate(
    candidate_id: UUID,
    db: Session = Depends(get_db)
):

    candidate = db.query(Candidate).filter(
        Candidate.id == candidate_id
    ).first()

    if not candidate:

        raise HTTPException(
            status_code=404,
            detail="Candidate not found"
        )

    return candidate