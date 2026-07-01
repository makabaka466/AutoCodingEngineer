"""Build protected change plans from analysis results."""

from __future__ import annotations

from pathlib import Path
from uuid import uuid4

from app.core.models.analysis_result import AnalysisResult, ScopeControl
from app.core.models.change_plan_models import ChangePlan, ChangeTarget
from app.core.models.report import PipelineResult


class ChangePlanBuilderService:
    """Generate a bounded change plan before patch execution."""

    DEFAULT_BLOCKED_PARTS = {
        ".git",
        ".venv",
        "venv",
        "__pycache__",
        ".pytest_cache",
        ".ruff_cache",
        "outputs",
        "node_modules",
        "dist",
        "build",
    }

    def build(
        self,
        analysis_result: PipelineResult,
        extra_allowed_files: list[str] | None = None,
        extra_protected_files: list[str] | None = None,
        max_allowed_files: int = 5,
        max_changed_files: int = 3,
        max_diff_lines: int = 120,
    ) -> ChangePlan:
        # Convert broad analysis output into a write boundary
        # that later executors must obey.
        task = analysis_result.task
        analysis = analysis_result.analysis
        scope = analysis_result.scope_control
        allowed_files = self._collect_allowed_files(
            analysis=analysis,
            extra_allowed_files=extra_allowed_files,
            max_allowed_files=max_allowed_files,
        )
        protected_files = self._collect_protected_files(
            scope=scope,
            extra_protected_files=extra_protected_files,
        )
        warnings = list(analysis.uncertainties) + list(scope.protected_logic)
        risks = list(analysis.risk_reasons)
        if analysis.risk_level == "high":
            warnings.append("High-risk analysis result requires manual review.")
        if not allowed_files:
            warnings.append("No allowed files were derived from analysis.")
        if self._task_and_targets_mismatch(task.description, allowed_files):
            warnings.append("Task description has weak overlap with derived target files.")

        targets = [
            ChangeTarget(
                path=file_path,
                reason=self._build_target_reason(file_path, analysis),
                allowed_operations=["read", "update", "append"],
                risk_level=analysis.risk_level,
                test_suggestions=list(scope.test_suggestions),
            )
            for file_path in allowed_files
        ]
        test_commands = self._build_test_commands(scope)
        return ChangePlan(
            task_id=f"change-plan-{uuid4().hex[:8]}",
            task_description=task.description,
            repo_path=str(task.project_path),
            summary=analysis.task_summary,
            allowed_files=allowed_files,
            protected_files=protected_files,
            targets=targets,
            max_changed_files=max_changed_files,
            max_diff_lines=max_diff_lines,
            requires_tests=True,
            test_commands=test_commands,
            rollback_required=True,
            warnings=warnings,
            risks=risks,
            blocked=not allowed_files,
        )

    def _collect_allowed_files(
        self,
        analysis: AnalysisResult,
        extra_allowed_files: list[str] | None,
        max_allowed_files: int,
    ) -> list[str]:
        # Start from ranked analysis evidence, then drop
        # directories that should never become patch targets.
        ranked_files = [item.path for item in analysis.related_files[:max_allowed_files]]
        merged = ranked_files + list(extra_allowed_files or [])
        normalized = []
        seen: set[str] = set()
        for file_path in merged:
            path = file_path.replace("\\", "/").strip()
            if not path or path in seen:
                continue
            if any(part in self.DEFAULT_BLOCKED_PARTS for part in Path(path).parts):
                continue
            normalized.append(path)
            seen.add(path)
        return normalized

    def _collect_protected_files(
        self,
        scope: ScopeControl,
        extra_protected_files: list[str] | None,
    ) -> list[str]:
        # Map forbidden scope hints into concrete files so
        # later guards can stay file-based.
        protected = list(extra_protected_files or [])
        for item in scope.forbidden_changes:
            lowered = item.lower()
            if "config" in lowered:
                protected.append("config/appsettings.json")
            if "api" in lowered or "return" in lowered:
                protected.append("controllers/microphone_controller.py")
        deduped = []
        seen: set[str] = set()
        for file_path in protected:
            normalized = file_path.replace("\\", "/").strip()
            if normalized and normalized not in seen:
                deduped.append(normalized)
                seen.add(normalized)
        return deduped

    def _build_target_reason(self, file_path: str, analysis: AnalysisResult) -> str:
        for item in analysis.related_files:
            if item.path == file_path:
                return item.reason
        return "Derived from analysis result."

    def _build_test_commands(self, scope: ScopeControl) -> list[str]:
        commands = []
        if scope.test_suggestions or scope.regression_test_suggestions:
            commands.append("python -m pytest -v")
        commands.append("python -m ruff check .")
        deduped = []
        for command in commands:
            if command not in deduped:
                deduped.append(command)
        return deduped

    def _task_and_targets_mismatch(self, description: str, allowed_files: list[str]) -> bool:
        if not allowed_files:
            return False
        lowered_description = description.lower()
        tokens = [
            token
            for token in lowered_description.replace("_", " ").split()
            if len(token) > 2
        ]
        if not tokens:
            return False
        return not any(
            token in file_path.lower()
            for token in tokens
            for file_path in allowed_files
        )
