"""Snippet extraction helpers."""

from pathlib import Path

from pydantic import BaseModel

from app.tools.search_tool import read_text_safe


class Snippet(BaseModel):
    """A bounded context snippet around a matched line."""

    file: str
    line_start: int
    line_end: int
    snippet: str


def extract_snippet(
    path: Path,
    line_no: int,
    context_lines: int = 5,
    max_chars: int = 1200,
) -> Snippet:
    """Extract a bounded snippet around a line number."""
    lines = read_text_safe(path).splitlines()
    line_index = max(0, min(len(lines), line_no) - 1)
    line_start = max(0, line_index - context_lines)
    line_end = min(len(lines), line_index + context_lines + 1)
    snippet_lines = lines[line_start:line_end]
    snippet_text = "\n".join(snippet_lines)
    if len(snippet_text) > max_chars:
        snippet_text = snippet_text[:max_chars].rstrip() + "..."
    return Snippet(
        file=str(path),
        line_start=line_start + 1,
        line_end=line_end,
        snippet=snippet_text,
    )
