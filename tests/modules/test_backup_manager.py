from pathlib import Path

from app.modules.protected_patch_executor.backup_manager import BackupManager


def test_backup_manager_creates_backup_for_existing_file(tmp_path: Path) -> None:
    repo_path = tmp_path / "repo"
    repo_path.mkdir()
    target = repo_path / "src" / "demo.py"
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text("print('demo')\n", encoding="utf-8")

    backups = BackupManager(tmp_path / "outputs").create_backups(
        repo_path=repo_path,
        task_id="task-demo",
        target_paths=[target],
    )

    assert len(backups) == 1
    assert Path(backups[0].backup_path).exists()
    assert backups[0].created_new_file is False


def test_backup_manager_marks_new_files(tmp_path: Path) -> None:
    repo_path = tmp_path / "repo"
    repo_path.mkdir()
    target = repo_path / "src" / "new.py"

    backups = BackupManager(tmp_path / "outputs").create_backups(
        repo_path=repo_path,
        task_id="task-demo",
        target_paths=[target],
    )

    assert backups[0].created_new_file is True
