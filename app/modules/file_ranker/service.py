"""Rank files related to a task."""

from pathlib import Path

from app.core.models.project_summary import ProjectSummary
from app.core.models.ranked_file import RankedFile
from app.core.models.task import Task
from app.tools.search_tool import extract_keywords, read_text_safe


class FileRankerService:
    """Find and rank repository files for a given task."""

    def rank(self, task: Task, summary: ProjectSummary) -> list[RankedFile]:
        keywords = extract_keywords(task.description)
        ranked: list[RankedFile] = []
        root_path = summary.root_path

        for file_name in summary.key_files:
            path = Path(file_name)
            text = read_text_safe(path)
            matched_keywords = []
            score = 0.0

            for keyword in keywords:
                keyword_lower = keyword.lower()
                if keyword_lower in path.name.lower():
                    score += 3.0
                    matched_keywords.append(keyword)
                elif keyword_lower in str(path.parent).lower():
                    score += 1.5
                    matched_keywords.append(keyword)
                elif keyword_lower in text.lower():
                    score += 2.0
                    matched_keywords.append(keyword)

            if not matched_keywords:
                score = 0.1

            unique_keywords = sorted(set(matched_keywords))
            relative_path = str(path.relative_to(root_path)) if path.is_absolute() else str(path)
            reason = (
                f"Matched keywords {', '.join(unique_keywords)} in {relative_path}"
                if unique_keywords
                else f"Low-confidence fallback match for {relative_path}"
            )
            ranked.append(
                RankedFile(
                    path=relative_path,
                    score=round(score, 2),
                    reason=reason,
                    matched_keywords=unique_keywords,
                    file_type=path.suffix.lower(),
                )
            )

        return sorted(ranked, key=lambda item: item.score, reverse=True)
