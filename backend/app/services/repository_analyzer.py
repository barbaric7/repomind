
from pathlib import Path

from app.parsers.parser_factory import ParserFactory

IGNORED_DIRECTORIES = {
    ".git", "node_modules", ".venv", "venv", "__pycache__",
    "dist", "build", ".tox", ".mypy_cache", "vendor",
}

SUPPORTED_EXTENSIONS = {
    ".py",
    ".js", ".jsx", ".mjs", ".cjs",
    ".ts", ".tsx",
}


def _is_ignored(path: Path) -> bool:
    return any(part in IGNORED_DIRECTORIES for part in path.parts)


class RepositoryAnalyzer:

    @staticmethod
    def analyze_repository(repo_path: str | Path):

        repo_path = Path(repo_path)

        result = {
            "functions": [],
            "classes": [],
            "imports": [],
            "calls": [],
            "variables": [],
            "decorators": [],
            "attributes": [],
            "files": [],
        }

        for file_path in repo_path.rglob("*"):

            if not file_path.is_file():
                continue

            if file_path.suffix.lower() not in SUPPORTED_EXTENSIONS:
                continue

            if _is_ignored(file_path.relative_to(repo_path)):
                continue

            parser = ParserFactory.get_parser(file_path)

            if parser is None:
                continue

            try:
                tree = parser.parse(file_path)
            except Exception:
                continue

            result["functions"].extend(
                parser.extract_functions(tree, file_path)
            )

            result["classes"].extend(
                parser.extract_classes(tree, file_path)
            )

            result["imports"].extend(
                parser.extract_imports(tree, file_path)
            )

            if hasattr(parser, "extract_calls"):
                result["calls"].extend(
                    parser.extract_calls(tree, file_path)
                )

            for feature in ("variables", "decorators", "attributes"):
                method = getattr(parser, f"extract_{feature}", None)
                if method is not None:
                    result[feature].extend(method(tree, file_path))

            try:
                loc = len(
                    file_path.read_text(
                        encoding="utf-8", errors="replace"
                    ).splitlines()
                )
            except OSError:
                loc = 0

            docstring_method = getattr(
                parser, "extract_module_docstring", None
            )

            result["files"].append({
                "path": str(file_path),
                "loc": loc,
                "docstring": (
                    docstring_method(tree)
                    if docstring_method is not None
                    else None
                ),
            })

        return result

    @staticmethod
    def analyze_python_repository(repo_path: str | Path):
        # Backward compatibility for existing callers.
        return RepositoryAnalyzer.analyze_repository(repo_path)
