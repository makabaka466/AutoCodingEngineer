"""Load structured report JSON artifacts safely."""

import json
from pathlib import Path

from app.core.models.repair_models import ReportLoaderResult


class ReportLoader:
    """Load saved analysis, change, and test reports with structured errors."""

    def load_analysis_report(self, report_path: Path) -> ReportLoaderResult:
        return self._load(report_path)

    def load_change_report(self, report_path: Path) -> ReportLoaderResult:
        return self._load(report_path)

    def load_test_report(self, report_path: Path) -> ReportLoaderResult:
        return self._load(report_path)

    def _load(self, report_path: Path) -> ReportLoaderResult:
        if not report_path.exists():
            return ReportLoaderResult(
                success=False,
                error_message=f"Report file does not exist: {report_path}",
            )
        try:
            payload = json.loads(report_path.read_text(encoding="utf-8"))
        except json.JSONDecodeError as exc:
            return ReportLoaderResult(
                success=False,
                error_message=f"Invalid JSON in report file: {report_path} ({exc.msg})",
            )
        return ReportLoaderResult(success=True, payload=payload)
