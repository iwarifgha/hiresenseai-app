
from pydantic import BaseModel, Field


class MatchResponse(BaseModel):
    match_score: float = Field(ge=0, le=100)

    matching_skills: list[str] = Field(
        default_factory=list
    )

    missing_requirements: list[str] = Field(
        default_factory=list
    )

    experience_analysis: str

    education_analysis: str

    strengths: list[str] = Field(
        default_factory=list
    )

    concerns: list[str] = Field(
        default_factory=list
    )

    ai_analysis: str
