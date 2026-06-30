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
            "changed_files": changed_files,
            "operations_summary": operations_summary,
            "diff_summary": diff_summary,
            "protected_logic": protected_logic,
            "warnings": warnings,
            "backup_id": backup_id,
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
    ) -> str:
        def render_list(items: list[str]) -> str:
            return "\n".join(f"- {item}" for item in items) if items else "- None"

        return (
            "# Code Change Report\n\n"
            f"## 1. Task\n{task.description}\n\n"
            f"## 2. Change Goal\n{change_goal}\n\n"
            f"## 3. Mode\n{mode}\n\n"
            f"## 4. Changed Files\n{render_list(changed_files)}\n\n"
            f"## 5. Patch Operations\n{render_list(operations_summary)}\n\n"
            f"## 6. Diff Summary\n```\n{diff_summary}\n```\n\n"
            f"## 7. Protected Logic\n{render_list(protected_logic)}\n\n"
            f"## 8. Warnings\n{render_list(warnings)}\n\n"
            f"## 9. Backup\n- {backup_id or 'None'}\n"
        )
