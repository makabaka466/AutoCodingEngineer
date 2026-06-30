from pathlib import Path

import pytest

from app.core.models.analysis_result import AnalysisResult, ScopeControl
from app.core.models.project_summary import ProjectSummary
from app.core.models.ranked_file import RankedFile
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
        total_files=3,
        key_directories=["controllers", "src"],
        key_files=[
            str(sample_repo_path / "controllers" / "microphone_controller.py"),
            str(sample_repo_path / "src" / "upload_service.py"),
            str(sample_repo_path / "README.md"),
        ],
        detected_languages=["python"],
        structure_summary="controllers/microphone_controller.py\nsrc/upload_service.py",
        ignored_paths=[],
    )


@pytest.fixture
def sample_analysis() -> AnalysisResult:
    return AnalysisResult(
        task_type="bug_fix",
        task_summary="修复上传链路中的部分写入缺失问题",
        related_files=[
            RankedFile(
                path="src/upload_service.py",
                score=0.95,
                reason="matched upload keyword",
                matched_keywords=["upload", "iot", "testmod"],
                file_type=".py",
            )
        ],
        possible_root_causes=["事务控制缺失"],
        solution_plan=["检查上传逻辑的一致性"],
        required_resources=["接口样例"],
        risk_level="medium",
        uncertainties=["未连接真实数据库"],
    )


@pytest.fixture
def sample_scope() -> ScopeControl:
    return ScopeControl(
        affected_scope=["上传接口"],
        allowed_changes=["内部事务处理逻辑"],
        forbidden_changes=["接口返回结构"],
        compatibility_requirements=["保持原有请求格式"],
        test_suggestions=["验证正常上传"],
        regression_test_suggestions=["验证其他上传接口不受影响"],
    )
