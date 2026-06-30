"""Prompt builder for optional failure analysis."""

from app.core.models.repair_models import FailureAnalysis, FailureContext


def build_failure_analysis_prompt(
    context: FailureContext,
    base_analysis: FailureAnalysis,
) -> str:
    """Build a strict JSON-only prompt for failed verification analysis."""
    return (
        "You are AutoCodingEngineer's failure-analysis assistant. "
        "Analyze the verification failure only. "
        "Do not modify code, do not generate patches, and do not execute commands. "
        "Return strict JSON only.\n\n"
        f"Project Path: {context.project_path}\n"
        f"Failure Categories: {context.failure_categories}\n"
        f"Failed Commands: {context.failed_commands}\n"
        f"Changed Files: {context.changed_files}\n"
        f"stdout Preview: {context.stdout_preview or ''}\n"
        f"stderr Preview: {context.stderr_preview or ''}\n"
        f"Rule Summary: {base_analysis.summary}\n"
    )
