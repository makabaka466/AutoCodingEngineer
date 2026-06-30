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
        file_sections = []
        for ranked_file in report.analysis.related_files[:10]:
            snippets = "\n".join(
                f"  - L{line.line_no}: {line.text}" for line in ranked_file.matched_lines[:3]
            ) or "  - 无关键代码片段"
            keywords = ", ".join(ranked_file.matched_keywords) or "无"
            file_sections.append(
                f"### {ranked_file.path}\n"
                f"- 相关性评分：{ranked_file.score}\n"
                f"- 命中原因：{ranked_file.reason}\n"
                f"- 命中关键词：{keywords}\n"
                f"- 关键代码片段：\n{snippets}"
            )

        def render_list(items: list[str]) -> str:
            return "\n".join(f"- {item}" for item in items) if items else "- 无"

        return (
            "# 任务分析报告\n\n"
            f"## 1. 任务概述\n{report.task.description}\n\n"
            f"## 2. 任务类型与判断依据\n- 类型：{report.analysis.task_type}\n"
            f"- 依据：{report.analysis.task_type_reason}\n\n"
            f"## 3. 项目结构摘要\n{report.project_summary.structure_summary}\n\n"
            f"## 4. 相关文件排序\n{chr(10).join(file_sections)}\n\n"
            f"## 5. 可能原因分析\n{render_list(report.analysis.possible_root_causes)}\n\n"
            f"## 6. 建议解决方案\n{render_list(report.analysis.solution_plan)}\n\n"
            f"## 7. 允许修改范围\n{render_list(report.scope_control.allowed_changes)}\n\n"
            f"## 8. 禁止修改范围\n{render_list(report.scope_control.forbidden_changes)}\n\n"
            f"## 9. 核心逻辑保护提醒\n{render_list(report.scope_control.protected_logic)}\n\n"
            f"## 10. 影响范围\n{render_list(report.scope_control.affected_scope)}\n\n"
            f"## 11. 兼容性要求\n{render_list(report.scope_control.compatibility_requirements)}\n\n"
            f"## 12. 所需资源\n{render_list(report.analysis.required_resources)}\n\n"
            f"## 13. 风险等级与原因\n- 等级：{report.analysis.risk_level}\n"
            f"{render_list(report.analysis.risk_reasons)}\n\n"
            f"## 14. 测试建议\n{render_list(report.scope_control.test_suggestions)}\n\n"
            f"## 15. 回归测试建议\n"
            f"{render_list(report.scope_control.regression_test_suggestions)}\n\n"
            f"## 16. 不确定事项\n{render_list(report.analysis.uncertainties)}\n\n"
            "## 17. 下一步建议\n- 根据 Top 相关文件继续人工确认真实入口与边界。\n"
        )
