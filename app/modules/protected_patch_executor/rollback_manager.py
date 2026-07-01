"""Rollback helpers for protected patch execution."""

from __future__ import annotations

from pathlib import Path

from app.core.models.change_plan_models import FileBackup


class RollbackManager:
    """Restore files from backup metadata after a failed patch application."""

    def rollback(
        self,
        repo_path: Path,
        backups: list[FileBackup],
    ) -> tuple[bool, list[str]]:
        errors: list[str] = []
        for backup in backups:
            target_path = (repo_path / backup.path).resolve()
            backup_path = Path(backup.backup_path)
            try:
                if backup.created_new_file:
                    if target_path.exists():
                        target_path.unlink()
                    continue
                target_path.parent.mkdir(parents=True, exist_ok=True)
                target_path.write_text(backup_path.read_text(encoding="utf-8"), encoding="utf-8")
            except Exception as exc:  # noqa: BLE001
                errors.append(f"{backup.path}: {exc}")
        return not errors, errors
