from pathlib import Path

from typer.testing import CliRunner

from app.cli import app


def test_cli_mode_test_runs_verification(tmp_path: Path):
    test_file = tmp_path / "tests" / "test_demo.py"
    (tmp_path / "pyproject.toml").write_text(
        "[project]\nname='demo'\n[project.optional-dependencies]\ndev=['pytest']\n",
        encoding="utf-8",
    )
    (tmp_path / "tests").mkdir()
    test_file.write_text("def test_demo():\n    assert True\n", encoding="utf-8")

    result = CliRunner().invoke(
        app,
        [
            "--project-path",
            str(tmp_path),
            "--mode",
            "test",
        ],
    )

    assert result.exit_code == 0
    assert "Test verification completed." in result.stdout


def test_cli_mode_test_accepts_manual_test_command(tmp_path: Path):
    test_file = tmp_path / "tests" / "test_demo.py"
    (tmp_path / "pyproject.toml").write_text("[project]\nname='demo'\n", encoding="utf-8")
    (tmp_path / "tests").mkdir()
    test_file.write_text("def test_demo():\n    assert True\n", encoding="utf-8")

    result = CliRunner().invoke(
        app,
        [
            "--project-path",
            str(tmp_path),
            "--mode",
            "test",
            "--test-command",
            "python -m pytest -v",
        ],
    )

    assert result.exit_code == 0


def test_cli_mode_test_rejects_when_no_test_commands_available(tmp_path: Path):
    (tmp_path / "notes.txt").write_text("demo", encoding="utf-8")

    result = CliRunner().invoke(
        app,
        [
            "--project-path",
            str(tmp_path),
            "--mode",
            "test",
        ],
    )

    assert result.exit_code != 0
