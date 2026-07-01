"""Write Markdown and JSON task-run archive reports."""

from __future__ import annotations

import json
from datetime import datetime
from pathlib import Path

from app.core.models.task_run_models import TaskRun, TaskRunArchiveResult


class TaskArchiveReportBuilderService:
    """Persist the final task-run archive."""

    def __init__(self, output_root: Path | None = None) -> None:
        self.output_root = output_root or Path("outputs")

    def build(
        self,
        task_run: TaskRun,
        artifact_index_path: str | None = None,
    ) -> TaskRunArchiveResult:
        reports_dir = self.output_root / "reports"
        json_dir = self.output_root / "json"
        reports_dir.mkdir(parents=True, exist_ok=True)
        json_dir.mkdir(parents=True, exist_ok=True)

        stamp = datetime.now().strftime("%Y%m%d-%H%M%S")
        markdown_path = reports_dir / f"task-run-archive-{stamp}.md"
        json_path = json_dir / f"task-run-archive-{stamp}.json"
        payload = {
            "task_run": task_run.model_dump(mode="json"),
            "artifact_index_path": artifact_index_path,
        }
        json_path.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
        markdown_path.write_text(
            self._render_markdown(task_run=task_run, artifact_index_path=artifact_index_path),
            encoding="utf-8",
        )
        return TaskRunArchiveResult(
            task_run=task_run,
            artifact_index_path=artifact_index_path,
            report_path=str(markdown_path),
            json_path=str(json_path),
        )

    def _render_markdown(self, task_run: TaskRun, artifact_index_path: str | None) -> str:
        def render_list(items: list[str]) -> str:
            return "\n".join(f"- {item}" for item in items) if items else "- none"

        stage_rows = "\n".join(
            f"| {stage.name} | {stage.status} | {stage.duration_ms or '-'} | "
            f"{stage.report_path or '-'} | {('; '.join(stage.warnings) or '-')} | "
            f"{('; '.join(stage.errors) or '-')} |"
            for stage in task_run.stages
        )
        artifact_rows = "\n".join(
            f"| {artifact.kind} | {artifact.related_stage} | {artifact.path} | "
            f"{artifact.exists} | {artifact.size_bytes or '-'} |"
            for artifact in task_run.artifacts
        ) or "| none | none | none | False | - |"
        decisions = "\n".join(
            f"- [{item.stage}] {item.decision}: {item.reason} -> {item.outcome}"
            for item in task_run.decisions
        ) or "- none"
        risks = "\n".join(
            f"- [{item.stage}] {item.risk_level}: {item.risk_reason} "
            f"(files: {', '.join(item.affected_files) or 'none'})"
            for item in task_run.risk_audits
        ) or "- none"
        confirmations = "\n".join(
            f"- [{item.stage}] {item.action}: required={item.required}, provided={item.provided}, "
            f"flag={item.flag_name or '-'} -> {item.outcome}"
            for item in task_run.confirmations
        ) or "- none"
        reviews = "\n".join(
            f"- [{item.stage}] {item.severity}: {item.reason} "
            f"(before {item.required_before}; files: {', '.join(item.related_files) or 'none'})"
            for item in task_run.manual_review_items
        ) or "- none"
        return (
            "# AutoCodingEngineer Task Run Archive\n\n"
            "## 1. Task Archive Overview\n"
            f"- run_id: {task_run.run_id}\n"
            f"- task_id: {task_run.task_id}\n"
            f"- repo_path: {task_run.repo_path}\n"
            f"- branch_name: {task_run.branch_name or '-'}\n"
            f"- started_at: {task_run.started_at}\n"
            f"- finished_at: {task_run.finished_at or '-'}\n"
            f"- overall_status: {task_run.overall_status}\n\n"
            "## 2. Task Description\n"
            f"- task_description: {task_run.task_description}\n\n"
            "## 3. Stage Timeline\n"
            "| stage | status | duration_ms | report | warnings | errors |\n"
            "| --- | --- | --- | --- | --- | --- |\n"
            f"{stage_rows}\n\n"
            "## 4. Artifact Index\n"
            f"- artifact_index_path: {artifact_index_path or '-'}\n"
            "| kind | stage | path | exists | size_bytes |\n"
            "| --- | --- | --- | --- | --- |\n"
            f"{artifact_rows}\n\n"
            "## 5. Decision Log\n"
            f"{decisions}\n\n"
            "## 6. Risk Audit\n"
            f"{risks}\n\n"
            "## 7. Confirmation Log\n"
            f"{confirmations}\n\n"
            "## 8. Manual Review Items\n"
            f"{reviews}\n\n"
            "## 9. Next Actions\n"
            f"{render_list(task_run.next_actions)}\n\n"
            "## 10. Warnings And Errors\n"
            f"- warnings:\n{render_list(task_run.warnings)}\n"
            f"- errors:\n{render_list(task_run.errors)}\n"
        )
