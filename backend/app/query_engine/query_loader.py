from pathlib import Path


QUERY_ROOT = Path(__file__).resolve().parent.parent / "queries"


class QueryLoader:

    @staticmethod
    def load(language: str, name: str) -> str:

        query_path = QUERY_ROOT / language / f"{name}.scm"

        if not query_path.exists():
            raise FileNotFoundError(query_path)

        return query_path.read_text(encoding="utf-8")