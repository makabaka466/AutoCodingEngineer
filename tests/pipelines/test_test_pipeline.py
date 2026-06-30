from pathlib import Path

from app.pipelines.test_pipeline import TestPipeline


def test_test_pipeline_runs_end_to_end(tmp_path: Path):
    test_file = tmp_path / "tests" / "test_demo.py"
    (tmp_path / "pyproject.toml").write_text(
        "[project]\nname='demo'\n[project.optional-dependencies]\ndev=['pytest']\n",
        encoding="utf-8",
    )
    (tmp_path / "tests").mkdir()
    test_file.write_text("def test_demo():\n    assert True\n", encoding="utf-8")

    result = TestPipeline().run(project_path=tmp_path)

    assert result.test_plan.commands
    assert result.test_run_result.passed is True
    assert Path(result.report_markdown_path).exists()
    assert Path(result.report_json_path).exists()
    payload = Path(result.report_json_path).read_text(encoding="utf-8")
    assert "ci_summary" in payload
