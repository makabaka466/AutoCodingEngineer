"""Build change execution reports."""

import json
from datetime import datetime
from pathlib import Path

from app.core.models.report import ReportPaths
from app.core.models.task import Task


class ChangeReportBuilderService:
    """Write Markdown and JSON reports for controlled code changes."""

    def __init__(self, output_root: Path | None = None) -> None:
        self.output_root = output_root or Path("outputs")

    def build(
        self,
        task: Task,
        change_goal: str,
        mode: str,
        changed_files: list[str],
        operations_summary: list[str],
        diff_summary: str,
        protected_logic: list[str],
        warnings: list[str],
        backup_id: str | None,
        confirmation: dict[str, object] | None = None,
        test_summary: dict[str, object] | None = None,
    ) -> ReportPaths:
        generated_at = datetime.now()
        reports_dir = self.output_root / "reports"
        json_dir = self.output_root / "json"
        reports_dir.mkdir(parents=True, exist_ok=True)
        json_dir.mkdir(parents=True, exist_ok=True)
        stamp = generated_at.strftime("%Y%m%d-%H%M%S")
        markdown_path = reports_dir / f"change-report-{stamp}.md"
        json_path = json_dir / f"change-report-{stamp}.json"

        payload = {
            "task": task.model_dump(mode="json"),
            "change_goal": change_goal,
            "mode": mode,
            "confirmation": confirmation or {},
            "changed_files": changed_files,
            "operations_summary": operations_summary,
            "diff_summary": diff_summary,
            "protected_logic": protected_logic,
            "warnings": warnings,
            "backup_id": backup_id,
            "test_summary": test_summary or {},
        }
        json_path.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
        markdown_path.write_text(
            self._render_markdown(
                task=task,
                change_goal=change_goal,
                mode=mode,
                changed_files=changed_files,
                operations_summary=operations_summary,
                diff_summary=diff_summary,
                protected_logic=protected_logic,
                warnings=warnings,
                backup_id=backup_id,
                confirmation=confirmation or {},
                test_summary=test_summary or {},
            ),
            encoding="utf-8",
        )
        return ReportPaths(json_path=json_path, markdown_path=markdown_path)

    def _render_markdown(
        self,
        task: Task,
        change_goal: str,
        mode: str,
        changed_files: list[str],
        operations_summary: list[str],
        diff_summary: str,
        protected_logic: list[str],
        warnings: list[str],
        backup_id: str | None,
        confirmation: dict[str, object],
        test_summary: dict[str, object],
    ) -> str:
        def render_list(items: list[str]) -> str:
            return "\n".join(f"- {item}" for item in items) if items else "- 无"

        confirmation_lines = [
            f"apply: {confirmation.get('apply', False)}",
            f"yes: {confirmation.get('yes', False)}",
            f"allow_protected: {confirmation.get('allow_protected', False)}",
            f"confirm_token_used: {bool(confirmation.get('confirm_token'))}",
        ]
        test_lines = [
            f"ran: {test_summary.get('ran', False)}",
            f"passed: {test_summary.get('passed', None)}",
            f"markdown_path: {test_summary.get('markdown_path', '无')}",
            f"json_path: {test_summary.get('json_path', '无')}",
            f"log_index_path: {test_summary.get('log_index_path', '无')}",
            f"failure_categories: {test_summary.get('failure_categories', [])}",
        ]
        return (
            "# 代码修改报告\n\n"
            f"## 1. 任务概述\n{task.description}\n\n"
            f"## 2. 修改目标\n{change_goal}\n\n"
            f"## 3. 修改模式\n{mode}\n\n"
            f"## 4. 人工确认信息\n{render_list(confirmation_lines)}\n\n"
            f"## 5. 修改文件列表\n{render_list(changed_files)}\n\n"
            f"## 6. PatchOperation 明细\n{render_list(operations_summary)}\n\n"
            f"## 7. Diff 摘要\n```\n{diff_summary}\n```\n\n"
            f"## 8. Protected Rules 命中情况\n{render_list(protected_logic)}\n\n"
            f"## 9. 风险与警告\n{render_list(warnings)}\n\n"
            f"## 10. 测试验证结果\n{render_list(test_lines)}\n\n"
            f"## 11. 备份位置\n- {backup_id or '无'}\n\n"
            "## 12. 回滚建议\n- 如需回滚，请使用 backup manifest 恢复原文件。\n\n"
            "## 13. 人工审查建议\n- 应在应用后人工复核 diff 是否越界。\n"
        )
