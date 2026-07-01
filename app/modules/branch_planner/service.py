"""Build bounded task branch names."""

import re

from app.core.models.git_models import BranchPlan


class BranchPlannerService:
    """Generate safe local branch names for task work."""

    def build(
        self,
        task_description: str,
        current_branch: str | None = None,
        branch_name_override: str | None = None,
    ) -> BranchPlan:
        if branch_name_override:
            branch_name = self._normalize_branch_name(branch_name_override)
            prefix = branch_name.split("/", maxsplit=1)[0]
        else:
            prefix = self._infer_prefix(task_description)
            slug = self._slugify(task_description) or "work-item"
            branch_name = f"{prefix}/{slug}"

        return BranchPlan(
            branch_name=branch_name,
            source_branch=current_branch,
            prefix=prefix,
        )

    def _infer_prefix(self, task_description: str) -> str:
        lowered = task_description.lower()
        if any(token in lowered for token in ["fix", "bug", "repair", "修复", "问题"]):
            return "fix"
        if any(token in lowered for token in ["docs", "readme", "文档"]):
            return "docs"
        if any(token in lowered for token in ["test", "pytest", "测试"]):
            return "test"
        return "feat"

    def _normalize_branch_name(self, value: str) -> str:
        segments = [self._slugify(segment) for segment in value.split("/") if segment.strip()]
        normalized = "/".join(segment for segment in segments if segment)
        return normalized or "feat/work-item"

    def _slugify(self, value: str, limit: int = 48) -> str:
        tokens = re.findall(r"[a-zA-Z0-9]+", value.lower())
        slug = "-".join(tokens).strip("-")
        return slug[:limit].strip("-")
