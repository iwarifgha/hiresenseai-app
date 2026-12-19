import uuid

from sqlalchemy import Column, String, Text
from sqlalchemy import DateTime, ForeignKey, JSON, Uuid
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func

from app.database.database import Base


class Job(Base):

    __tablename__ = "jobs"

    id = Column(
        Uuid,
        primary_key=True,
        default=uuid.uuid4
    )

    title = Column(String(255), nullable=False)

    description = Column(Text, nullable=False)

    requirements = Column(JSON, nullable=True)

    status = Column(
        String(50),
        default="open"
    )

    created_by = Column(
        Uuid,
        ForeignKey("users.id"),
        nullable=False
    )

    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now()
    )

    creator = relationship(
        "User",
        back_populates="jobs"
    )

    applications = relationship(
        "Application",
        back_populates="job"
    )