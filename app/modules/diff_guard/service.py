"""Evaluate change safety after patch planning or application."""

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

        lowered_diff = diff_text.lower()
        for keyword in self.WARNING_KEYWORDS:
            if keyword in lowered_diff:
                warnings.append(f"Warning keyword hit: {keyword}")
        for keyword in self.ERROR_KEYWORDS:
            if keyword in lowered_diff:
                errors.append(f"Dangerous keyword hit: {keyword}")

        if protected_files_changed:
            warnings.append("Protected files were changed")
        if out_of_scope_files:
            errors.append("Out-of-scope files were changed")

        return DiffGuardResult(
            passed=not errors,
            changed_files=changed_files,
            out_of_scope_files=out_of_scope_files,
            protected_files_changed=protected_files_changed,
            forbidden_change_hits=[],
            diff_line_count=len(diff_text.splitlines()),
            warnings=warnings,
            errors=errors,
        )
