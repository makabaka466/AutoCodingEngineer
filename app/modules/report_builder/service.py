"""Build Markdown and JSON outputs."""

import json
from datetime import datetime
from pathlib import Path

from app.core.models.analysis_result import AnalysisResult, ScopeControl
from app.core.models.project_summary import ProjectSummary
from app.core.models.report import FinalReport, ReportPaths
from app.core.models.task import Task


class ReportBuilderService:
    """Write final reports to disk."""

    def __init__(self, output_root: Path | None = None) -> None:
        self.output_root = output_root or Path("outputs")

    def build(
        self,
        task: Task,
        project_summary: ProjectSummary,
        analysis: AnalysisResult,
        scope_control: ScopeControl,
    ) -> ReportPaths:
        generated_at = datetime.now()
        report = FinalReport(
            task=task,
            project_summary=project_summary,
            analysis=analysis,
            scope_control=scope_control,
            generated_at=generated_at,
        )
        reports_dir = self.output_root / "reports"
        json_dir = self.output_root / "json"
        reports_dir.mkdir(parents=True, exist_ok=True)
        json_dir.mkdir(parents=True, exist_ok=True)
        stamp = generated_at.strftime("%Y%m%d-%H%M%S")
        markdown_path = reports_dir / f"task-analysis-{stamp}.md"
        json_path = json_dir / f"task-analysis-{stamp}.json"
        json_path.write_text(
            json.dumps(report.model_dump(mode="json"), ensure_ascii=False, indent=2),
            encoding="utf-8",
        )
        markdown_path.write_text(self._render_markdown(report), encoding="utf-8")
        return ReportPaths(json_path=json_path, markdown_path=markdown_path)

    def _render_markdown(self, report: FinalReport) -> str:
        def render_list(items: list[str]) -> str:
            return "\n".join(f"- {item}" for item in items) if items else "- none"

        file_sections = []
        for ranked_file in report.analysis.related_files[:10]:
            snippets = "\n".join(
                f"  - L{line.line_no}: {line.text}" for line in ranked_file.matched_lines[:3]
            ) or "  - no snippets"
            keywords = ", ".join(ranked_file.matched_keywords) or "none"
            file_sections.append(
                f"### {ranked_file.path}\n"
                f"- score: {ranked_file.score}\n"
                f"- reason: {ranked_file.reason}\n"
                f"- keywords: {keywords}\n"
                f"- snippets:\n{snippets}"
            )

        llm_section = "LLM analysis disabled; report uses rule-based analysis only."
        if report.analysis.llm_analysis is not None:
            llm = report.analysis.llm_analysis
            llm_section = (
                f"- enabled: {llm.enabled}\n"
                f"- provider: {llm.provider}\n"
                f"- model: {llm.model}\n"
                f"- success: {llm.success}\n"
                f"- summary: {llm.summary or 'none'}\n"
                f"- task_type: {llm.task_type or 'none'}\n"
                f"- risks: {', '.join(llm.risks) or 'none'}\n"
                f"- uncertainties: {', '.join(llm.uncertainties) or 'none'}\n"
                f"- error_message: {llm.error_message or 'none'}"
            )

        return (
            "# Task Analysis Report\n\n"
            f"## 1. Task Summary\n{report.task.description}\n\n"
            "## 2. Task Type\n"
            f"- type: {report.analysis.task_type}\n"
            f"- reason: {report.analysis.task_type_reason}\n\n"
            f"## 3. Project Summary\n{report.project_summary.structure_summary}\n\n"
            f"## 4. Related Files\n{chr(10).join(file_sections)}\n\n"
            f"## 5. Possible Root Causes\n{render_list(report.analysis.possible_root_causes)}\n\n"
            f"## 6. Suggested Solution Plan\n{render_list(report.analysis.solution_plan)}\n\n"
            f"## 7. Allowed Changes\n{render_list(report.scope_control.allowed_changes)}\n\n"
            f"## 8. Forbidden Changes\n{render_list(report.scope_control.forbidden_changes)}\n\n"
            f"## 9. Protected Logic\n{render_list(report.scope_control.protected_logic)}\n\n"
            f"## 10. Affected Scope\n{render_list(report.scope_control.affected_scope)}\n\n"
            f"## 11. Compatibility Requirements\n"
            f"{render_list(report.scope_control.compatibility_requirements)}\n\n"
            f"## 12. Required Resources\n{render_list(report.analysis.required_resources)}\n\n"
            "## 13. Risk Level\n"
            f"- level: {report.analysis.risk_level}\n"
            f"{render_list(report.analysis.risk_reasons)}\n\n"
            f"## 14. Test Suggestions\n{render_list(report.scope_control.test_suggestions)}\n\n"
            "## 15. Regression Test Suggestions\n"
            f"{render_list(report.scope_control.regression_test_suggestions)}\n\n"
            f"## 16. Uncertainties\n{render_list(report.analysis.uncertainties)}\n\n"
            f"## 17. LLM Analysis\n{llm_section}\n\n"
            "## 18. Next Steps\n"
            "- Review the highest-ranked files and confirm final change boundaries.\n"
        )
