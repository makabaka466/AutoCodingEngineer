"""Project scan summary model."""

from pathlib import Path

from pydantic import BaseModel, Field


class ProjectSummary(BaseModel):
    """Summary of a scanned repository."""

    root_path: Path
    project_type: str
    total_files: int
    key_directories: list[str] = Field(default_factory=list)
    key_files: list[str] = Field(default_factory=list)
    detected_languages: list[str] = Field(default_factory=list)
    structure_summary: str
    ignored_paths: list[str] = Field(default_factory=list)
