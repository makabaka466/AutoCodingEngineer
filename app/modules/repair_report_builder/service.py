"""Build repair loop reports."""

import json
from datetime import datetime
from pathlib import Path

from app.core.models.repair_models import RepairLoopResult
from app.core.models.report import ReportPaths


class RepairReportBuilderService:
    """Write Markdown and JSON reports for repair-loop runs."""

    __test__ = False

    def __init__(self, output_root: Path | None = None) -> None:
        self.output_root = output_root or Path("outputs")

    def build(self, result: RepairLoopResult) -> ReportPaths:
        reports_dir = self.output_root / "reports"
        json_dir = self.output_root / "json"
        reports_dir.mkdir(parents=True, exist_ok=True)
        json_dir.mkdir(parents=True, exist_ok=True)

        stamp = datetime.now().strftime("%Y%m%d-%H%M%S")
        markdown_path = reports_dir / f"repair-loop-report-{stamp}.md"
        json_path = json_dir / f"repair-loop-report-{stamp}.json"

        payload = result.model_dump(mode="json")
        json_path.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
        markdown_path.write_text(self._render_markdown(result), encoding="utf-8")
        return ReportPaths(json_path=json_path, markdown_path=markdown_path)

    def _render_markdown(self, result: RepairLoopResult) -> str:
        rounds = "\n\n".join(
            (
                f"## Round {item.round_no}\n"
                f"- Summary: {item.failure_analysis.summary}\n"
                f"- Categories: {', '.join(item.failure_analysis.failure_categories) or 'none'}\n"
                f"- Blocked: {item.repair_plan.blocked}\n"
                f"- Apply Patch: {item.repair_plan.should_apply_patch}\n"
                f"- Patch Applied: {item.patch_applied}\n"
                f"- Patch Plan Path: {item.patch_plan_path or 'none'}\n"
                f"- Patch Apply Result Path: {item.patch_apply_result_path or 'none'}\n"
                f"- Diff Guard: {item.diff_guard_passed}\n"
                f"- Diff Guard Errors: {', '.join(item.diff_guard_errors) or 'none'}\n"
                f"- Tests Passed: {item.tests_passed}\n"
                f"- Test Report Path: {item.test_report_path or 'none'}\n"
                f"- Stopped Reason: {item.stopped_reason or 'none'}"
            )
            for item in result.rounds
        ) or "## Round 0\n- No repair rounds were executed."

        return (
            "# Repair Loop Report\n\n"
            "## 1. Task Summary\n"
            f"{result.task_description or 'none'}\n\n"
            "## 2. Final Status\n"
            f"- Status: {result.final_status}\n"
            f"- Summary: {result.final_summary}\n\n"
            "## 3. Repair Execution\n"
            f"- Repair Applied: {result.repair_applied}\n"
            f"- Tests Finally Passed: {result.tests_finally_passed}\n\n"
            "## 4. Repair Limits\n"
            f"- Max Rounds: {result.max_rounds}\n"
            f"- Total Rounds: {result.total_rounds}\n\n"
            "## 5. Round Details\n"
            f"{rounds}\n"
            "\n## 6. Diff Guard\n"
            "- See each round section for diff guard results.\n"
        )
