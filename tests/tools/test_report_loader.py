import json
from pathlib import Path

from app.tools.report_loader import ReportLoader


def test_report_loader_reads_test_report(tmp_path: Path):
    report_path = tmp_path / "test-report.json"
    report_path.write_text(
        json.dumps(
            {
                "project_path": str(tmp_path),
                "test_run_result": {"passed": False},
            }
        ),
        encoding="utf-8",
    )

    result = ReportLoader().load_test_report(report_path)

    assert result.success is True
    assert result.payload is not None
    assert result.payload["test_run_result"]["passed"] is False


def test_report_loader_reads_change_report(tmp_path: Path):
    report_path = tmp_path / "change-report.json"
    report_path.write_text(
        json.dumps(
            {
                "task": {"description": "demo", "project_path": str(tmp_path)},
                "changed_files": ["app/demo.py"],
                "diff_summary": "@@ demo @@",
            }
        ),
        encoding="utf-8",
    )

    result = ReportLoader().load_change_report(report_path)

    assert result.success is True
    assert result.payload is not None
    assert result.payload["changed_files"] == ["app/demo.py"]


def test_report_loader_returns_structured_error_for_missing_file(tmp_path: Path):
    result = ReportLoader().load_analysis_report(tmp_path / "missing.json")

    assert result.success is False
    assert result.payload is None
    assert result.error_message is not None
    assert "does not exist" in result.error_message


def test_report_loader_returns_structured_error_for_invalid_json(tmp_path: Path):
    report_path = tmp_path / "broken.json"
    report_path.write_text("{", encoding="utf-8")

    result = ReportLoader().load_test_report(report_path)

    assert result.success is False
    assert result.payload is None
    assert result.error_message is not None
    assert "invalid json" in result.error_message.lower()
