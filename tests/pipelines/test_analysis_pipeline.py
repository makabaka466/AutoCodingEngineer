from pathlib import Path

from app.pipelines.analysis_pipeline import AnalysisPipeline


def test_analysis_pipeline_runs_end_to_end(sample_repo_path: Path):
    pipeline = AnalysisPipeline()
    result = pipeline.run(
        description="修复上传接口中 IOT 表成功但 testMod 表缺失的问题",
        project_path=sample_repo_path,
    )

    assert result.analysis.task_type == "bug_fix"
    assert result.analysis.related_files
    assert result.report_paths.json_path.exists()
