"""Prompt builder for optional LLM task analysis."""

from app.core.models.analysis_result import AnalysisResult
from app.core.models.project_summary import ProjectSummary
from app.core.models.task import Task


def build_llm_task_prompt(
    task: Task,
    rule_analysis: AnalysisResult,
    summary: ProjectSummary,
) -> str:
    """Build a strict JSON-only analysis prompt."""
    return (
        "You are AutoCodingEngineer's analysis-only assistant. "
        "Do not modify code, do not generate patches, and do not execute commands. "
        "Return strict JSON only.\n\n"
        f"Task: {task.description}\n"
        f"Rule Analysis Summary: {rule_analysis.task_summary}\n"
        f"Rule Task Type: {rule_analysis.task_type}\n"
        f"Project Summary: {summary.structure_summary}\n"
    )
