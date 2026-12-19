import uuid

from sqlalchemy import Column, String, Text
from sqlalchemy import DateTime, ForeignKey, Uuid
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func

from app.database.database import Base


class Resume(Base):

    __tablename__ = "resumes"

    id = Column(Uuid, primary_key=True, default=uuid.uuid4)

    candidate_id = Column(Uuid, ForeignKey("candidates.id"), nullable=False)

    cloudinary_public_id = Column(String, nullable=False, unique=True)

    file_url = Column(Text, nullable=False)

    extracted_text = Column(Text)

    extraction_status = Column(String(50), default="pending")

    original_filename = Column(String(255), nullable=False)

    ai_extraction_status = Column(
        String,
        default="pending",
        nullable=False,
        server_default="pending"
    )

    uploaded_at = Column(DateTime(timezone=True), server_default=func.now())

    candidate = relationship("Candidate", back_populates="resumes")
