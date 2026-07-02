from pathlib import Path


PARSERS_ROOT = Path(__file__).resolve().parent.parent / "parsers"


class QueryLoader:

    @staticmethod
    def load(language: str, name: str) -> str:

        query_path = (
            PARSERS_ROOT
            / language
            / "queries"
            / f"{name}.scm"
        )

        if not query_path.exists():
            raise FileNotFoundError(query_path)

        return query_path.read_text(encoding="utf-8")