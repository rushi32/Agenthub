from typing import Any

from pydantic import BaseModel, Field, HttpUrl, field_validator


class AgentCard(BaseModel):
    name: str = Field(..., min_length=1, max_length=120, examples=["resume.agent"])
    description: str = Field("Registered AI agent", max_length=1000)
    endpoint: HttpUrl
    skills: list[str] = Field(..., min_length=1, examples=[["resume"]])

    @field_validator("name")
    @classmethod
    def normalize_name(cls, value: str) -> str:
        value = value.strip().lower()
        if not value:
            raise ValueError("name cannot be empty")
        return value

    @field_validator("skills")
    @classmethod
    def normalize_skills(cls, value: list[str]) -> list[str]:
        skills = sorted({skill.strip().lower() for skill in value if skill.strip()})
        if not skills:
            raise ValueError("at least one skill is required")
        return skills


class AgentRecord(AgentCard):
    average_rating: float | None = None
    rating_count: int = 0


class InvocationRequest(BaseModel):
    input: Any = Field(..., description="Payload to forward to the resolved agent.")


class RatingRequest(BaseModel):
    score: int = Field(..., ge=1, le=5)


class RatingResponse(BaseModel):
    name: str
    average_rating: float | None
    rating_count: int
