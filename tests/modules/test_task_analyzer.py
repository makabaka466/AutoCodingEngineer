from pathlib import Path

from app.core.models.ranked_file import RankedFile
from app.core.models.task import Task
from app.modules.task_analyzer.service import TaskAnalyzerService


def test_task_analyzer_marks_upload_issue_as_bug_fix(tmp_path: Path):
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

    assert analysis.task_type == "bug_fix"
    assert analysis.task_type_reason
    assert analysis.risk_level in {"medium", "high"}
    assert analysis.risk_reasons
    assert analysis.solution_plan
