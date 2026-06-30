"""Build test verification reports."""

import json
from datetime import datetime
from pathlib import Path

from app.core.models.test_models import TestPipelineResult, TestPlan, TestRunResult


class TestReportBuilderService:
    """Write Markdown and JSON reports for test verification."""

    __test__ = False

    def __init__(self, output_root: Path | None = None) -> None:
        self.output_root = output_root or Path("outputs")

    def build(
        self,
        project_path: Path,
        test_plan: TestPlan,
        test_run_result: TestRunResult,
    ) -> TestPipelineResult:
        reports_dir = self.output_root / "reports"
        json_dir = self.output_root / "json"
        reports_dir.mkdir(parents=True, exist_ok=True)
        json_dir.mkdir(parents=True, exist_ok=True)

        stamp = datetime.now().strftime("%Y%m%d-%H%M%S")
        markdown_path = reports_dir / f"test-report-{stamp}.md"
        json_path = json_dir / f"test-report-{stamp}.json"

        payload = {
            "project_path": str(project_path),
            "test_plan": test_plan.model_dump(mode="json"),
            "test_run_result": test_run_result.model_dump(mode="json"),
        }
        json_path.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
        markdown_path.write_text(
            self._render_markdown(project_path, test_plan, test_run_result),
            encoding="utf-8",
        )

        return TestPipelineResult(
            test_plan=test_plan,
            test_run_result=test_run_result,
            report_markdown_path=str(markdown_path),
            report_json_path=str(json_path),
        )

    def _render_markdown(
        self,
        project_path: Path,
        test_plan: TestPlan,
        test_run_result: TestRunResult,
    ) -> str:
        project_types = "\n".join(
            f"- {item.language} ({item.framework or 'generic'})" for item in test_plan.project_types
        ) or "- none"
        commands = "\n".join(
            f"- {' '.join(item.command)}" for item in test_plan.commands
        ) or "- none"
        results = "\n".join(
            (
                f"- {item.name}: {'PASS' if item.passed else 'FAIL'} "
                f"(exit={item.exit_code}, {item.duration_seconds:.2f}s)"
            )
            for item in test_run_result.results
        ) or "- none"
        warnings = (
            "\n".join(f"- {item}" for item in (test_run_result.warnings or test_plan.warnings))
            or "- none"
        )
        errors = "\n".join(f"- {item}" for item in test_run_result.errors) or "- none"
        uncertainties = "\n".join(f"- {item}" for item in test_plan.uncertainties) or "- none"

        return (
            "# Test Verification Report\n\n"
            f"## 1. Project Path\n{project_path}\n\n"
            f"## 2. Project Type Detection\n{project_types}\n\n"
            f"## 3. Test Command Plan\n{commands}\n\n"
            f"## 4. Command Results\n{results}\n\n"
            f"## 5. Summary\n- Passed: {test_run_result.passed}\n"
            f"- Total Commands: {test_run_result.total_commands}\n"
            f"- Passed Commands: {test_run_result.passed_commands}\n"
            f"- Failed Commands: {test_run_result.failed_commands}\n\n"
            f"## 6. Warnings\n{warnings}\n\n"
            f"## 7. Errors\n{errors}\n\n"
            f"## 8. Uncertainties\n{uncertainties}\n"
        )
