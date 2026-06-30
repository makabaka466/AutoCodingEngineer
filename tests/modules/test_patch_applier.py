from pathlib import Path

from app.core.models.change_models import PatchOperation, PatchPlan
from app.modules.patch_applier.service import PatchApplierService


def test_patch_applier_dry_run_does_not_write_file(tmp_path: Path):
    target = tmp_path / "demo.txt"
    target.write_text("hello old world", encoding="utf-8")

    plan = PatchPlan(
        change_plan=None,
        operations=[
            PatchOperation(
                file_path=str(target),
                operation_type="replace",
                target_hint="replace greeting",
                old_text="old",
                new_text="new",
                reason="demo",
            )
        ],
        dry_run=True,
    )

    result = PatchApplierService(tmp_path).apply(plan, apply_changes=False)

    assert result.applied is False
    assert target.read_text(encoding="utf-8") == "hello old world"


def test_patch_applier_replace_requires_unique_match(tmp_path: Path):
    target = tmp_path / "demo.txt"
    target.write_text("old old", encoding="utf-8")

    plan = PatchPlan(
        change_plan=None,
        operations=[
            PatchOperation(
                file_path=str(target),
                operation_type="replace",
                target_hint="replace duplicated old text",
                old_text="old",
                new_text="new",
                reason="demo",
            )
        ],
        dry_run=False,
    )

    result = PatchApplierService(tmp_path).apply(plan, apply_changes=True)

    assert result.applied is False
    assert result.failed_operations


def test_patch_applier_apply_creates_backup_and_writes_file(tmp_path: Path):
    target = tmp_path / "demo.txt"
    target.write_text("hello old world", encoding="utf-8")

    plan = PatchPlan(
        change_plan=None,
        operations=[
            PatchOperation(
                file_path=str(target),
                operation_type="replace",
                target_hint="replace old text",
                old_text="old",
                new_text="new",
                reason="demo",
            )
        ],
        dry_run=False,
    )

    result = PatchApplierService(tmp_path).apply(plan, apply_changes=True)

    assert result.applied is True
    assert result.backup_id is not None
    assert target.read_text(encoding="utf-8") == "hello new world"
