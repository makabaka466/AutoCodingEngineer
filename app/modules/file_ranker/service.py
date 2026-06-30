"""Rank files related to a task."""

from pathlib import Path

from app.core.models.project_summary import ProjectSummary
from app.core.models.ranked_file import MatchedLine, RankedFile
from app.core.models.task import Task
from app.tools.search_tool import extract_keywords, find_keyword_matches, read_text_safe


class FileRankerService:
    """Find and rank repository files for a given task."""

    def rank(
        self,
        task: Task,
        summary: ProjectSummary,
        top_k: int = 10,
        include_snippets: bool = True,
    ) -> list[RankedFile]:
        del include_snippets
        keywords = extract_keywords(task.description)
        ranked: list[RankedFile] = []
        root_path = summary.root_path

        for file_name in summary.key_files:
            path = Path(file_name)
            text = read_text_safe(path)
            matched_keywords: list[str] = []
            match_type: set[str] = set()
            matched_lines: list[MatchedLine] = []
            score = 0.0

            for keyword in keywords:
                keyword_lower = keyword.lower()
                if keyword_lower in path.name.lower():
                    score += 3.0
                    matched_keywords.append(keyword)
                    match_type.add("filename")
                if keyword_lower in str(path.parent).lower():
                    score += 1.5
                    matched_keywords.append(keyword)
                    match_type.add("path")

            for line_no, line_text, keyword in find_keyword_matches(text, keywords, max_matches=5):
                score += 2.0
                matched_keywords.append(keyword)
                match_type.add("content")
                if "def " in line_text or "class " in line_text:
                    match_type.add("method_name")
                matched_lines.append(MatchedLine(line_no=line_no, text=line_text[:200]))
                if len(matched_lines) >= 3:
                    break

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
                    matched_lines=matched_lines,
                    match_type=sorted(match_type),
                    file_type=path.suffix.lower(),
                )
            )

        return sorted(ranked, key=lambda item: item.score, reverse=True)[:top_k]
