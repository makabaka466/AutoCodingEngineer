from pathlib import Path

from app.modules.protected_patch_executor.file_write_guard import FileWriteGuard


def test_file_write_guard_allows_path_inside_allowed_files(tmp_path: Path) -> None:
    guard = FileWriteGuard(
        repo_path=tmp_path,
        allowed_files=["src/demo.py"],
        protected_files=[],
    )

    allowed, error = guard.validate("src/demo.py")

    assert allowed is True
    assert error is None


def test_file_write_guard_blocks_protected_and_traversal_paths(tmp_path: Path) -> None:
    guard = FileWriteGuard(
        repo_path=tmp_path,
        allowed_files=["src/demo.py", "../evil.py"],
        protected_files=["src/demo.py"],
    )

    allowed_protected, error_protected = guard.validate("src/demo.py")
    allowed_traversal, error_traversal = guard.validate("../evil.py")

    assert allowed_protected is False
    assert "protected" in error_protected.lower()
    assert allowed_traversal is False
    assert "traversal" in error_traversal.lower()


def test_file_write_guard_blocks_repo_external_and_blocked_dirs(tmp_path: Path) -> None:
    guard = FileWriteGuard(
        repo_path=tmp_path,
        allowed_files=[".git/config", "outputs/demo.txt", "src/demo.py"],
        protected_files=[],
    )

    allowed_git, error_git = guard.validate(".git/config")
    allowed_outputs, error_outputs = guard.validate("outputs/demo.txt")

    assert allowed_git is False
    assert "blocked directory" in error_git.lower()
    assert allowed_outputs is False
    assert "blocked directory" in error_outputs.lower()
