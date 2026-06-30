"""Apply bounded patch plans."""

from pathlib import Path

from app.core.models.change_models import DiffGuardResult, PatchApplyResult, PatchPlan
from app.modules.patch_validator.service import PatchValidatorService
from app.tools.backup_tool import BackupTool
from app.tools.diff_tool import build_diff_summary
from app.tools.path_guard import PathGuard


class PatchApplierService:
    """Apply patch operations with dry-run support."""

    def __init__(self, project_path: Path) -> None:
        self.project_path = project_path.resolve()
        self.guard = PathGuard(self.project_path)
        self.validator = PatchValidatorService(self.project_path)

    def apply(self, patch_plan: PatchPlan, apply_changes: bool) -> PatchApplyResult:
        if not apply_changes or patch_plan.dry_run:
            return PatchApplyResult(
                applied=False,
                changed_files=[],
                skipped_files=[operation.file_path for operation in patch_plan.operations],
                failed_operations=[],
                diff_summary="dry-run: 未写入文件",
                guard_result=DiffGuardResult(passed=True),
            )

        changed_files: list[str] = []
        failed_operations: list[str] = []
        target_paths: list[Path] = []
        for operation in patch_plan.operations:
            validation = self.validator.validate_operation(
                operation,
                protected_level=patch_plan.protected_level,
            )
            if not validation.passed:
                failed_operations.extend(validation.errors)
                continue
            if operation.operation_type != "create_file":
                target_paths.append(self.guard.ensure_within_project(Path(operation.file_path)))

        backup_id = None
        if target_paths:
            backup_tool = BackupTool(self.project_path / "outputs")
            backup_id = backup_tool.backup_files(self.project_path, target_paths)

        diff_summaries: list[str] = []
        for operation in patch_plan.operations:
            validation = self.validator.validate_operation(
                operation,
                protected_level=patch_plan.protected_level,
            )
            if not validation.passed:
                continue
            target_path = self.guard.ensure_within_project(Path(operation.file_path))

            if operation.operation_type == "create_file":
                if target_path.exists():
                    failed_operations.append(f"{operation.file_path}: create_file 目标已存在")
                    continue
                target_path.parent.mkdir(parents=True, exist_ok=True)
                target_path.write_text(operation.new_text, encoding="utf-8")
                changed_files.append(str(target_path))
                diff_summaries.append(f"+ create_file {target_path.name}")
                continue

            before_text = target_path.read_text(encoding="utf-8")
            after_text = None
            if operation.operation_type == "replace":
                count = before_text.count(operation.old_text or "")
                if not operation.old_text or count != 1:
                    failed_operations.append(
                        f"{operation.file_path}: replace 匹配次数为 {count}，必须唯一匹配"
                    )
                    continue
                after_text = before_text.replace(operation.old_text, operation.new_text, 1)
            elif operation.operation_type == "append":
                if not operation.new_text:
                    failed_operations.append(f"{operation.file_path}: append 内容不能为空")
                    continue
                joiner = "" if before_text.endswith(("\n", "\r")) or before_text == "" else "\n"
                after_text = before_text + joiner + operation.new_text
            elif operation.operation_type == "insert_before":
                count = before_text.count(operation.target_hint)
                if not operation.target_hint or count != 1:
                    failed_operations.append(
                        f"{operation.file_path}: insert_before 匹配次数为 {count}，必须唯一匹配"
                    )
                    continue
                after_text = before_text.replace(
                    operation.target_hint,
                    operation.new_text + operation.target_hint,
                    1,
                )
            elif operation.operation_type == "insert_after":
                count = before_text.count(operation.target_hint)
                if not operation.target_hint or count != 1:
                    failed_operations.append(
                        f"{operation.file_path}: insert_after 匹配次数为 {count}，必须唯一匹配"
                    )
                    continue
                replacement = operation.target_hint + operation.new_text
                after_text = before_text.replace(operation.target_hint, replacement, 1)

            if after_text is None:
                failed_operations.append(f"{operation.file_path}: 不支持的补丁操作")
                continue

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
