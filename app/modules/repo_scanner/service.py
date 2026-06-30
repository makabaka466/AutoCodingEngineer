"""Repository scanning service."""

from pathlib import Path

from app.core.models.project_summary import ProjectSummary
from app.tools.file_tool import DEFAULT_IGNORED_DIRECTORIES, iter_project_files

LANGUAGE_BY_SUFFIX = {
    ".py": "python",
    ".cs": "csharp",
    ".js": "javascript",
    ".ts": "typescript",
    ".sql": "sql",
}


class RepoScannerService:
    """Scan a repository and build a concise summary."""

    def scan(self, project_path: Path) -> ProjectSummary:
        files = list(iter_project_files(project_path))
        directories = sorted(
            {
                str(path.parent.relative_to(project_path))
                for path in files
                if path.parent != project_path
            }
        )
        suffixes = {path.suffix.lower() for path in files}
        detected_languages = sorted(
            {
                LANGUAGE_BY_SUFFIX[suffix]
                for suffix in suffixes
                if suffix in LANGUAGE_BY_SUFFIX
            }
        )
        key_files = [str(path) for path in files]
        summary_lines = [str(path.relative_to(project_path)) for path in files[:20]]
        project_type = detected_languages[0] if detected_languages else "unknown"
        return ProjectSummary(
            root_path=project_path.resolve(),
            project_type=project_type,
            total_files=len(files),
            key_directories=directories,
            key_files=key_files,
            detected_languages=detected_languages,
            structure_summary="\n".join(summary_lines),
            ignored_paths=sorted(DEFAULT_IGNORED_DIRECTORIES),
        )
