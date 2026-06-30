"""Ranked file output model."""

from pydantic import BaseModel, Field


class RankedFile(BaseModel):
    """A candidate file matched against the task description."""

    path: str
    score: float
    reason: str
    matched_keywords: list[str] = Field(default_factory=list)
    file_type: str
