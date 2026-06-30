"""CLI entrypoint module."""

import shlex
from pathlib import Path

import typer

from app.config import get_settings
from app.pipelines.analysis_pipeline import AnalysisPipeline
from app.pipelines.change_pipeline import ChangePipeline
from app.pipelines.test_pipeline import TestPipeline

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
RUN_TESTS_OPTION = typer.Option(False, "--run-tests")
SKIP_TESTS_OPTION = typer.Option(False, "--skip-tests")
TEST_TIMEOUT_OPTION = typer.Option(120, "--test-timeout", min=1)
TEST_COMMAND_OPTION = typer.Option([], "--test-command")
LLM_OPTION = typer.Option(False, "--llm")
NO_LLM_OPTION = typer.Option(False, "--no-llm")
OLLAMA_MODEL_OPTION = typer.Option(None, "--ollama-model")
OLLAMA_BASE_URL_OPTION = typer.Option(None, "--ollama-base-url")


def _parse_test_commands(raw_commands: list[str]) -> list[list[str]]:
    return [shlex.split(item) for item in raw_commands if item.strip()]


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
    run_tests: bool = RUN_TESTS_OPTION,
    skip_tests: bool = SKIP_TESTS_OPTION,
    test_timeout: int = TEST_TIMEOUT_OPTION,
    test_command: list[str] = TEST_COMMAND_OPTION,
    llm: bool = LLM_OPTION,
    no_llm: bool = NO_LLM_OPTION,
    ollama_model: str | None = OLLAMA_MODEL_OPTION,
    ollama_base_url: str | None = OLLAMA_BASE_URL_OPTION,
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
    if ollama_model is not None:
        settings.ollama_model = ollama_model
    if ollama_base_url is not None:
        settings.ollama_base_url = ollama_base_url
    manual_test_commands = _parse_test_commands(test_command)
    llm_enabled = settings.llm_enabled
    if llm:
        llm_enabled = True
    if no_llm:
        llm_enabled = False

    if mode == "analyze":
        if not task:
            raise typer.BadParameter("分析模式必须提供 --task")
        result = AnalysisPipeline().run(
            description=task,
            project_path=project_path,
            llm_enabled=llm_enabled,
        )
        typer.echo("分析完成：")
        typer.echo(f"Markdown 报告：{result.report_paths.markdown_path}")
        typer.echo(f"JSON 结果：{result.report_paths.json_path}")
        return

    if mode == "test":
        result = TestPipeline().run(
            project_path=project_path,
            manual_commands=manual_test_commands or None,
            timeout_seconds=test_timeout,
        )
        if result.test_run_result.total_commands == 0:
            typer.echo("未生成可执行的安全测试命令，请检查项目类型或手动传入 --test-command")
            raise typer.Exit(code=2)
        typer.echo("测试验证完成：")
        typer.echo(f"Markdown 报告：{result.report_markdown_path}")
        typer.echo(f"JSON 结果：{result.report_json_path}")
        typer.echo(f"通过状态：{result.test_run_result.passed}")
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
        run_tests=run_tests,
        skip_tests=skip_tests,
        test_timeout=test_timeout,
        test_commands=manual_test_commands or None,
    )
    candidate_count = len(result.change_plan.candidate_files) if result.change_plan else 0
    operation_count = len(result.patch_plan.operations) if result.patch_plan else 0
    typer.echo("修改计划已生成：")
    typer.echo(f"候选文件数：{candidate_count}")
    typer.echo(f"补丁操作数：{operation_count}")
    if result.test_pipeline_result is not None:
        typer.echo(f"测试是否通过：{result.test_pipeline_result.test_run_result.passed}")
        typer.echo(f"测试报告：{result.test_pipeline_result.report_markdown_path}")
