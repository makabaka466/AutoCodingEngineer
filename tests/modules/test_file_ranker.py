from pathlib import Path

from app.core.models.project_summary import ProjectSummary
from app.core.models.task import Task
from app.modules.file_ranker.service import FileRankerService


def test_file_ranker_prioritizes_matching_upload_files(tmp_path: Path):
    upload_path = tmp_path / "src" / "upload_service.py"
    upload_path.parent.mkdir()
    upload_path.write_text(
        "def upload_microphone_test_result():\n"
        "    return 'iot testmod'\n",
        encoding="utf-8",
    )
    other_path = tmp_path / "src" / "report_builder.py"
    other_path.write_text("def build_report():\n    return 'report'\n", encoding="utf-8")

    task = Task(
        description="修复上传接口中 IOT 表成功但 testMod 表缺失的问题",
        project_path=tmp_path,
    )
    summary = ProjectSummary(
        root_path=tmp_path,
        project_type="python",
        total_files=2,
        key_directories=["src"],
        key_files=[str(upload_path), str(other_path)],
        detected_languages=["python"],
        structure_summary="src/upload_service.py",
        ignored_paths=[],
    )

    service = FileRankerService()
    ranked = service.rank(task, summary)

    assert ranked[0].path.endswith("upload_service.py")
    assert ranked[0].score > ranked[1].score
    assert "upload" in ranked[0].reason.lower()
    assert ranked[0].matched_keywords
    assert ranked[0].matched_lines
    assert ranked[0].matched_lines[0].line_no >= 1
    assert ranked[0].match_type
