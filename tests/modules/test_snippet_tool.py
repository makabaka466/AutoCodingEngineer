from pathlib import Path

from app.tools.snippet_tool import extract_snippet


def test_extract_snippet_includes_context_and_line_bounds(tmp_path: Path):
    file_path = tmp_path / "demo.py"
    file_path.write_text(
        "\n".join(
            [
                "line 1",
                "line 2",
                "line 3",
                "line 4",
                "target upload line",
                "line 6",
                "line 7",
            ]
        ),
        encoding="utf-8",
    )

    snippet = extract_snippet(file_path, line_no=5, context_lines=2, max_chars=200)

    assert snippet.file.endswith("demo.py")
    assert snippet.line_start == 3
    assert snippet.line_end == 7
    assert "target upload line" in snippet.snippet
