from app.core.models.repair_models import FailureContext
from app.modules.failure_analyzer.service import FailureAnalyzerService


def test_failure_analyzer_blocks_guard_blocked_repairs():
    context = FailureContext(
        project_path="demo",
        failed_commands=["python -m pytest -v"],
        failure_categories=["guard_blocked"],
    )

    result = FailureAnalyzerService().analyze(context)

    assert result.can_auto_repair is False
    assert result.need_human_confirmation is True
    assert "command guard" in " ".join(result.auto_repair_block_reasons).lower()


def test_failure_analyzer_blocks_missing_command_repairs():
    context = FailureContext(
        project_path="demo",
        failed_commands=["python -m pytest -v"],
        failure_categories=["command_not_found"],
    )

    result = FailureAnalyzerService().analyze(context)

    assert result.can_auto_repair is False
    assert any("install" in item.lower() for item in result.suggested_actions)


def test_failure_analyzer_allows_low_risk_lint_repairs():
    context = FailureContext(
        project_path="demo",
        failed_commands=["python -m ruff check ."],
        failure_categories=["lint_failed"],
        changed_files=["app/demo.py"],
        stderr_preview="F401 imported but unused",
    )

    result = FailureAnalyzerService().analyze(context)

    assert result.can_auto_repair is True
    assert result.is_related_to_current_change is True
    assert result.need_human_confirmation is False


def test_failure_analyzer_blocks_timeout_repairs():
    context = FailureContext(
        project_path="demo",
        failed_commands=["python -m pytest -v"],
        failure_categories=["timeout"],
        stderr_preview="command timed out",
    )

    result = FailureAnalyzerService().analyze(context)

    assert result.can_auto_repair is False
    assert any("timeout" in item.lower() for item in result.auto_repair_block_reasons)


def test_failure_analyzer_falls_back_when_llm_response_is_invalid():
    class FakeClient:
        def generate(self, prompt: str):
            class Result:
                success = True
                output_text = "not-json"
                error_message = None

            return Result()

    context = FailureContext(
        project_path="demo",
        failed_commands=["python -m pytest -v"],
        failure_categories=["test_failed"],
        changed_files=["app/demo.py"],
    )

    result = FailureAnalyzerService(client=FakeClient()).analyze(context, llm_enabled=True)

    assert result.can_auto_repair is False
    assert result.llm_used is False
    assert result.llm_error_message
