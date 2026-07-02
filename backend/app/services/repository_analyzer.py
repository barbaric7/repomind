from pathlib import Path

from app.parsers.python.parser import PythonParser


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
        }

        for file_path in repo_path.rglob("*.py"):

            tree = parser.parse(file_path)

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
                parser.extract_calls(
                    tree,
                    file_path,
                )
            )
            result["variables"].extend(
                parser.extract_variables(
                    tree,
                    file_path,
                )
            )

            result["decorators"].extend(
                parser.extract_decorators(
                    tree,
                    file_path,
                )
            )

        return result