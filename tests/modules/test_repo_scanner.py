from pathlib import Path

from app.modules.repo_scanner.service import RepoScannerService


def test_repo_scanner_summarizes_key_files(tmp_path: Path):
    (tmp_path / "src").mkdir()
    (tmp_path / "node_modules").mkdir()
    (tmp_path / "src" / "upload_service.py").write_text(
        "def upload():\n    pass\n",
        encoding="utf-8",
    )
    (tmp_path / "README.md").write_text("# demo\n", encoding="utf-8")

    service = RepoScannerService()
    summary = service.scan(tmp_path)

    assert summary.total_files == 2
    assert "python" in summary.detected_languages
    assert "node_modules" in summary.ignored_paths
    assert any(path.endswith("upload_service.py") for path in summary.key_files)
