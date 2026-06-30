from app.core.models.analysis_result import AnalysisResult
from app.core.models.project_summary import ProjectSummary
from app.core.models.ranked_file import RankedFile
from app.core.models.task import Task
from app.modules.llm_task_analyzer.service import LLMTaskAnalyzerService

VALID_LLM_RESPONSE = (
    '{"summary":"llm summary","task_type":"bug_fix","task_type_reason":"llm",'
    '"possible_root_causes":["a"],"suggested_solution_plan":["b"],'
    '"affected_modules":["upload"],"required_resources":["logs"],'
    '"risks":["risk"],"uncertainties":["uncertain"],'
    '"need_human_confirmation":true}'
)


def test_llm_task_analyzer_parses_valid_json(tmp_path):
    task = Task(description="修复上传接口异常", project_path=tmp_path)
    summary = ProjectSummary(
        root_path=tmp_path,
        project_type="python",
        total_files=1,
        key_directories=[],
        key_files=[],
        detected_languages=["python"],
        structure_summary="src/upload.py",
        ignored_paths=[],
    )
    analysis = AnalysisResult(
        task_type="bug_fix",
        task_type_reason="rule",
        task_summary="rule summary",
        related_files=[
            RankedFile(
                path="src/upload.py",
                score=0.9,
                reason="demo",
                file_type=".py",
            )
        ],
        risk_level="medium",
    )

    class FakeClient:
        def generate(self, prompt: str):
            class Result:
                success = True
                output_text = VALID_LLM_RESPONSE
                error_message = None

            return Result()

    result = LLMTaskAnalyzerService(client=FakeClient()).analyze(task, analysis, summary)

    assert result.success is True
    assert result.summary == "llm summary"


def test_llm_task_analyzer_falls_back_on_invalid_json(tmp_path):
    task = Task(description="修复上传接口异常", project_path=tmp_path)
    summary = ProjectSummary(
        root_path=tmp_path,
        project_type="python",
        total_files=1,
        key_directories=[],
        key_files=[],
        detected_languages=["python"],
        structure_summary="src/upload.py",
        ignored_paths=[],
    )
    analysis = AnalysisResult(
        task_type="bug_fix",
        task_type_reason="rule",
        task_summary="rule summary",
        related_files=[],
        risk_level="medium",
    )

    class FakeClient:
        def generate(self, prompt: str):
            class Result:
                success = True
                output_text = "not-json"
                error_message = None

            return Result()

    result = LLMTaskAnalyzerService(client=FakeClient()).analyze(task, analysis, summary)

    assert result.success is False
    assert result.error_message
