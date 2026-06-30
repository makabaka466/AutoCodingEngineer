from pathlib import Path

from app.core.models.ranked_file import RankedFile
from app.core.models.task import Task
from app.modules.scope_analyzer.service import ScopeAnalyzerService
from app.modules.task_analyzer.service import TaskAnalyzerService


def test_scope_analyzer_produces_allowed_and_forbidden_changes(tmp_path: Path):
    task = Task(
        description="修复上传接口中 IOT 表成功但 testMod 表缺失的问题",
        project_path=tmp_path,
    )
    ranked_files = [
        RankedFile(
            path="src/upload_service.py",
            score=0.95,
            reason="keyword hit",
            matched_keywords=["upload"],
            matched_lines=[],
            match_type=["filename"],
            file_type=".py",
        )
    ]
    analysis = TaskAnalyzerService().analyze(task, ranked_files)

    scope = ScopeAnalyzerService().analyze(task, analysis, ranked_files)

    assert scope.allowed_changes
    assert scope.forbidden_changes
    assert scope.protected_logic
    assert scope.regression_test_suggestions
