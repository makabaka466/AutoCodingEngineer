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
        files = "\n".join(f"- {file.path} ({file.score})" for file in report.analysis.related_files)
        allowed = "\n".join(f"- {item}" for item in report.scope_control.allowed_changes)
        forbidden = "\n".join(f"- {item}" for item in report.scope_control.forbidden_changes)
        tests = "\n".join(f"- {item}" for item in report.scope_control.test_suggestions)
        regression = "\n".join(
            f"- {item}" for item in report.scope_control.regression_test_suggestions
        )
        solution_plan = "\n".join(f"- {item}" for item in report.analysis.solution_plan)
        return (
            "# 任务分析报告\n\n"
            f"## 1. 任务概述\n{report.task.description}\n\n"
            f"## 2. 任务类型\n{report.analysis.task_type}\n\n"
            f"## 3. 相关文件\n{files}\n\n"
            f"## 4. 建议解决方案\n{solution_plan}\n\n"
            f"## 5. 允许修改范围\n{allowed}\n\n"
            f"## 6. 禁止修改范围\n{forbidden}\n\n"
            f"## 7. 测试建议\n{tests}\n\n"
            f"## 8. 回归测试建议\n{regression}\n"
        )
