"""Git repository operations wrapper using GitPython."""

from pathlib import Path
from typing import List
from git import Repo, GitCommandError


class RepoManager:
    """Handles cloning, pulling, and inspecting local or remote Git repositories."""

    def __init__(self, workspace_dir: str = "workspace") -> None:
        self.workspace = Path(workspace_dir)
        self.workspace.mkdir(parents=True, exist_ok=True)

    def clone_repo(self, repo_url: str, branch: str | None = None) -> Path:
        """Clone a public GitHub repository into the local workspace."""
        repo_name = repo_url.rstrip("/").split("/")[-1].replace(".git", "")
        target_path = self.workspace / repo_name
        if target_path.exists():
            return self.pull_repo(target_path)
        try:
            kwargs = {"branch": branch} if branch else {}
            Repo.clone_from(repo_url, target_path, **kwargs)
        except GitCommandError as exc:
            raise RuntimeError(f"Failed to clone {repo_url}: {exc}") from exc
        return target_path

    def pull_repo(self, repo_path: str | Path) -> Path:
        """Pull the latest changes for an existing local repository."""
        path = Path(repo_path)
        repo = Repo(path)
        if repo.remotes:
            repo.remotes.origin.pull()
        return path

    def list_branches(self, repo_path: str | Path) -> List[str]:
        """Return all local and remote branch names for the repository."""
        repo = Repo(Path(repo_path))
        return [head.name for head in repo.heads]
