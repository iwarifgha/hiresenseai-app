import uuid

from sqlalchemy import Column, String, Text, Uuid
from sqlalchemy import Integer, DateTime, JSON, ForeignKey
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func

from app.database.database import Base


class Candidate(Base):

    __tablename__ = "candidates"

    id = Column(Uuid, primary_key=True, default=uuid.uuid4)
    # id = Column(uuid.UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)

    full_name = Column(String(255), nullable=False)

    email = Column(String(255), index=True)

    phone = Column(String(50))

    summary = Column(Text)

    years_of_experience = Column(Integer)

    skills = Column(JSON)

    education = Column(JSON)

    certifications = Column(JSON)

    created_by = Column(
        # uuid.UUID(as_uuid=True),
        Uuid,
        ForeignKey("users.id"),
        nullable=False,
    )

    created_at = Column(DateTime(timezone=True), server_default=func.now())

    resumes = relationship(
        "Resume", back_populates="candidate", cascade="all, delete-orphan"
    )

    applications = relationship("Application", back_populates="candidate")

    @property
    def latest_resume(self):
        if not self.resumes:
            return None

        return max(
            self.resumes,
            key=lambda resume: resume.uploaded_at,
        )
