import shutil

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


def test_change_pipeline_can_run_tests_after_apply(sample_repo_path, tmp_path):
    project_copy = tmp_path / "repo"
    test_file = project_copy / "tests" / "test_demo.py"
    shutil.copytree(sample_repo_path, project_copy)
    (project_copy / "pyproject.toml").write_text(
        "[project]\nname='demo'\n[project.optional-dependencies]\ndev=['pytest']\n",
        encoding="utf-8",
    )
    (project_copy / "tests").mkdir()
    test_file.write_text("def test_demo():\n    assert True\n", encoding="utf-8")

    pipeline = ChangePipeline()
    result = pipeline.run(
        project_path=project_copy,
        task_description="修复上传接口中 IOT 表成功但 testMod 表缺失的问题",
        mode="apply-change",
        dry_run=False,
        apply_changes=True,
        yes=True,
        run_tests=True,
        test_timeout=30,
    )

    assert result.patch_apply_result is not None
    assert result.test_pipeline_result is not None
    assert result.change_report_paths is not None
    change_report_json = result.change_report_paths.json_path.read_text(encoding="utf-8")
    assert "test_summary" in change_report_json
