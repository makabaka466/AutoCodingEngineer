"""Search and text helper functions."""

import re
from pathlib import Path

STOPWORDS = {"中", "但", "的", "问题", "接口"}


def extract_keywords(description: str) -> list[str]:
    """Extract useful keywords from a task description."""
    tokens = re.findall(r"[A-Za-z0-9_]+|[\u4e00-\u9fff]{2,}", description)
    keywords = []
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
