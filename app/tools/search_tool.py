"""Search and text helper functions."""

import re
from pathlib import Path

STOPWORDS = {"中", "但", "的", "问题", "接口"}


def extract_keywords(description: str) -> list[str]:
    """Extract useful keywords from a task description."""
    tokens = re.findall(r"[A-Za-z0-9_]+|[\u4e00-\u9fff]{2,}", description)
    keywords: list[str] = []
    for token in tokens:
        normalized = token.strip().lower()
        if not normalized or normalized in STOPWORDS:
            continue
        keywords.append(normalized)
    return list(dict.fromkeys(keywords))


def read_text_safe(path: Path) -> str:
    """Read a text file with a forgiving fallback."""
    try:
        return path.read_text(encoding="utf-8")
    except UnicodeDecodeError:
        return path.read_text(encoding="utf-8", errors="ignore")


def find_keyword_matches(
    text: str,
    keywords: list[str],
    max_matches: int = 5,
) -> list[tuple[int, str, str]]:
    """Return up to `max_matches` keyword hits as (line_no, line_text, keyword)."""
    matches: list[tuple[int, str, str]] = []
    lowered_keywords = [keyword.lower() for keyword in keywords]
    for line_no, line_text in enumerate(text.splitlines(), start=1):
        line_lower = line_text.lower()
        for keyword in lowered_keywords:
            if keyword and keyword in line_lower:
                matches.append((line_no, line_text.strip(), keyword))
                break
        if len(matches) >= max_matches:
            break
    return matches
