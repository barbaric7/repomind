from pathlib import Path
import shutil
from git import Repo


BASE_DIR = Path(__file__).resolve().parent.parent.parent
REPOS_DIR = BASE_DIR / "repos"


def clone_repository(url: str):

    repo_name = url.rstrip("/").split("/")[-1]

    destination = REPOS_DIR / repo_name

    if destination.exists():
        shutil.rmtree(destination)

    Repo.clone_from(url, destination)

    return str(destination)