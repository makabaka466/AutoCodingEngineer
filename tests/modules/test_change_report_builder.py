from app.modules.change_report_builder.service import ChangeReportBuilderService


def test_change_report_builder_writes_markdown_and_json(
    tmp_path,
    sample_task,
    sample_analysis,
    sample_scope,
):
    service = ChangeReportBuilderService(output_root=tmp_path / "outputs")

    report_paths = service.build(
        task=sample_task,
        change_goal="受控修改上传逻辑",
        mode="dry-run",
        changed_files=["src/upload_service.py"],
        operations_summary=["append TODO note"],
        diff_summary="+ TODO: controlled change placeholder",
        protected_logic=sample_scope.protected_logic,
        warnings=["命中保护逻辑，需要人工确认"],
        backup_id="20260630-120000",
    )

    assert report_paths.markdown_path.exists()
    assert report_paths.json_path.exists()
