import re
import shutil
import stat
import os
from pathlib import Path

from git import GitCommandError, Repo

from app.core.exceptions import (
    CloneFailed,
    InvalidRepositoryURL,
    PrivateRepository,
    RepositoryNotFound,
)

DATA_DIR = Path(os.getenv("REPOMIND_DATA_DIR", "./data"))
REPOS_DIR = DATA_DIR / "repos"
REPOS_DIR.mkdir(parents=True, exist_ok=True)

GITHUB_URL_PATTERN = re.compile(
    r"^https://github\.com/"
    r"(?P<owner>[A-Za-z0-9](?:[A-Za-z0-9-]*[A-Za-z0-9])?)/"
    r"(?P<repo>[A-Za-z0-9._-]+?)(?:\.git)?/?$"
)


def remove_readonly(func, path, _):
    Path(path).chmod(stat.S_IWRITE)
    func(path)


def parse_repo_name(url: str) -> str:
    """Validates a GitHub URL and returns the repository name."""

    match = GITHUB_URL_PATTERN.match(url.strip())

    if match is None:
        raise InvalidRepositoryURL(
            "Enter a valid GitHub repository URL, "
            "e.g. https://github.com/owner/repo"
        )

    return match.group("repo")


def repository_path(repo_name: str) -> Path:
    """Returns the local path of a cloned repository or raises 404."""

    path = REPOS_DIR / repo_name

    if not path.exists():
        raise RepositoryNotFound(
            f"Repository '{repo_name}' has not been cloned yet."
        )

    return path


def clone_repository(url: str, force: bool = False) -> dict:
    """Clones a public GitHub repository.

    Returns {"repo_name", "path", "already_cloned"}.
    Raises structured errors for invalid URLs, private/missing repos
    and network failures.
    """

    repo_name = parse_repo_name(url)
    destination = REPOS_DIR / repo_name

    if destination.exists():
        if not force:
            return {
                "repo_name": repo_name,
                "path": str(destination),
                "already_cloned": True,
            }

        shutil.rmtree(destination, onerror=remove_readonly)

    try:
        Repo.clone_from(url, destination, depth=1)
    except GitCommandError as exc:
        # Clean up partial clones so retries start fresh.
        if destination.exists():
            shutil.rmtree(destination, onerror=remove_readonly)

        stderr = (exc.stderr or "").lower()

        if "authentication" in stderr or "could not read username" in stderr:
            raise PrivateRepository(
                "This repository is private or does not exist. "
                "RepoMind currently supports public repositories only."
            ) from exc

        if "not found" in stderr or "repository" in stderr and "exist" in stderr:
            raise CloneFailed(
                f"Repository '{repo_name}' was not found on GitHub. "
                "Check the URL and try again."
            ) from exc

        raise CloneFailed(
            "Cloning failed. GitHub may be unreachable — please try again."
        ) from exc

    return {
        "repo_name": repo_name,
        "path": str(destination),
        "already_cloned": False,
    }
