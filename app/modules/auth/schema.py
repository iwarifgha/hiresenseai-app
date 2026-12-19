import uuid

from sqlalchemy import Column, String, DateTime
from sqlalchemy import Uuid
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func

from app.database.database import Base


class User(Base):

    __tablename__ = "users"

    id = Column(
        Uuid,
        primary_key=True,
        default=uuid.uuid4
    )

    full_name = Column(String(255), nullable=False)

    email = Column(
        String(255),
        unique=True,
        nullable=False,
        index=True
    )

    password_hash = Column(String(255), nullable=False)

    role = Column(
        String(50),
        nullable=False,
        default="recruiter"
    )

    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now()
    )

    jobs = relationship(
        "Job",
        back_populates="creator"
    )