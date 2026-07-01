"""Repository status policy checks for git workflow automation."""

from pathlib import Path

from app.core.models.git_models import GitStatusCheckResult
from app.tools.git_tool import GitTool


class GitStatusCheckerService:
    """Inspect repository state before planning git actions."""

    def __init__(self, git_tool: GitTool | None = None) -> None:
        self.git_tool = git_tool or GitTool()

    def inspect(
        self,
        project_path: Path,
        allowed_changed_files: list[str] | None = None,
    ) -> GitStatusCheckResult:
        status = self.git_tool.get_status(project_path)
        if not status.is_git_repo:
            return GitStatusCheckResult(
                is_git_repo=False,
                blocked=True,
                errors=["Project path is not inside a git repository."],
            )

        normalized_allowed = sorted(
            {
                item.replace("\\", "/").strip()
                for item in (allowed_changed_files or [])
                if item.strip()
            }
        )
        outside_scope = []
        if normalized_allowed:
            outside_scope = [
                file_path
                for file_path in status.changed_files
                if file_path not in normalized_allowed
            ]

        warnings = []
        if status.clean:
            warnings.append("Working tree is clean.")
        else:
            warnings.append(f"Working tree contains {len(status.changed_files)} changed files.")

        errors = []
        blocked = False
        if outside_scope:
            blocked = True
            errors.append("Detected changed files outside the allowed task scope.")

        return GitStatusCheckResult(
            is_git_repo=True,
            branch_name=status.branch_name,
            repo_root=status.repo_root,
            clean=status.clean,
            changed_files=status.changed_files,
            allowed_changed_files=normalized_allowed,
            dirty_out_of_scope_files=outside_scope,
            blocked=blocked,
            warnings=warnings,
            errors=errors,
        )
