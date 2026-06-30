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

        ci_summary = self._build_ci_summary(test_run_result)
        payload = {
            "project_path": str(project_path),
            "test_plan": test_plan.model_dump(mode="json"),
            "test_run_result": test_run_result.model_dump(mode="json"),
            "ci_summary": ci_summary,
        }
        json_path.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
        markdown_path.write_text(
            self._render_markdown(project_path, test_plan, test_run_result, ci_summary),
            encoding="utf-8",
        )

        return TestPipelineResult(
            test_plan=test_plan,
            test_run_result=test_run_result,
            report_markdown_path=str(markdown_path),
            report_json_path=str(json_path),
        )

    def _build_ci_summary(self, test_run_result: TestRunResult) -> dict[str, object]:
        failure_categories = sorted(
            {
                item.failure_category
                for item in test_run_result.results
                if item.failure_category is not None
            }
        )
        required_failed = sum(
            1
            for item in test_run_result.results
            if not item.passed and item.name not in [warning.split()[0] for warning in []]
        )
        optional_failed = sum(
            1 for item in test_run_result.results if not item.passed
        ) - required_failed
        log_index_path = next(
            (item.log_index_path for item in test_run_result.results if item.log_index_path),
            None,
        )
        return {
            "passed": test_run_result.passed,
            "total_commands": test_run_result.total_commands,
            "passed_commands": test_run_result.passed_commands,
            "failed_commands": test_run_result.failed_commands,
            "required_failed": required_failed,
            "optional_failed": max(optional_failed, 0),
            "failure_categories": failure_categories,
            "log_index_path": log_index_path,
        }

    def _render_markdown(
        self,
        project_path: Path,
        test_plan: TestPlan,
        test_run_result: TestRunResult,
        ci_summary: dict[str, object],
    ) -> str:
        project_types = "\n".join(
            f"- {item.language} ({item.framework or 'generic'})" for item in test_plan.project_types
        ) or "- none"
        commands = "\n".join(
            f"- {' '.join(item.command)} [{'required' if item.required else 'optional'}]"
            for item in test_plan.commands
        ) or "- none"
        results = "\n".join(
            (
                f"- {item.name}: {'PASS' if item.passed else 'FAIL'} "
                f"(exit={item.exit_code}, {item.duration_seconds:.2f}s, "
                f"category={item.failure_category or 'none'})"
            )
            for item in test_run_result.results
        ) or "- none"
        log_index_path = ci_summary.get("log_index_path") or "none"
        warnings = (
            "\n".join(f"- {item}" for item in (test_run_result.warnings or test_plan.warnings))
            or "- none"
        )
        errors = "\n".join(f"- {item}" for item in test_run_result.errors) or "- none"
        uncertainties = "\n".join(f"- {item}" for item in test_plan.uncertainties) or "- none"
        failure_categories = ", ".join(ci_summary.get("failure_categories", [])) or "none"

        return (
            "# Test Verification Report\n\n"
            f"## 1. Project Path\n{project_path}\n\n"
            f"## 2. Project Type Detection\n{project_types}\n\n"
            "## 3. Test Profile\n- profile-driven planning enabled\n\n"
            f"## 4. Test Command Plan\n{commands}\n\n"
            f"## 5. Command Results\n{results}\n\n"
            "## 6. Failure Categories\n"
            f"- {failure_categories}\n\n"
            "## 7. Log Index\n"
            f"- {log_index_path}\n\n"
            "## 8. Summary\n"
            f"- Passed: {test_run_result.passed}\n"
            f"- Total Commands: {test_run_result.total_commands}\n"
            f"- Passed Commands: {test_run_result.passed_commands}\n"
            f"- Failed Commands: {test_run_result.failed_commands}\n\n"
            "## 9. Warnings\n"
            f"{warnings}\n\n"
            "## 10. Errors\n"
            f"{errors}\n\n"
            "## 11. Uncertainties\n"
            f"{uncertainties}\n\n"
            "## 12. CI JSON Summary\n"
            f"```json\n{json.dumps(ci_summary, ensure_ascii=False, indent=2)}\n```\n"
        )
