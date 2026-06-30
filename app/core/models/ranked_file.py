"""Ranked file output model."""

from pydantic import BaseModel, Field


class MatchedLine(BaseModel):
    """A single evidence line for a ranked file."""

    line_no: int
    text: str


class RankedFile(BaseModel):
    """A candidate file matched against the task description."""

    path: str
    score: float
    reason: str
    matched_keywords: list[str] = Field(default_factory=list)
    matched_lines: list[MatchedLine] = Field(default_factory=list)
    match_type: list[str] = Field(default_factory=list)
    file_type: str
