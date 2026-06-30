"""Project path safety checks."""

from pathlib import Path


class PathGuardError(ValueError):
    """Raised when a path falls outside the allowed project scope."""


class PathGuard:
    """Validate that a target path stays within the project boundary."""

    BLOCKED_PARTS = {
        ".git",
        ".venv",
        "venv",
        "node_modules",
        "bin",
        "obj",
        "dist",
        "build",
        "__pycache__",
        ".idea",
        ".vscode",
    }

    def __init__(self, project_path: Path) -> None:
        self.project_path = project_path.resolve()

    def ensure_within_project(self, target_path: Path) -> Path:
        text = str(target_path).replace("\\", "/")
        if ".." in target_path.parts:
            raise PathGuardError("路径越界：检测到 .. 路径穿越。")

        if any(part in self.BLOCKED_PARTS for part in target_path.parts):
            raise PathGuardError(f"禁止修改受保护目录：{target_path}")

        candidate = target_path
        if not candidate.is_absolute():
            candidate = (self.project_path / candidate).resolve()
        else:
            candidate = candidate.resolve()

        try:
            candidate.relative_to(self.project_path)
        except ValueError as exc:
            raise PathGuardError(f"路径越界：{text}") from exc
        return candidate
