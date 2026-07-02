from pathlib import Path
import shutil
import stat

from git import Repo


BASE_DIR = Path(__file__).resolve().parent.parent.parent
REPOS_DIR = BASE_DIR / "repos"


def remove_readonly(func, path, _):

    Path(path).chmod(stat.S_IWRITE)

    func(path)


def clone_repository(
    url: str,
    force: bool = False,
):

    repo_name = (
        url.rstrip("/")
        .split("/")[-1]
        .replace(".git", "")
    )

    destination = REPOS_DIR / repo_name

    if destination.exists():

        if not force:
            return str(destination)

        shutil.rmtree(
            destination,
            onerror=remove_readonly,
        )

    Repo.clone_from(
        url,
        destination,
    )

    return str(destination)