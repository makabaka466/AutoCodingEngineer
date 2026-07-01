import json
from pathlib import Path

from app.modules.pr_description_builder.service import PRDescriptionBuilderService


def test_pr_description_builder_writes_markdown_and_json(tmp_path: Path) -> None:
    service = PRDescriptionBuilderService(output_root=tmp_path / "outputs")

    report_paths = service.build(
        task_description="Fix upload service transaction bug",
        branch_name="fix/upload-service-transaction-bug",
        commit_message="fix: upload-service-transaction-bug",
        changed_files=["src/upload_service.py"],
        tests_passed=True,
        change_summary="transaction flow tightened",
    )

    assert report_paths.markdown_path.exists()
    payload = json.loads(report_paths.json_path.read_text(encoding="utf-8"))
    assert payload["title"] == "fix: upload-service-transaction-bug"
