from pathlib import Path


class CodeService:

    @staticmethod
    def read_file(repo_name: str, file_path: str):

        path = Path("repos") / repo_name / file_path

        if not path.exists():
            raise FileNotFoundError("File not found")

        if not path.is_file():
            raise FileNotFoundError("Not a file")

        return path.read_text(encoding="utf-8", errors="replace")