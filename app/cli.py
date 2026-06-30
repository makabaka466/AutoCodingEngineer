"""CLI entrypoint module."""

from pathlib import Path

import typer

from app.config import get_settings
from app.pipelines.analysis_pipeline import AnalysisPipeline
from app.pipelines.change_pipeline import ChangePipeline

app = typer.Typer(help="Analyze local repositories and generate structured task reports.")
PROJECT_PATH_OPTION = typer.Option(..., "--project-path", exists=True, file_okay=False)
TASK_OPTION = typer.Option("", "--task")
TOP_K_OPTION = typer.Option(None, "--top-k", min=1)
CONTEXT_LINES_OPTION = typer.Option(None, "--context-lines", min=0)
OUTPUT_DIR_OPTION = typer.Option(None, "--output-dir")
INCLUDE_SNIPPETS_OPTION = typer.Option(True, "--include-snippets/--no-snippets")
MODE_OPTION = typer.Option("analyze", "--mode")
DRY_RUN_OPTION = typer.Option(False, "--dry-run")
APPLY_OPTION = typer.Option(False, "--apply")
ANALYSIS_JSON_OPTION = typer.Option(None, "--analysis-json")


@app.command()
def main(
    project_path: Path = PROJECT_PATH_OPTION,
    task: str = TASK_OPTION,
    top_k: int | None = TOP_K_OPTION,
    context_lines: int | None = CONTEXT_LINES_OPTION,
    output_dir: Path | None = OUTPUT_DIR_OPTION,
    include_snippets: bool = INCLUDE_SNIPPETS_OPTION,
    mode: str = MODE_OPTION,
    dry_run: bool = DRY_RUN_OPTION,
    apply: bool = APPLY_OPTION,
    analysis_json: Path | None = ANALYSIS_JSON_OPTION,
) -> None:
    """Run the requested workflow and print output file paths."""
    settings = get_settings()
    if top_k is not None:
        settings.top_k = top_k
    if context_lines is not None:
        settings.context_lines = context_lines
    if output_dir is not None:
        settings.output_dir = output_dir
    settings.include_snippets = include_snippets

    if mode == "analyze":
        if not task:
            raise typer.BadParameter("Analyze mode requires --task")
        result = AnalysisPipeline().run(description=task, project_path=project_path)
        typer.echo("Analysis complete:")
        typer.echo(f"Markdown report: {result.report_paths.markdown_path}")
        typer.echo(f"JSON output: {result.report_paths.json_path}")
        return

    if mode == "apply-change" and not apply:
        typer.echo("apply-change requires --apply before writing files")
        raise typer.Exit(code=2)

    if not task and analysis_json is None:
        raise typer.BadParameter("Change modes require --task or --analysis-json")

    result = ChangePipeline().run(
        project_path=project_path,
        task_description=task,
        mode=mode,
        dry_run=True if mode == "plan-change" else dry_run,
        apply_changes=apply,
        analysis_json=analysis_json,
    )
    candidate_count = len(result.change_plan.candidate_files) if result.change_plan else 0
    operation_count = len(result.patch_plan.operations) if result.patch_plan else 0
    typer.echo("Change plan generated:")
    typer.echo(f"Candidate files: {candidate_count}")
    typer.echo(f"Patch operations: {operation_count}")


if __name__ == "__main__":
    app()
