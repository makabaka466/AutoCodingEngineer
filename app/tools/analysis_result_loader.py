"""Load prior analysis pipeline results from JSON."""

import json
from pathlib import Path

from app.core.models.analysis_result import AnalysisResult, ScopeControl
from app.core.models.project_summary import ProjectSummary
from app.core.models.report import PipelineResult, ReportPaths
from app.core.models.task import Task


def load_analysis_pipeline_result(json_path: Path) -> PipelineResult:
    """Rebuild a PipelineResult from a saved JSON artifact."""
    data = json.loads(json_path.read_text(encoding="utf-8"))
    return PipelineResult(
        task=Task.model_validate(data["task"]),
        project_summary=ProjectSummary.model_validate(data["project_summary"]),
        analysis=AnalysisResult.model_validate(data["analysis"]),
        scope_control=ScopeControl.model_validate(data["scope_control"]),
        report_paths=ReportPaths.model_validate(data["report_paths"]),
    )
