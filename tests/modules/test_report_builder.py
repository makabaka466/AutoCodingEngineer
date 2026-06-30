from app.modules.report_builder.service import ReportBuilderService


def test_report_builder_writes_json_and_markdown(
    tmp_path,
    sample_task,
    sample_summary,
    sample_analysis,
    sample_scope,
):
    service = ReportBuilderService(output_root=tmp_path / "outputs")

    result = service.build(sample_task, sample_summary, sample_analysis, sample_scope)

    assert result.json_path.exists()
    assert result.markdown_path.exists()
    assert result.json_path.suffix == ".json"
    assert result.markdown_path.suffix == ".md"

    markdown_text = result.markdown_path.read_text(encoding="utf-8")
    json_text = result.json_path.read_text(encoding="utf-8")

    assert "# Task Analysis Report" in markdown_text
    assert "## 2. Task Type" in markdown_text
    assert "## 16. Uncertainties" in markdown_text
    assert "task_type_reason" in json_text
    assert "risk_reasons" in json_text
