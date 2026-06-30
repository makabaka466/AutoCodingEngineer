from pathlib import Path

from app.tools.command_guard import CommandGuard


def test_command_guard_allows_whitelisted_python_and_build_commands(tmp_path: Path):
    guard = CommandGuard(tmp_path)

    allowed_commands = [
        ["python", "-m", "pytest", "-v"],
        ["python", "-m", "ruff", "check", "."],
        ["dotnet", "build"],
        ["dotnet", "test"],
        ["npm", "test"],
        ["npm", "run", "lint"],
        ["npm", "run", "typecheck"],
    ]

    for command in allowed_commands:
        result = guard.validate(command, cwd=tmp_path)
        assert result.allowed is True


def test_command_guard_blocks_dangerous_commands(tmp_path: Path):
    guard = CommandGuard(tmp_path)

    blocked_commands = [
        ["rm", "-rf", "."],
        ["Remove-Item", "-Recurse", "."],
        ["sqlcmd", "DROP TABLE users"],
        ["npm", "publish"],
        ["dotnet", "publish"],
    ]

    for command in blocked_commands:
        result = guard.validate(command, cwd=tmp_path)
        assert result.allowed is False
        assert result.errors


def test_command_guard_blocks_shell_chaining_and_redirection(tmp_path: Path):
    guard = CommandGuard(tmp_path)

    blocked_commands = [
        ["python", "-m", "pytest", "&&", "python", "-m", "ruff", "check", "."],
        ["python", "-m", "pytest", "|", "more"],
        ["python", "-m", "pytest", ">", "out.txt"],
    ]

    for command in blocked_commands:
        result = guard.validate(command, cwd=tmp_path)
        assert result.allowed is False


def test_command_guard_blocks_project_external_script(tmp_path: Path):
    guard = CommandGuard(tmp_path)
    outside = tmp_path.parent / "script.py"
    outside.write_text("print('outside')", encoding="utf-8")

    result = guard.validate(["python", str(outside)], cwd=tmp_path)

    assert result.allowed is False
