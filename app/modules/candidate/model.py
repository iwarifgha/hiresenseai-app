from uuid import UUID

from pydantic import BaseModel, ConfigDict
from pydantic import EmailStr, Field

from typing import Optional


class CandidateRequest(BaseModel):

    full_name: str = Field(
        min_length=2,
        max_length=255
    )

    email: Optional[EmailStr] = None

    phone: Optional[str] = None

    summary: Optional[str] = None

    years_of_experience: Optional[int] = Field(
        default=None,
        ge=0,
        le=80
    )

    skills: list[str] = Field(
        default_factory=list
    )

    education: list[dict] = Field(
        default_factory=list
    )

    certifications: list[dict] = Field(
        default_factory=list
    )


class ResumeSummary(BaseModel):
    id: UUID

    model_config = ConfigDict(from_attributes=True)


class CandidateResponse(BaseModel):

    id: UUID

    full_name: str

    email: Optional[str] = None

    phone: Optional[str] = None

    summary: Optional[str] = None

    years_of_experience: Optional[int] = None

    skills: list[str] = []

    education: list[dict] = []

    certifications: list[dict] = []

    resume: Optional[ResumeSummary] = Field(
        default=None,
        validation_alias="latest_resume",
    )

    model_config = ConfigDict(
        from_attributes=True
    )