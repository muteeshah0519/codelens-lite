"""Git repository operations wrapper using GitPython."""

from pathlib import Path
from typing import List

from git import GitCommandError, InvalidGitRepositoryError, NoSuchPathError, Repo


class RepoManager:
    """Handles cloning, pulling, and inspecting local or remote Git repositories."""

    def __init__(self, workspace_dir: str = "workspace") -> None:
        self.workspace = Path(workspace_dir)
        self.workspace.mkdir(parents=True, exist_ok=True)

    def clone_repo(self, repo_url: str, branch: str | None = None) -> Path:
        """Clone a public GitHub repository into the local workspace."""
        cleaned = repo_url.strip().rstrip("/")
        if not cleaned:
            raise RuntimeError("Repository URL must not be empty.")
        repo_name = cleaned.split("/")[-1].removesuffix(".git")
        if not repo_name:
            raise RuntimeError(f"Could not determine repository name from {repo_url}.")
        target_path = self.workspace / repo_name
        if target_path.exists():
            return self.pull_repo(target_path)
        try:
            kwargs = {"branch": branch} if branch else {}
            Repo.clone_from(cleaned, target_path, **kwargs)
        except GitCommandError as exc:
            raise RuntimeError(f"Failed to clone {repo_url}: {exc}") from exc
        return target_path

    def pull_repo(self, repo_path: str | Path) -> Path:
        """Pull the latest changes for an existing local repository."""
        path = Path(repo_path)
        try:
            repo = Repo(path)
            if repo.remotes:
                repo.remotes.origin.pull()
        except (GitCommandError, InvalidGitRepositoryError, NoSuchPathError) as exc:
            raise RuntimeError(f"Failed to pull {path}: {exc}") from exc
        return path

    def list_branches(self, repo_path: str | Path) -> List[str]:
        """Return local and remote branch names for the repository."""
        path = Path(repo_path)
        try:
            repo = Repo(path)
            names = [head.name for head in repo.heads]
            for remote in repo.remotes:
                for ref in remote.refs:
                    if not ref.name.endswith("/HEAD") and ref.name not in names:
                        names.append(ref.name)
            return names
        except (GitCommandError, InvalidGitRepositoryError, NoSuchPathError) as exc:
            raise RuntimeError(f"Failed to list branches in {path}: {exc}") from exc
