from pathlib import Path

from app.tools.path_guard import PathGuard, PathGuardError


def test_path_guard_blocks_parent_traversal(tmp_path: Path):
    guard = PathGuard(tmp_path)

    try:
        guard.ensure_within_project(Path("../outside.txt"))
    except PathGuardError as exc:
        assert "路径越界" in str(exc)
    else:
        raise AssertionError("Expected PathGuardError for parent traversal")


def test_path_guard_blocks_git_path(tmp_path: Path):
    guard = PathGuard(tmp_path)

    try:
        guard.ensure_within_project(Path(".git/config"))
    except PathGuardError as exc:
        assert ".git" in str(exc)
    else:
        raise AssertionError("Expected PathGuardError for .git path")
