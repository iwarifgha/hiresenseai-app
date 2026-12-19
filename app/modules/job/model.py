from pydantic import BaseModel, ConfigDict, Field
from typing import Optional
from uuid import UUID
from datetime import datetime


class JobCreateRequest(BaseModel):

    title: str = Field(
        min_length=3,
        max_length=255
    )

    description: str = Field(
        min_length=20
    )

    requirements: dict = Field(
        default_factory=dict
    )

    status: str = "open"


class JobUpdateRequest(BaseModel):

    title: Optional[str] = None

    description: Optional[str] = None

    requirements: Optional[dict] = None

    status: Optional[str] = None


class JobResponse(BaseModel):

    id: UUID

    title: str

    description: str

    requirements: Optional[dict]

    status: str

    created_by: UUID

    created_at: datetime

    model_config = ConfigDict(
        from_attributes=True
    )