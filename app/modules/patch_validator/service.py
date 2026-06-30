"""Validate patch operations before dry-run or apply."""

from pathlib import Path

from app.core.models.change_models import PatchOperation, PatchValidationResult
from app.tools.path_guard import PathGuard, PathGuardError


class PatchValidatorService:
    """Validate patch operations and their target paths."""

    SUPPORTED_OPERATIONS = {"replace", "insert_before", "insert_after", "append", "create_file"}

    def __init__(self, project_path: Path) -> None:
        self.guard = PathGuard(project_path)

    def validate_operation(
        self,
        operation: PatchOperation,
        protected_level: str = "normal",
        allow_protected: bool = False,
    ) -> PatchValidationResult:
        errors: list[str] = []
        warnings: list[str] = []

        if operation.operation_type not in self.SUPPORTED_OPERATIONS:
            errors.append("不支持的 operation_type")

        try:
            self.guard.ensure_within_project(Path(operation.file_path))
        except PathGuardError as exc:
            errors.append(str(exc))

        insert_ops = {"insert_before", "insert_after"}
        text_ops = {"append", "create_file", "insert_before", "insert_after", "replace"}
        if operation.operation_type == "replace":
            if not operation.old_text:
                errors.append("replace 必须提供 old_text")
        if operation.operation_type in insert_ops and not operation.target_hint:
            errors.append("insert_before/insert_after 必须提供 target_hint")
        if operation.operation_type in text_ops:
            if not operation.new_text:
                errors.append("new_text 不能为空")

        if protected_level == "blocked":
            errors.append("blocked 文件禁止自动修改")
        elif protected_level == "high" and not allow_protected:
            errors.append("high protected 文件需要 allow-protected")
        elif protected_level == "normal" and not allow_protected:
            warnings.append("normal protected 文件建议人工确认")

        return PatchValidationResult(passed=not errors, warnings=warnings, errors=errors)
