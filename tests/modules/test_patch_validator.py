from pathlib import Path

from app.core.models.change_models import PatchOperation
from app.modules.patch_validator.service import PatchValidatorService


def test_patch_validator_rejects_missing_target_hint_for_insert_before(tmp_path: Path):
    validator = PatchValidatorService(project_path=tmp_path)
    operation = PatchOperation(
        file_path="demo.txt",
        operation_type="insert_before",
        target_hint="",
        new_text="hello",
        reason="demo",
    )

    result = validator.validate_operation(operation)

    assert result.passed is False
    assert result.errors


def test_patch_validator_rejects_empty_append_text(tmp_path: Path):
    validator = PatchValidatorService(project_path=tmp_path)
    operation = PatchOperation(
        file_path="demo.txt",
        operation_type="append",
        target_hint="",
        new_text="",
        reason="demo",
    )

    result = validator.validate_operation(operation)

    assert result.passed is False
    assert result.errors
