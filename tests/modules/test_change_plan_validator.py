from app.core.models.change_plan_models import ChangePlan, ChangeTarget
from app.modules.change_plan_validator.service import ChangePlanValidatorService


def test_change_plan_validator_accepts_valid_plan(sample_repo_path):
    plan = ChangePlan(
        task_id="task-demo",
        task_description="demo",
        repo_path=str(sample_repo_path),
        summary="demo",
        plan_id="plan-demo",
        allowed_files=["src/upload_service.py"],
        protected_files=[],
        targets=[
            ChangeTarget(
                path="src/upload_service.py",
                reason="match",
                edit_intent="fix_bug",
                allowed_operations=["read", "update"],
                risk_level="medium",
            )
        ],
    )

    result = ChangePlanValidatorService().validate(plan)

    assert result.valid is True
    assert result.blocked is False


def test_change_plan_validator_blocks_on_conflicts_and_invalid_values(sample_repo_path):
    plan = ChangePlan(
        task_id="task-demo",
        task_description="demo",
        repo_path=str(sample_repo_path),
        summary="demo",
        plan_id="plan-demo",
        allowed_files=[".git/config", "src/upload_service.py"],
        protected_files=["src/upload_service.py"],
        targets=[
            ChangeTarget(
                path="src/upload_service.py",
                reason="match",
                edit_intent="fix_bug",
                allowed_operations=["explode"],
                risk_level="extreme",
            )
        ],
        blocked=True,
    )

    result = ChangePlanValidatorService().validate(plan)

    assert result.valid is False
    assert result.blocked is True
    assert result.errors


def test_change_plan_validator_requires_reasons_for_blocked_and_manual_review(sample_repo_path):
    plan = ChangePlan(
        task_id="task-demo",
        task_description="demo",
        repo_path=str(sample_repo_path),
        summary="demo",
        plan_id="plan-demo",
        allowed_files=["src/upload_service.py"],
        targets=[
            ChangeTarget(
                path="src/upload_service.py",
                reason="match",
                edit_intent="fix_bug",
                allowed_operations=["read", "update"],
                risk_level="medium",
            )
        ],
        blocked=True,
        manual_review_required=True,
    )

    result = ChangePlanValidatorService().validate(plan)

    assert result.valid is False
    assert any("blocked" in item.lower() for item in result.errors)
    assert any("manual_review_required" in item for item in result.errors)
