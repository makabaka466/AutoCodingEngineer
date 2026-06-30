"""Task input model."""

from pathlib import Path

from pydantic import BaseModel, Field


class Task(BaseModel):
    """Normalized task input."""

    description: str
    project_path: Path
    focus_files: list[str] = Field(default_factory=list)
    focus_modules: list[str] = Field(default_factory=list)
    focus_tables: list[str] = Field(default_factory=list)
    focus_apis: list[str] = Field(default_factory=list)
    error_logs: list[str] = Field(default_factory=list)
