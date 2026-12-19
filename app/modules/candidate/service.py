from sqlalchemy.orm import Session, selectinload
from sqlalchemy import desc, or_
from fastapi import HTTPException

from uuid import UUID

from app.modules.candidate.schema import Candidate
from app.modules.candidate.model import CandidateRequest


def create_candidate(
    db: Session, candidate_create_request: CandidateRequest, current_user_id: UUID
):

    candidate = Candidate(
        **candidate_create_request.model_dump(), created_by=current_user_id
    )

    db.add(candidate)
    db.commit()
    db.refresh(candidate)

    return candidate


def search_candidates(
    db: Session,
    user_id: UUID,
    skip: int = 0,
    limit: int = 20,
    query: str | None = None,
):

    limit = min(max(limit, 1), 100)
    skip = max(skip, 0)

    candidates = (
        db.query(Candidate)
        .options(selectinload(Candidate.resumes))
        .filter(Candidate.created_by == user_id)
    )

    if query:

        search_term = f"%{query}%"

        candidates = candidates.filter(
            or_(
                Candidate.full_name.ilike(search_term),
                Candidate.email.ilike(search_term),
            ),
        )

    return (
        candidates.order_by(desc(Candidate.created_at)).offset(skip).limit(limit).all()
    )


def get_candidate_by_id(db: Session, candidate_id: UUID, current_user_id: UUID):

    candidate = (
        db.query(Candidate)
        .filter(
            Candidate.id == candidate_id,
            Candidate.created_by == current_user_id,
        )
        .first()
    )

    if not candidate:

        raise HTTPException(status_code=404, detail="Candidate not found")

    return candidate
