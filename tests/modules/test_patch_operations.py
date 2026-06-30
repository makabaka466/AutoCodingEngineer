from pathlib import Path

from app.core.models.change_models import PatchOperation, PatchPlan
from app.modules.patch_applier.service import PatchApplierService


def test_patch_applier_insert_before_unique_match(tmp_path: Path):
    target = tmp_path / "demo.txt"
    target.write_text("alpha\nreturn result\nomega\n", encoding="utf-8")
    plan = PatchPlan(
        change_plan=None,
        operations=[
            PatchOperation(
                file_path=str(target),
                operation_type="insert_before",
                target_hint="return result",
                new_text="logger.info('before')\n",
                reason="add log",
            )
        ],
        dry_run=False,
    )

    result = PatchApplierService(tmp_path).apply(plan, apply_changes=True)

    assert result.applied is True
    assert "logger.info('before')" in target.read_text(encoding="utf-8")


def test_patch_applier_insert_after_unique_match(tmp_path: Path):
    target = tmp_path / "demo.txt"
    target.write_text("validate_param(param)\nreturn result\n", encoding="utf-8")
    plan = PatchPlan(
        change_plan=None,
        operations=[
            PatchOperation(
                file_path=str(target),
                operation_type="insert_after",
                target_hint="validate_param(param)",
                new_text="\nlogger.info('validated')",
                reason="add log",
            )
        ],
        dry_run=False,
    )

    result = PatchApplierService(tmp_path).apply(plan, apply_changes=True)

    assert result.applied is True
    assert "logger.info('validated')" in target.read_text(encoding="utf-8")


def test_patch_applier_create_file_rejects_existing_file(tmp_path: Path):
    target = tmp_path / "demo.txt"
    target.write_text("existing", encoding="utf-8")
    plan = PatchPlan(
        change_plan=None,
        operations=[
            PatchOperation(
                file_path=str(target),
                operation_type="create_file",
                target_hint="",
                new_text="new file",
                reason="demo",
            )
        ],
        dry_run=False,
    )

    result = PatchApplierService(tmp_path).apply(plan, apply_changes=True)

    assert result.applied is False
    assert result.failed_operations
