from pathlib import Path

from app.parsers.python.parser import PythonParser

IGNORED_DIRECTORIES = {
    ".git", "node_modules", ".venv", "venv", "__pycache__",
    "dist", "build", ".tox", ".mypy_cache", "vendor",
}


def _is_ignored(path: Path) -> bool:
    return any(part in IGNORED_DIRECTORIES for part in path.parts)


class RepositoryAnalyzer:

    @staticmethod
    def analyze_python_repository(repo_path: str | Path):

        repo_path = Path(repo_path)

        parser = PythonParser()

        result = {
            "functions": [],
            "classes": [],
            "imports": [],
            "calls": [],
            "variables": [],
            "decorators": [],
            "attributes": [],
            "files": [],  # per-file metadata: path, loc, docstring
        }

        for file_path in repo_path.rglob("*.py"):

            if _is_ignored(file_path.relative_to(repo_path)):
                continue

            try:
                tree = parser.parse(file_path)
            except Exception:
                # A single unreadable file should never sink the analysis.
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

            result["calls"].extend(
                parser.extract_calls(tree, file_path)
            )

            result["variables"].extend(
                parser.extract_variables(tree, file_path)
            )

            result["decorators"].extend(
                parser.extract_decorators(tree, file_path)
            )

            result["attributes"].extend(
                parser.extract_attributes(tree, file_path)
            )

            try:
                loc = len(
                    file_path.read_text(
                        encoding="utf-8", errors="replace"
                    ).splitlines()
                )
            except OSError:
                loc = 0

            result["files"].append(
                {
                    "path": str(file_path),
                    "loc": loc,
                    "docstring": parser.extract_module_docstring(tree),
                }
            )

        return result
