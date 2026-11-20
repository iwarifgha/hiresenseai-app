
from pydantic import BaseModel, Field


class EducationItem(BaseModel):
    institution: str | None = None
    qualification: str | None = None
    field_of_study: str | None = None
    start_year: int | None = None
    end_year: int | None = None


class CertificationItem(BaseModel):
    name: str
    issuer: str | None = None
    year: int | None = None


class CVExtractionResult(BaseModel):
    full_name: str | None = None
    email: str | None = None
    phone: str | None = None

    professional_summary: str | None = None

    years_of_experience: int | None = Field(
        default=None,
        ge=0,
        le=80,
    )

    skills: list[str] = Field(default_factory=list)

    education: list[EducationItem] = Field(
        default_factory=list
    )

    certifications: list[CertificationItem] = Field(
        default_factory=list
    )
