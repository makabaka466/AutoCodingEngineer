"""Diff summarization helpers."""


def build_diff_summary(before_text: str, after_text: str) -> str:
    """Build a simple line-based summary of changed content."""
    before_lines = before_text.splitlines()
    after_lines = after_text.splitlines()
    summary_lines = []
    for line in after_lines:
        if line not in before_lines:
            summary_lines.append(f"+ {line}")
    for line in before_lines:
        if line not in after_lines:
            summary_lines.append(f"- {line}")
    return "\n".join(summary_lines)
