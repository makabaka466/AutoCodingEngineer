from app.modules.change_planner.service import ChangePlannerService
from app.modules.diff_guard.service import DiffGuardService


def test_diff_guard_marks_protected_or_forbidden_changes(
    sample_task,
    sample_analysis,
    sample_scope,
):
    change_plan = ChangePlannerService().build(
        task=sample_task,
        analysis=sample_analysis,
        scope_control=sample_scope,
    )

    guard_result = DiffGuardService().evaluate(
        change_plan=change_plan,
        changed_files=["src/upload_service.py", "config/appsettings.json"],
        diff_text="+ connectionString = prod\n+ Upload logic updated\n",
    )

    assert guard_result.changed_files
    assert guard_result.protected_files_changed or guard_result.warnings
