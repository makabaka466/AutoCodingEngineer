"""File backup helpers for controlled patch application."""

import json
from datetime import datetime
from pathlib import Path


class BackupTool:
    """Create timestamped backups before modifying files."""

    def __init__(self, output_root: Path) -> None:
        self.output_root = output_root

    def backup_files(self, project_root: Path, file_paths: list[Path]) -> str:
        backup_id = datetime.now().strftime("%Y%m%d-%H%M%S")
        backup_root = self.output_root / "backups" / backup_id
        manifest_entries = []

        for file_path in file_paths:
            relative_path = file_path.resolve().relative_to(project_root.resolve())
            backup_path = backup_root / relative_path
            backup_path.parent.mkdir(parents=True, exist_ok=True)
            backup_path.write_text(file_path.read_text(encoding="utf-8"), encoding="utf-8")
            manifest_entries.append(
                {
                    "original": str(relative_path).replace("\\", "/"),
                    "backup": str(backup_path),
                }
            )

        manifest_path = backup_root / "manifest.json"
        manifest_path.parent.mkdir(parents=True, exist_ok=True)
        manifest_payload = {"backup_id": backup_id, "files": manifest_entries}
        manifest_path.write_text(
            json.dumps(manifest_payload, ensure_ascii=False, indent=2),
            encoding="utf-8",
        )
        return backup_id
