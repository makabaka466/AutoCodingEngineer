"""Evaluate change safety after patch planning or application."""

import re

from app.core.models.change_models import ChangePlan, DiffGuardResult


class DiffGuardService:
    """Check whether changes remain within the allowed boundary."""

    WARNING_KEYWORDS = ["update", "delete from", "connectionstring", "password", "secret"]
    ERROR_KEYWORDS = [
        "drop table",
        "truncate table",
        "rm -rf",
        "remove-item -recurse",
        "appsettings.production",
        ".env",
    ]

    def evaluate(
        self,
        change_plan: ChangePlan,
        changed_files: list[str],
        diff_text: str,
        max_changed_files: int = 3,
        max_diff_lines: int = 120,
    ) -> DiffGuardResult:
        candidate_paths = {item.path for item in change_plan.candidate_files}
        protected_files_changed = [
            file_path
            for file_path in changed_files
            if "config" in file_path.lower() or "appsettings" in file_path.lower()
        ]
        out_of_scope_files = [
            file_path for file_path in changed_files if file_path not in candidate_paths
        ]
        warnings: list[str] = []
        errors: list[str] = []

        diff_line_count = len(diff_text.splitlines())
        if len(changed_files) > max_changed_files:
            errors.append("修改文件数量超过限制")
        if diff_line_count > max_diff_lines:
            warnings.append("diff 行数超过限制")

        lowered_diff = diff_text.lower()
        for keyword in self.WARNING_KEYWORDS:
            if keyword in lowered_diff:
                warnings.append(f"命中危险关键词：{keyword}")
        for keyword in self.ERROR_KEYWORDS:
            if keyword in lowered_diff:
                errors.append(f"命中危险关键词：{keyword}")

        if self._has_signature_change(diff_text):
            warnings.append("检测到可能的接口/方法签名变更，需要人工确认。")
        if self._has_dto_field_change(changed_files, diff_text):
            warnings.append("检测到模型/DTO 字段变更，可能影响接口兼容性。")
        if protected_files_changed:
            warnings.append("修改涉及 protected 文件")
        if out_of_scope_files:
            errors.append("检测到越界修改文件")

        return DiffGuardResult(
            passed=not errors,
            changed_files=changed_files,
            out_of_scope_files=out_of_scope_files,
            protected_files_changed=protected_files_changed,
            forbidden_change_hits=[],
            diff_line_count=diff_line_count,
            warnings=warnings,
            errors=errors,
        )

    def _has_signature_change(self, diff_text: str) -> bool:
        signature_pattern = re.compile(
            r"^\+\s*(public|private|protected|async|def|function|class|interface)\b",
            re.IGNORECASE | re.MULTILINE,
        )
        return bool(signature_pattern.search(diff_text))

    def _has_dto_field_change(self, changed_files: list[str], diff_text: str) -> bool:
        interesting = any(
            part in file_path
            for file_path in changed_files
            for part in ["Model", "Models", "DTO", "Dto", "Request", "Response"]
        )
        field_pattern = re.compile(r"^\+\s*[A-Za-z_][A-Za-z0-9_]*\s*[:=]", re.MULTILINE)
        return interesting and bool(field_pattern.search(diff_text))
