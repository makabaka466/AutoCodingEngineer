from app.modules.change_plan_builder.service import ChangePlanBuilderService


def test_change_plan_builder_derives_allowed_files(
    sample_task,
    sample_summary,
    sample_analysis,
    sample_scope,
):
    from app.core.models.report import PipelineResult, ReportPaths

    pipeline_result = PipelineResult(
        task=sample_task,
        project_summary=sample_summary,
        analysis=sample_analysis,
        scope_control=sample_scope,
        report_paths=ReportPaths(
            json_path=sample_task.project_path / "a.json",
            markdown_path=sample_task.project_path / "a.md",
        ),
    )

    plan = ChangePlanBuilderService().build(pipeline_result)

    assert "src/upload_service.py" in plan.allowed_files
    assert plan.blocked is False


def test_change_plan_builder_adds_warning_for_high_risk(
    sample_task,
    sample_summary,
    sample_analysis,
    sample_scope,
):
    from app.core.models.report import PipelineResult, ReportPaths

    sample_analysis.risk_level = "high"
    pipeline_result = PipelineResult(
        task=sample_task,
        project_summary=sample_summary,
        analysis=sample_analysis,
        scope_control=sample_scope,
        report_paths=ReportPaths(
            json_path=sample_task.project_path / "a.json",
            markdown_path=sample_task.project_path / "a.md",
        ),
    )

    plan = ChangePlanBuilderService().build(pipeline_result)

    assert any("High-risk" in item for item in plan.warnings)


def test_change_plan_builder_blocks_when_no_allowed_files(
    sample_task,
    sample_summary,
    sample_analysis,
    sample_scope,
):
    from app.core.models.report import PipelineResult, ReportPaths

    sample_analysis.related_files = []
    pipeline_result = PipelineResult(
        task=sample_task,
        project_summary=sample_summary,
        analysis=sample_analysis,
        scope_control=sample_scope,
        report_paths=ReportPaths(
            json_path=sample_task.project_path / "a.json",
            markdown_path=sample_task.project_path / "a.md",
        ),
    )

    plan = ChangePlanBuilderService().build(pipeline_result)

    assert plan.blocked is True
    assert plan.allowed_files == []
