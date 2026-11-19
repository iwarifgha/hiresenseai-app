import uuid

from sqlalchemy import Column, String, Float
from sqlalchemy import DateTime, ForeignKey, JSON, Uuid
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func

from app.database import Base


class Application(Base):

    __tablename__ = "applications"

    id = Column(
        Uuid,
        primary_key=True,
        default=uuid.uuid4
    )

    candidate_id = Column(
        Uuid,
        ForeignKey("candidates.id"),
        nullable=False
    )

    job_id = Column(
        Uuid,
        ForeignKey("jobs.id"),
        nullable=False
    )

    match_score = Column(Float)

    matching_skills = Column(JSON)

    missing_requirements = Column(JSON)

    ai_analysis = Column(JSON)

    review_status = Column(
        String(50),
        default="pending"
    )

    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now()
    )

    candidate = relationship(
        "Candidate",
        back_populates="applications"
    )

    job = relationship(
        "Job",
        back_populates="applications"
    )