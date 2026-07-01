"""Build safe conventional commit messages."""

import re

from app.core.models.git_models import CommitPlan


class CommitMessageBuilderService:
    """Generate bounded local commit messages."""

    def build(
        self,
        task_description: str,
        changed_files: list[str],
        tests_passed: bool | None,
        commit_message_override: str | None = None,
    ) -> CommitPlan:
        blocked_reasons = []
        if tests_passed is False:
            blocked_reasons.append("Tests have not passed, so commit creation is blocked.")

        commit_type = self._infer_commit_type(task_description, changed_files)
        subject = self._slugify(task_description) or "update-selected-files"
        message = commit_message_override or f"{commit_type}: {subject}"
        body_lines = [f"- {file_path}" for file_path in changed_files]
        warnings = []
        if tests_passed is None:
            warnings.append("No test result was provided for commit planning.")

        return CommitPlan(
            message=message[:100],
            commit_type=commit_type,
            subject=subject,
            body_lines=body_lines,
            tests_passed=tests_passed,
            blocked=bool(blocked_reasons),
            blocked_reasons=blocked_reasons,
            warnings=warnings,
        )

    def _infer_commit_type(self, task_description: str, changed_files: list[str]) -> str:
        lowered = task_description.lower()
        if any(token in lowered for token in ["fix", "bug", "repair", "修复", "问题"]):
            return "fix"
        if changed_files and all(file_path.endswith(".md") for file_path in changed_files):
            return "docs"
        if changed_files and all(
            "tests/" in file_path or file_path.startswith("tests")
            for file_path in changed_files
        ):
            return "test"
        return "feat"

    def _slugify(self, value: str, limit: int = 72) -> str:
        tokens = re.findall(r"[a-zA-Z0-9]+", value.lower())
        slug = "-".join(tokens).strip("-")
        return slug[:limit].strip("-")
