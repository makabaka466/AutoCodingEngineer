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
YES_OPTION = typer.Option(False, "--yes")
ALLOW_PROTECTED_OPTION = typer.Option(False, "--allow-protected")
CONFIRM_TOKEN_OPTION = typer.Option("", "--confirm-token")
MAX_CHANGED_FILES_OPTION = typer.Option(3, "--max-changed-files", min=1)
MAX_DIFF_LINES_OPTION = typer.Option(120, "--max-diff-lines", min=1)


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
    yes: bool = YES_OPTION,
    allow_protected: bool = ALLOW_PROTECTED_OPTION,
    confirm_token: str = CONFIRM_TOKEN_OPTION,
    max_changed_files: int = MAX_CHANGED_FILES_OPTION,
    max_diff_lines: int = MAX_DIFF_LINES_OPTION,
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
            raise typer.BadParameter("分析模式必须提供 --task")
        result = AnalysisPipeline().run(description=task, project_path=project_path)
        typer.echo("分析完成：")
        typer.echo(f"Markdown 报告：{result.report_paths.markdown_path}")
        typer.echo(f"JSON 结果：{result.report_paths.json_path}")
        return

    if mode == "apply-change" and not apply:
        typer.echo("必须显式传入 --apply 才允许写入文件")
        raise typer.Exit(code=2)

    if not task and analysis_json is None:
        raise typer.BadParameter("变更模式必须提供 --task 或 --analysis-json")

    if mode == "apply-change" and not yes and not confirm_token:
        typer.echo("apply-change 需要 --yes 或 --confirm-token")
        raise typer.Exit(code=2)

    if mode == "apply-change" and allow_protected and not confirm_token:
        typer.echo("high protected 变更需要 --confirm-token")
        raise typer.Exit(code=2)

    result = ChangePipeline().run(
        project_path=project_path,
        task_description=task,
        mode=mode,
        dry_run=True if mode == "plan-change" else dry_run,
        apply_changes=apply,
        analysis_json=analysis_json,
        yes=yes,
        allow_protected=allow_protected,
        confirm_token=confirm_token,
        max_changed_files=max_changed_files,
        max_diff_lines=max_diff_lines,
    )
    candidate_count = len(result.change_plan.candidate_files) if result.change_plan else 0
    operation_count = len(result.patch_plan.operations) if result.patch_plan else 0
    typer.echo("修改计划已生成：")
    typer.echo(f"候选文件数：{candidate_count}")
    typer.echo(f"补丁操作数：{operation_count}")
