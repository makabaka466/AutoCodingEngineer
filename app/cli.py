"""CLI entrypoint module."""

from pathlib import Path

import typer

from app.config import get_settings
from app.pipelines.analysis_pipeline import AnalysisPipeline

app = typer.Typer(help="Analyze local repositories and generate structured task reports.")
PROJECT_PATH_OPTION = typer.Option(..., "--project-path", exists=True, file_okay=False)
TASK_OPTION = typer.Option(..., "--task")
TOP_K_OPTION = typer.Option(None, "--top-k", min=1)
CONTEXT_LINES_OPTION = typer.Option(None, "--context-lines", min=0)
OUTPUT_DIR_OPTION = typer.Option(None, "--output-dir")
INCLUDE_SNIPPETS_OPTION = typer.Option(True, "--include-snippets/--no-snippets")


@app.command()
def main(
    project_path: Path = PROJECT_PATH_OPTION,
    task: str = TASK_OPTION,
    top_k: int | None = TOP_K_OPTION,
    context_lines: int | None = CONTEXT_LINES_OPTION,
    output_dir: Path | None = OUTPUT_DIR_OPTION,
    include_snippets: bool = INCLUDE_SNIPPETS_OPTION,
) -> None:
    """Run the analysis pipeline and print output file paths."""
    settings = get_settings()
    if top_k is not None:
        settings.top_k = top_k
    if context_lines is not None:
        settings.context_lines = context_lines
    if output_dir is not None:
        settings.output_dir = output_dir
    settings.include_snippets = include_snippets

    result = AnalysisPipeline().run(description=task, project_path=project_path)
    typer.echo("Analysis complete:")
    typer.echo(f"Markdown report: {result.report_paths.markdown_path}")
    typer.echo(f"JSON output: {result.report_paths.json_path}")


if __name__ == "__main__":
    app()
