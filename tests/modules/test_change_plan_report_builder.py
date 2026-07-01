import json
from pathlib import Path

from app.core.models.change_plan_models import ChangePlan, ChangePlanValidationResult, ChangeTarget
from app.modules.change_plan_report_builder.service import ChangePlanReportBuilderService


def test_change_plan_report_builder_writes_markdown_and_json(tmp_path: Path):
    plan = ChangePlan(
        plan_id="plan-demo",
        task_id="task-demo",
        task_description="demo",
        repo_path=str(tmp_path),
        summary="demo summary",
        task_type="bug_fix",
        task_type_reason="contains fix keywords",
        allowed_files=["src/demo.py"],
        protected_files=["config/appsettings.json"],
        targets=[
            ChangeTarget(
                path="src/demo.py",
                reason="ranked",
                edit_intent="fix_bug",
                allowed_operations=["read", "update"],
                risk_level="medium",
                confidence=0.9,
                evidence=["L1: demo"],
            )
        ],
        global_risk_level="medium",
        manual_review_required=True,
        manual_review_reasons=["pipeline file"],
        rollback_strategy="restore from backup",
        test_commands=["python -m pytest -v"],
    )
    validation = ChangePlanValidationResult(
        valid=True,
        blocked=False,
        manual_review_required=True,
        manual_review_reasons=["pipeline file"],
        normalized_allowed_files=["src/demo.py"],
        normalized_protected_files=["config/appsettings.json"],
        effective_targets=plan.targets,
    )

    report = ChangePlanReportBuilderService(output_root=tmp_path / "outputs").build(
        plan,
        validation,
    )

    assert Path(report.report_path).exists()
    payload = json.loads(Path(report.json_path).read_text(encoding="utf-8"))
    markdown = Path(report.report_path).read_text(encoding="utf-8")
    assert payload["plan"]["plan_id"] == "plan-demo"
    assert "回滚策略" in markdown
