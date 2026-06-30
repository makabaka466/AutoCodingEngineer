from pathlib import Path

from app.modules.task_intake.service import TaskIntakeService


def test_task_intake_builds_normalized_task(tmp_path: Path):
    project_path = tmp_path / "demo"
    project_path.mkdir()

    service = TaskIntakeService()
    task = service.build_task(
        description="修复上传接口中 IOT 表成功但 testMod 表缺失的问题",
        project_path=project_path,
        focus_files=["UploadService.cs"],
        focus_modules=["upload"],
    )

    assert task.description.startswith("修复上传接口")
    assert task.project_path == project_path.resolve()
    assert task.focus_files == ["UploadService.cs"]
    assert task.focus_modules == ["upload"]
