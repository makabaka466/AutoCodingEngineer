import json
from pathlib import Path

from app.core.models.change_plan_models import ChangePlan, PatchExecutionResult
from app.modules.patch_execution_report_builder.service import PatchExecutionReportBuilderService


def test_patch_execution_report_builder_writes_markdown_and_json(tmp_path: Path) -> None:
    builder = PatchExecutionReportBuilderService(output_root=tmp_path / "outputs")
    change_plan = ChangePlan(
        plan_id="plan-demo",
        task_id="plan-demo",
        task_description="Fix demo bug",
        repo_path=str(tmp_path),
        summary="demo",
        allowed_files=["src/demo.py"],
        protected_files=["config/appsettings.json"],
        global_risk_level="medium",
        manual_review_required=True,
        manual_review_reasons=["Touches protected flow"],
        max_changed_files=2,
        max_diff_lines=20,
    )
    result = PatchExecutionResult(
        status="dry_run",
        changed_files=["src/demo.py"],
        diff_summary="+ print('demo')",
        diff_lines=1,
    )

    paths = builder.build(change_plan, result)

    assert paths.markdown_path.exists()
    payload = json.loads(paths.json_path.read_text(encoding="utf-8"))
    assert payload["result"]["status"] == "dry_run"
    markdown = paths.markdown_path.read_text(encoding="utf-8")
    assert "plan_id: plan-demo" in markdown
    assert "manual_review_required: True" in markdown
