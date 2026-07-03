from pathlib import Path

from app.services import github_service


class CodeService:

    MAX_FILE_BYTES = 2 * 1024 * 1024  # 2 MB safety cap

    @staticmethod
    def read_file(repo_name: str, file_path: str) -> str:

        repo_root = github_service.repository_path(repo_name)

        path = (repo_root / file_path).resolve()

        # Prevent path traversal outside the repository.
        if not str(path).startswith(str(repo_root.resolve())):
            raise FileNotFoundError("File not found")

        if not path.exists() or not path.is_file():
            raise FileNotFoundError("File not found")

        if path.stat().st_size > CodeService.MAX_FILE_BYTES:
            raise FileNotFoundError(
                "File is too large to display (limit is 2 MB)."
            )

        return path.read_text(encoding="utf-8", errors="replace")
