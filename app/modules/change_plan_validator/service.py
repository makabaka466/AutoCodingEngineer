"""Validate standardized change plans before patch execution."""

from __future__ import annotations

from pathlib import Path

from app.core.models.change_plan_models import ChangePlan, ChangePlanValidationResult
from app.modules.protected_patch_executor.file_write_guard import FileWriteGuard


class ChangePlanValidatorService:
    """Validate file boundaries, risk metadata, and manual-review semantics."""

    VALID_RISK_LEVELS = {"low", "medium", "high"}
    VALID_OPERATIONS = {"read", "update", "append", "create", "delete"}

    def validate(self, plan: ChangePlan) -> ChangePlanValidationResult:
        repo_path = Path(plan.repo_path)
        errors: list[str] = []
        warnings: list[str] = []
        normalized_allowed = [self._normalize(item) for item in plan.allowed_files if item.strip()]
        normalized_protected = [
            self._normalize(item) for item in plan.protected_files if item.strip()
        ]

        if not repo_path.exists():
            errors.append(f"repo_path does not exist: {repo_path}")
        if not plan.targets:
            errors.append("ChangePlan requires at least one target.")
        if plan.max_changed_files < 1:
            errors.append("max_changed_files must be >= 1.")
        if plan.max_diff_lines < 1:
            errors.append("max_diff_lines must be >= 1.")
        if plan.blocked and not plan.blocked_reasons:
            errors.append("blocked=True requires blocked_reasons.")
        if plan.manual_review_required and not plan.manual_review_reasons:
            errors.append("manual_review_required=True requires manual_review_reasons.")
        if plan.global_risk_level not in self.VALID_RISK_LEVELS:
            errors.append("global_risk_level is invalid.")

        conflicts = sorted(set(normalized_allowed) & set(normalized_protected))
        if conflicts:
            errors.append("protected_files conflict with allowed_files.")

        if repo_path.exists():
            guard = FileWriteGuard(
                repo_path=repo_path,
                allowed_files=normalized_allowed,
                protected_files=normalized_protected,
                allow_delete=True,
            )
            for file_path in normalized_allowed:
                allowed, error = guard.validate(file_path, operation="update")
                if not allowed:
                    errors.append(error or f"Invalid allowed file: {file_path}")

        effective_targets = []
        for target in plan.targets:
            if target.risk_level not in self.VALID_RISK_LEVELS:
                errors.append(f"{target.path}: invalid risk_level.")
            invalid_operations = [
                item for item in target.allowed_operations if item not in self.VALID_OPERATIONS
            ]
            if invalid_operations:
                errors.append(f"{target.path}: invalid allowed_operations {invalid_operations}.")
            normalized_path = self._normalize(target.path)
            if normalized_path not in normalized_allowed:
                errors.append(f"{target.path}: target path is outside allowed_files.")
            if normalized_path in normalized_protected:
                warnings.append(f"{target.path}: target path is also protected.")
            effective_targets.append(target.model_copy(update={"path": normalized_path}))

        manual_review_reasons = list(plan.manual_review_reasons)
        if conflicts:
            manual_review_reasons.extend(conflicts)
        return ChangePlanValidationResult(
            valid=not errors,
            blocked=plan.blocked or bool(errors),
            errors=errors,
            warnings=warnings,
            normalized_allowed_files=self._dedupe(normalized_allowed),
            normalized_protected_files=self._dedupe(normalized_protected),
            effective_targets=effective_targets,
            manual_review_required=plan.manual_review_required or bool(conflicts),
            manual_review_reasons=self._dedupe(manual_review_reasons),
        )

    def _normalize(self, value: str) -> str:
        return value.replace("\\", "/").strip()

    def _dedupe(self, items: list[str]) -> list[str]:
        deduped: list[str] = []
        seen: set[str] = set()
        for item in items:
            if item and item not in seen:
                deduped.append(item)
                seen.add(item)
        return deduped
