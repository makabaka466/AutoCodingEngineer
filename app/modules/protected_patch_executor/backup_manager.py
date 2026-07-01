"""Backup helpers for protected patch execution."""

from __future__ import annotations

from datetime import datetime
from pathlib import Path

from app.core.models.change_plan_models import FileBackup


class BackupManager:
    """Create deterministic backups before real patch application."""

    def __init__(self, output_root: Path) -> None:
        self.output_root = output_root

    def create_backups(
        self,
        repo_path: Path,
        task_id: str,
        target_paths: list[Path],
    ) -> list[FileBackup]:
        created_at = datetime.now().isoformat()
        backups: list[FileBackup] = []
        backup_root = self.output_root / "backups" / task_id
        for target_path in target_paths:
            relative_path = target_path.resolve().relative_to(repo_path.resolve())
            backup_path = backup_root / relative_path
            backup_path.parent.mkdir(parents=True, exist_ok=True)
            created_new_file = not target_path.exists()
            if not created_new_file:
                backup_path.write_text(target_path.read_text(encoding="utf-8"), encoding="utf-8")
            backups.append(
                FileBackup(
                    path=str(relative_path).replace("\\", "/"),
                    backup_path=str(backup_path),
                    created_at=created_at,
                    created_new_file=created_new_file,
                )
            )
        return backups
