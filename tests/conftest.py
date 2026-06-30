from pathlib import Path

import pytest

from app.core.models.analysis_result import AnalysisResult, ScopeControl
from app.core.models.project_summary import ProjectSummary
from app.core.models.ranked_file import MatchedLine, RankedFile
from app.core.models.task import Task


@pytest.fixture
def sample_repo_path() -> Path:
    return Path(__file__).parent / "fixtures" / "sample_repo"


@pytest.fixture
def sample_task(sample_repo_path: Path) -> Task:
    return Task(
        description="修复上传接口中 IOT 表成功但 testMod 表缺失的问题",
        project_path=sample_repo_path,
    )


@pytest.fixture
def sample_summary(sample_repo_path: Path) -> ProjectSummary:
    return ProjectSummary(
        root_path=sample_repo_path,
        project_type="python",
        total_files=4,
        key_directories=["config", "controllers", "src"],
        key_files=[
            str(sample_repo_path / "controllers" / "microphone_controller.py"),
            str(sample_repo_path / "src" / "upload_service.py"),
            str(sample_repo_path / "config" / "appsettings.json"),
            str(sample_repo_path / "README.md"),
        ],
        detected_languages=["python"],
        structure_summary=(
            "controllers/microphone_controller.py\n"
            "src/upload_service.py\n"
            "config/appsettings.json"
        ),
        ignored_paths=[],
    )


@pytest.fixture
def sample_analysis() -> AnalysisResult:
    return AnalysisResult(
        task_type="bug_fix",
        task_type_reason="任务描述包含“修复”“缺失”，且相关文件命中上传逻辑。",
        task_summary="修复上传链路中的部分写入缺失问题",
        related_files=[
            RankedFile(
                path="src/upload_service.py",
                score=0.95,
                reason="matched upload keyword",
                matched_keywords=["upload", "iot", "testmod"],
                matched_lines=[
                    MatchedLine(
                        line_no=1,
                        text="def upload_microphone_test_result(device_id: str, payload: dict):",
                    )
                ],
                match_type=["filename", "content"],
                file_type=".py",
            ),
            RankedFile(
                path="config/appsettings.json",
                score=0.62,
                reason="matched config evidence",
                matched_keywords=["connectionstring", "config"],
                matched_lines=[
                    MatchedLine(
                        line_no=2,
                        text=(
                            '"DefaultConnection": '
                            '"Server=prod-db;Database=auto;User Id=readonly;"'
                        ),
                    )
                ],
                match_type=["content"],
                file_type=".json",
            ),
        ],
        possible_root_causes=["事务控制缺失"],
        solution_plan=["检查上传逻辑的一致性"],
        required_resources=["接口样例"],
        risk_level="medium",
        risk_reasons=["任务涉及上传接口", "可能影响多处写入逻辑"],
        uncertainties=["未连接真实数据库"],
    )


@pytest.fixture
def sample_scope() -> ScopeControl:
    return ScopeControl(
        affected_scope=["上传接口"],
        allowed_changes=["内部事务处理逻辑"],
        forbidden_changes=["接口返回结构"],
        protected_logic=["接口兼容性保护"],
        compatibility_requirements=["保持原有请求格式"],
        test_suggestions=["验证正常上传"],
        regression_test_suggestions=["验证其他上传接口不受影响"],
    )
