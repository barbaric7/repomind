from pathlib import Path
import shutil
import stat
from git import Repo


BASE_DIR = Path(__file__).resolve().parent.parent.parent
REPOS_DIR = BASE_DIR / "repos"


def remove_readonly(func, path, exc_info):
    """Handle read-only files on Windows."""
    Path(path).chmod(stat.S_IWRITE)
    func(path)


def clone_repository(url: str):

    repo_name = url.rstrip("/").split("/")[-1].replace(".git", "")

    destination = REPOS_DIR / repo_name

    if destination.exists():
        return str(destination)

    Repo.clone_from(url, destination)

    return str(destination)

    repo_name = url.rstrip("/").split("/")[-1].replace(".git", "")

    destination = REPOS_DIR / repo_name

    if destination.exists():
        shutil.rmtree(destination, onerror=remove_readonly)

    Repo.clone_from(url, destination)

    return str(destination)