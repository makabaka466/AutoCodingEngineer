"""Filesystem helpers."""

from pathlib import Path
from typing import Iterator

DEFAULT_IGNORED_DIRECTORIES = {
    ".git",
    "node_modules",
    "bin",
    "obj",
    "dist",
    "build",
    ".venv",
    "venv",
    "__pycache__",
    ".idea",
    ".vscode",
}


def iter_project_files(root_path: Path) -> Iterator[Path]:
    """Yield files under the repository while skipping ignored directories."""
    for path in root_path.rglob("*"):
        if path.is_dir():
            continue
        if any(part in DEFAULT_IGNORED_DIRECTORIES for part in path.parts):
            continue
        yield path.resolve()
