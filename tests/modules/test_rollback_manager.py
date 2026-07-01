from pathlib import Path

from app.core.models.change_plan_models import FileBackup
from app.modules.protected_patch_executor.rollback_manager import RollbackManager


def test_rollback_manager_restores_existing_file(tmp_path: Path) -> None:
    repo_path = tmp_path / "repo"
    repo_path.mkdir()
    target = repo_path / "src" / "demo.py"
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text("after\n", encoding="utf-8")
    backup_path = tmp_path / "backup.py"
    backup_path.write_text("before\n", encoding="utf-8")

    ok, errors = RollbackManager().rollback(
        repo_path=repo_path,
        backups=[
            FileBackup(
                path="src/demo.py",
                backup_path=str(backup_path),
                created_at="2026-07-01T00:00:00",
            )
        ],
    )

    assert ok is True
    assert errors == []
    assert target.read_text(encoding="utf-8") == "before\n"


def test_rollback_manager_deletes_created_new_file(tmp_path: Path) -> None:
    repo_path = tmp_path / "repo"
    repo_path.mkdir()
    target = repo_path / "src" / "new.py"
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text("created\n", encoding="utf-8")

    ok, errors = RollbackManager().rollback(
        repo_path=repo_path,
        backups=[
            FileBackup(
                path="src/new.py",
                backup_path=str(tmp_path / "unused.bak"),
                created_at="2026-07-01T00:00:00",
                created_new_file=True,
            )
        ],
    )

    assert ok is True
    assert errors == []
    assert target.exists() is False
