"""Git command wrapper for bounded local workflow automation."""

from __future__ import annotations

import subprocess
from pathlib import Path

from app.core.models.git_models import GitChangedFile, GitDiffSummary, GitStatusSnapshot


class GitToolError(RuntimeError):
    """Raised when a git command cannot be completed."""


class GitTool:
    """Provide minimal and explicit git operations for workflow orchestration."""

    def is_git_repo(self, project_path: Path) -> bool:
        completed = self._run_git(
            project_path,
            ["rev-parse", "--is-inside-work-tree"],
            check=False,
        )
        return completed.returncode == 0 and completed.stdout.strip() == "true"

    def get_repo_root(self, project_path: Path) -> str | None:
        if not self.is_git_repo(project_path):
            return None
        completed = self._run_git(project_path, ["rev-parse", "--show-toplevel"])
        return completed.stdout.strip()

    def get_current_branch(self, project_path: Path) -> str | None:
        if not self.is_git_repo(project_path):
            return None
        completed = self._run_git(project_path, ["branch", "--show-current"])
        branch_name = completed.stdout.strip()
        return branch_name or None

    def get_status(self, project_path: Path) -> GitStatusSnapshot:
        if not self.is_git_repo(project_path):
            return GitStatusSnapshot(is_git_repo=False)

        repo_root = self.get_repo_root(project_path)
        branch_name = self.get_current_branch(project_path)
        completed = self._run_git(project_path, ["status", "--porcelain"])
        porcelain_lines = [line for line in completed.stdout.splitlines() if line.strip()]
        files = [self._parse_porcelain_line(line) for line in porcelain_lines]

        staged_files = sorted({item.path for item in files if item.staged and not item.untracked})
        unstaged_files = sorted(
            {item.path for item in files if item.modified and not item.untracked}
        )
        untracked_files = sorted({item.path for item in files if item.untracked})
        changed_files = sorted({item.path for item in files})

        return GitStatusSnapshot(
            is_git_repo=True,
            repo_root=repo_root,
            branch_name=branch_name,
            files=files,
            porcelain_lines=porcelain_lines,
            staged_files=staged_files,
            unstaged_files=unstaged_files,
            untracked_files=untracked_files,
            changed_files=changed_files,
            clean=not porcelain_lines,
        )

    def get_diff_summary(self, project_path: Path) -> GitDiffSummary:
        self._ensure_git_repo(project_path)
        stat_completed = self._run_git(project_path, ["diff", "--stat"])
        names_completed = self._run_git(project_path, ["diff", "--name-only"])
        file_paths = [line.strip() for line in names_completed.stdout.splitlines() if line.strip()]
        return GitDiffSummary(raw_stat=stat_completed.stdout.strip(), file_paths=file_paths)

    def get_diff_names(self, project_path: Path) -> list[str]:
        return self.get_diff_summary(project_path).file_paths

    def create_branch(self, project_path: Path, branch_name: str) -> str:
        self._ensure_git_repo(project_path)
        self._run_git(project_path, ["checkout", "-b", branch_name])
        return branch_name

    def stage_files(self, project_path: Path, files: list[str]) -> list[str]:
        self._ensure_git_repo(project_path)
        staged: list[str] = []
        for file_path in files:
            self._run_git(project_path, ["add", file_path])
            staged.append(file_path)
        return staged

    def commit(self, project_path: Path, message: str) -> str:
        self._ensure_git_repo(project_path)
        self._run_git(project_path, ["commit", "-m", message])
        return self.get_head_sha(project_path)

    def get_head_sha(self, project_path: Path) -> str:
        self._ensure_git_repo(project_path)
        completed = self._run_git(project_path, ["rev-parse", "HEAD"])
        return completed.stdout.strip()

    def _ensure_git_repo(self, project_path: Path) -> None:
        if not self.is_git_repo(project_path):
            raise GitToolError(f"Not a git repository: {project_path}")

    def _run_git(
        self,
        project_path: Path,
        args: list[str],
        check: bool = True,
    ) -> subprocess.CompletedProcess[str]:
        completed = subprocess.run(
            ["git", *args],
            cwd=project_path.resolve(),
            capture_output=True,
            text=True,
            shell=False,
            check=False,
        )
        if check and completed.returncode != 0:
            stderr = completed.stderr.strip() or completed.stdout.strip()
            raise GitToolError(f"git {' '.join(args)} failed: {stderr}")
        return completed

    def _parse_porcelain_line(self, line: str) -> GitChangedFile:
        index_status = line[0]
        worktree_status = line[1]
        raw_path = line[3:].strip()
        path = raw_path.split(" -> ", maxsplit=1)[-1]
        untracked = index_status == "?" and worktree_status == "?"
        staged = index_status not in {" ", "?"}
        modified = worktree_status != " "
        if untracked:
            staged = False
            modified = False
        return GitChangedFile(
            path=path,
            index_status=index_status,
            worktree_status=worktree_status,
            staged=staged,
            modified=modified,
            untracked=untracked,
        )
