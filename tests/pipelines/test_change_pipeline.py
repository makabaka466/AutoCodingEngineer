from app.pipelines.change_pipeline import ChangePipeline


def test_change_pipeline_generates_dry_run_plan(sample_repo_path):
    pipeline = ChangePipeline()

    result = pipeline.run(
        project_path=sample_repo_path,
        task_description="修复上传接口中 IOT 表成功但 testMod 表缺失的问题",
        mode="plan-change",
        dry_run=True,
        apply_changes=False,
    )

    assert result.change_plan is not None
    assert result.patch_plan is not None
    assert result.patch_plan.dry_run is True


def test_change_pipeline_can_apply_with_explicit_flag(sample_repo_path):
    pipeline = ChangePipeline()

    result = pipeline.run(
        project_path=sample_repo_path,
        task_description="修复上传接口中 IOT 表成功但 testMod 表缺失的问题",
        mode="apply-change",
        dry_run=False,
        apply_changes=True,
    )

    assert result.patch_apply_result is not None
