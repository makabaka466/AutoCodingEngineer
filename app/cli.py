"""CLI entrypoint module."""

from pathlib import Path

import typer

from app.pipelines.analysis_pipeline import AnalysisPipeline

app = typer.Typer(help="Analyze local repositories and generate structured task reports.")
PROJECT_PATH_OPTION = typer.Option(..., "--project-path", exists=True, file_okay=False)
TASK_OPTION = typer.Option(..., "--task")


@app.command()
def main(
    project_path: Path = PROJECT_PATH_OPTION,
    task: str = TASK_OPTION,
) -> None:
    """Run the analysis pipeline and print output file paths."""
    result = AnalysisPipeline().run(description=task, project_path=project_path)
    typer.echo("分析完成：")
    typer.echo(f"Markdown 报告：{result.report_paths.markdown_path}")
    typer.echo(f"JSON 结果：{result.report_paths.json_path}")


if __name__ == "__main__":
    app()
