"""Guard file writes within protected patch execution."""

from __future__ import annotations

from pathlib import Path


class FileWriteGuardError(ValueError):
    """Raised when a file write violates protected patch rules."""


class FileWriteGuard:
    """Apply repo-boundary and protected-file checks before writes."""

    BLOCKED_PARTS = {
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
    LOCK_SUFFIXES = {".lock", ".lockb", ".pyc", ".pyo"}

    def __init__(
        self,
        repo_path: Path,
        allowed_files: list[str],
        protected_files: list[str],
        allow_delete: bool = False,
    ) -> None:
        self.repo_path = repo_path.resolve()
        self.allowed_files = {item.replace("\\", "/") for item in allowed_files}
        self.protected_files = {item.replace("\\", "/") for item in protected_files}
        self.allow_delete = allow_delete

    def validate(
        self,
        file_path: str,
        operation: str = "update",
    ) -> tuple[bool, str | None]:
        normalized = file_path.replace("\\", "/").strip()
        if not normalized:
            return False, "Empty target file path."
        target_path = Path(normalized)
        if ".." in target_path.parts:
            return False, "Target path contains parent traversal."
        if any(part in self.BLOCKED_PARTS for part in target_path.parts):
            return False, f"Target path enters blocked directory: {normalized}"
        resolved = (self.repo_path / target_path).resolve()
        try:
            resolved.relative_to(self.repo_path)
        except ValueError:
            return False, f"Target path escapes repository root: {normalized}"
        if normalized not in self.allowed_files:
            return False, f"Target file is outside allowed_files: {normalized}"
        if normalized in self.protected_files:
            return False, f"Target file is protected: {normalized}"
        if operation == "delete" and not self.allow_delete:
            return False, "Delete operations are blocked by default."
        if resolved.suffix.lower() in self.LOCK_SUFFIXES:
            return False, f"Lock or compiled file is blocked: {normalized}"
        try:
            if resolved.exists():
                resolved.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            return False, f"Binary file writes are blocked: {normalized}"
        return True, None
