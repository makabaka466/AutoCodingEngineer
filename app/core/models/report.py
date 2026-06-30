"""Final report models."""

from datetime import datetime
from pathlib import Path

from pydantic import BaseModel

from app.core.models.analysis_result import AnalysisResult, ScopeControl
from app.core.models.project_summary import ProjectSummary
from app.core.models.task import Task


class ReportPaths(BaseModel):
    """Output file locations."""

    json_path: Path
    markdown_path: Path


class FinalReport(BaseModel):
    """Complete structured report."""

    task: Task
    project_summary: ProjectSummary
    analysis: AnalysisResult
    scope_control: ScopeControl
    generated_at: datetime


class PipelineResult(BaseModel):
    """Top-level pipeline output."""

    task: Task
    project_summary: ProjectSummary
    analysis: AnalysisResult
    scope_control: ScopeControl
    report_paths: ReportPaths
