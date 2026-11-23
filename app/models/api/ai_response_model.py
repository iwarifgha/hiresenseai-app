
from pydantic import BaseModel, Field, field_validator


def _coerce_model_list(value, string_field: str):
    """Turn a bare string entry into an object so validation can accept it."""
    if not value:
        return []
    if isinstance(value, (str, dict)):
        value = [value]
    if not isinstance(value, list):
        return value
    items = []
    for item in value:
        if isinstance(item, str):
            text = item.strip()
            if text:
                items.append({string_field: text})
        else:
            items.append(item)
    return items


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

    @field_validator("education", mode="before")
    @classmethod
    def coerce_education(cls, value):
        return _coerce_model_list(value, "qualification")

    @field_validator("certifications", mode="before")
    @classmethod
    def coerce_certifications(cls, value):
        return _coerce_model_list(value, "name")
