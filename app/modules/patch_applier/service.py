"""Apply bounded patch plans."""

from pathlib import Path

from app.core.models.change_models import DiffGuardResult, PatchApplyResult, PatchPlan
from app.tools.backup_tool import BackupTool
from app.tools.diff_tool import build_diff_summary
from app.tools.path_guard import PathGuard


class PatchApplierService:
    """Apply patch operations with dry-run support."""

    def __init__(self, project_path: Path) -> None:
        self.project_path = project_path.resolve()
        self.guard = PathGuard(self.project_path)

    def apply(self, patch_plan: PatchPlan, apply_changes: bool) -> PatchApplyResult:
        if not apply_changes or patch_plan.dry_run:
            return PatchApplyResult(
                applied=False,
                changed_files=[],
                skipped_files=[operation.file_path for operation in patch_plan.operations],
                failed_operations=[],
                diff_summary="dry-run: no files written",
                guard_result=DiffGuardResult(passed=True),
            )

        changed_files: list[str] = []
        failed_operations: list[str] = []
        target_paths = [
            self.guard.ensure_within_project(Path(operation.file_path))
            for operation in patch_plan.operations
        ]

        backup_id = None
        if target_paths:
            backup_tool = BackupTool(self.project_path / "outputs")
            backup_id = backup_tool.backup_files(self.project_path, target_paths)

        diff_summaries: list[str] = []
        for operation in patch_plan.operations:
            if operation.operation_type != "replace":
                failed_operations.append(f"{operation.file_path}: unsupported patch operation")
                continue

            target_path = self.guard.ensure_within_project(Path(operation.file_path))
            before_text = target_path.read_text(encoding="utf-8")
            count = before_text.count(operation.old_text or "")
            if not operation.old_text or count != 1:
                failed_operations.append(
                    f"{operation.file_path}: replace matched {count} occurrences and must be unique"
                )
                continue

            after_text = before_text.replace(operation.old_text, operation.new_text, 1)
            target_path.write_text(after_text, encoding="utf-8")
            changed_files.append(str(target_path))
            diff_summaries.append(build_diff_summary(before_text, after_text))

        applied = not failed_operations and bool(changed_files)
        return PatchApplyResult(
            applied=applied,
            changed_files=changed_files,
            skipped_files=[],
            failed_operations=failed_operations,
            diff_summary="\n".join(diff_summaries),
            guard_result=DiffGuardResult(passed=applied, changed_files=changed_files),
            backup_id=backup_id,
        )
