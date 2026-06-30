"""Task intake service."""

from pathlib import Path

from app.core.models.task import Task


class TaskIntakeService:
    """Build normalized task models from external input."""

    def build_task(
        self,
        description: str,
        project_path: Path,
        focus_files: list[str] | None = None,
        focus_modules: list[str] | None = None,
        focus_tables: list[str] | None = None,
        focus_apis: list[str] | None = None,
        error_logs: list[str] | None = None,
    ) -> Task:
        """Return a validated and normalized task object."""
        return Task(
            description=description.strip(),
            project_path=project_path.resolve(),
            focus_files=focus_files or [],
            focus_modules=focus_modules or [],
            focus_tables=focus_tables or [],
            focus_apis=focus_apis or [],
            error_logs=error_logs or [],
        )
