from app.modules.change_planner.service import ChangePlannerService
from app.modules.diff_guard.service import DiffGuardService


def test_diff_guard_detects_changed_file_count_limit(
    sample_task,
    sample_analysis,
    sample_scope,
):
    change_plan = ChangePlannerService().build(
        task=sample_task,
        analysis=sample_analysis,
        scope_control=sample_scope,
    )
    result = DiffGuardService().evaluate(
        change_plan=change_plan,
        changed_files=["src/upload_service.py", "config/appsettings.json", "README.md", "extra.py"],
        diff_text="+ line1\n+ line2\n",
        max_changed_files=3,
        max_diff_lines=120,
    )

    assert result.errors or result.warnings


def test_diff_guard_detects_signature_change_warning(
    sample_task,
    sample_analysis,
    sample_scope,
):
    change_plan = ChangePlannerService().build(
        task=sample_task,
        analysis=sample_analysis,
        scope_control=sample_scope,
    )
    diff_text = (
        "+ def upload_microphone_test_result("
        "device_id: str, payload: dict, extra: str):\n"
    )
    result = DiffGuardService().evaluate(
        change_plan=change_plan,
        changed_files=["src/upload_service.py"],
        diff_text=diff_text,
        max_changed_files=3,
        max_diff_lines=120,
    )

    assert result.warnings
