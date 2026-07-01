"""Execute protected patch files within explicit change-plan boundaries."""

from __future__ import annotations

import subprocess
import tempfile
from pathlib import Path

from app.core.models.change_plan_models import (
    PatchExecutionRequest,
    PatchExecutionResult,
)
from app.modules.protected_patch_executor.backup_manager import BackupManager
from app.modules.protected_patch_executor.file_write_guard import FileWriteGuard
from app.modules.protected_patch_executor.rollback_manager import RollbackManager


class ProtectedPatchExecutorService:
    """Validate, optionally apply, and roll back protected patch executions."""

    def __init__(self, output_root: Path | None = None) -> None:
        self.output_root = output_root or Path("outputs")
        self.backup_manager = BackupManager(self.output_root)
        self.rollback_manager = RollbackManager()

    def execute(self, request: PatchExecutionRequest) -> PatchExecutionResult:
        repo_path = Path(request.repo_path).resolve()
        change_plan = request.change_plan
        if change_plan is None:
            return PatchExecutionResult(
                status="blocked",
                dry_run=True,
                validation_errors=["Protected patch execution requires a ChangePlan."],
            )
        if change_plan.blocked:
            return PatchExecutionResult(
                status="blocked",
                dry_run=request.dry_run,
                validation_errors=["ChangePlan is blocked and cannot be executed."],
            )
        if not request.patch_content:
            return PatchExecutionResult(
                status="blocked",
                dry_run=True,
                validation_errors=["Patch content is required for protected execution."],
            )

        changed_files = self._parse_changed_files(request.patch_content)
        diff_summary = self._build_diff_preview(request.patch_content)
        diff_lines = self._count_diff_lines(request.patch_content)
        # File writes are checked twice: first by plan boundaries, then by repo/path safety rules.
        guard = FileWriteGuard(
            repo_path=repo_path,
            allowed_files=change_plan.allowed_files,
            protected_files=change_plan.protected_files,
        )

        blocked_files: list[str] = []
        validation_errors: list[str] = []
        validation_warnings = list(change_plan.warnings)
        for file_path in changed_files:
            allowed, error = guard.validate(file_path)
            if not allowed:
                blocked_files.append(file_path)
                if error is not None:
                    validation_errors.append(error)

        if len(changed_files) > change_plan.max_changed_files:
            validation_errors.append("Patch exceeds max_changed_files boundary.")
        if diff_lines > change_plan.max_diff_lines:
            validation_errors.append("Patch exceeds max_diff_lines boundary.")

        should_write = request.apply and request.yes and not request.dry_run
        effective_dry_run = not should_write
        if request.apply and not request.yes:
            validation_errors.append("Real patch execution requires --patch-yes.")

        if validation_errors:
            return PatchExecutionResult(
                status="blocked",
                dry_run=effective_dry_run,
                applied=False,
                changed_files=changed_files,
                blocked_files=blocked_files,
                diff_summary=diff_summary,
                diff_lines=diff_lines,
                validation_warnings=validation_warnings,
                validation_errors=validation_errors,
            )

        if effective_dry_run:
            # Dry-run returns the same boundary analysis as apply,
            # but never touches the working tree.
            return PatchExecutionResult(
                status="dry_run",
                dry_run=True,
                applied=False,
                changed_files=changed_files,
                blocked_files=[],
                diff_summary=diff_summary,
                diff_lines=diff_lines,
                validation_warnings=validation_warnings,
            )

        target_paths = [(repo_path / file_path).resolve() for file_path in changed_files]
        # Backups happen before any write so rollback can restore
        # either modified or newly created files.
        backups = self.backup_manager.create_backups(
            repo_path=repo_path,
            task_id=change_plan.task_id,
            target_paths=target_paths,
        )
        before_texts = {
            file_path: target_path.read_text(encoding="utf-8") if target_path.exists() else ""
            for file_path, target_path in zip(changed_files, target_paths, strict=True)
        }
        try:
            self._apply_patch_file(repo_path, request.patch_content)
            final_diff_summary = self._build_after_apply_summary(
                repo_path,
                changed_files,
                before_texts,
            )
            final_diff_lines = len(final_diff_summary.splitlines())
            if final_diff_lines > change_plan.max_diff_lines:
                raise ValueError("Applied patch exceeded max_diff_lines boundary.")
            return PatchExecutionResult(
                status="success",
                dry_run=False,
                applied=True,
                changed_files=changed_files,
                backups=backups,
                diff_summary=final_diff_summary,
                diff_lines=final_diff_lines,
                validation_warnings=validation_warnings,
            )
        except Exception as exc:  # noqa: BLE001
            rollback_performed = False
            rollback_errors: list[str] = []
            status = "failed"
            if request.auto_rollback_on_fail:
                # Auto-rollback is best-effort.
                # Its own failures stay visible in the result payload.
                rollback_performed, rollback_errors = self.rollback_manager.rollback(
                    repo_path,
                    backups,
                )
                status = "rolled_back" if rollback_performed and not rollback_errors else "failed"
            return PatchExecutionResult(
                status=status,
                dry_run=False,
                applied=False,
                changed_files=changed_files,
                backups=backups,
                diff_summary=diff_summary,
                diff_lines=diff_lines,
                validation_warnings=validation_warnings,
                validation_errors=[str(exc)],
                rollback_performed=rollback_performed,
                rollback_errors=rollback_errors,
            )

    def _parse_changed_files(self, patch_content: str) -> list[str]:
        # Parse unified diff targets early so every later guard can reason about the same file list.
        changed_files: list[str] = []
        for line in patch_content.splitlines():
            if not line.startswith("+++ "):
                continue
            raw_path = line[4:].strip()
            if raw_path == "/dev/null":
                continue
            if raw_path.startswith("b/"):
                raw_path = raw_path[2:]
            if raw_path not in changed_files:
                changed_files.append(raw_path)
        return changed_files

    def _build_diff_preview(self, patch_content: str) -> str:
        interesting = [
            line
            for line in patch_content.splitlines()
            if (line.startswith("+") or line.startswith("-"))
            and not line.startswith("+++")
            and not line.startswith("---")
        ]
        return "\n".join(interesting[:200])

    def _count_diff_lines(self, patch_content: str) -> int:
        return len(
            [
                line
                for line in patch_content.splitlines()
                if (line.startswith("+") or line.startswith("-"))
                and not line.startswith("+++")
                and not line.startswith("---")
            ]
        )

    def _apply_patch_file(self, repo_path: Path, patch_content: str) -> None:
        # `git apply` gives us a deterministic local patch engine
        # without introducing remote Git side effects.
        with tempfile.NamedTemporaryFile(
            "w",
            encoding="utf-8",
            delete=False,
            suffix=".patch",
        ) as handle:
            handle.write(patch_content)
            temp_patch_path = Path(handle.name)
        try:
            completed = subprocess.run(
                ["git", "apply", "--whitespace=nowarn", str(temp_patch_path)],
                cwd=repo_path,
                capture_output=True,
                text=True,
                shell=False,
                check=False,
            )
            if completed.returncode != 0:
                stderr = completed.stderr.strip() or completed.stdout.strip()
                raise ValueError(f"git apply failed: {stderr}")
        finally:
            temp_patch_path.unlink(missing_ok=True)

    def _build_after_apply_summary(
        self,
        repo_path: Path,
        changed_files: list[str],
        before_texts: dict[str, str],
    ) -> str:
        summary_lines: list[str] = []
        for file_path in changed_files:
            target_path = (repo_path / file_path).resolve()
            after_text = target_path.read_text(encoding="utf-8") if target_path.exists() else ""
            before_text = before_texts.get(file_path, "")
            for line in after_text.splitlines():
                if line not in before_text.splitlines():
                    summary_lines.append(f"+ {line}")
            for line in before_text.splitlines():
                if line not in after_text.splitlines():
                    summary_lines.append(f"- {line}")
        return "\n".join(summary_lines)
