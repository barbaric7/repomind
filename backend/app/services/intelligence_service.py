"""Repository intelligence: symbol, call, dependency & inheritance explorers."""

from pathlib import Path

from app.core.exceptions import RepoMindError
from app.services.analysis_service import AnalysisService
from app.services.search_service import SearchService


class SymbolNotFound(RepoMindError):
    status_code = 404
    error_code = "symbol_not_found"


class IntelligenceService:

    @classmethod
    def _relative(cls, path: str, repo_name: str) -> str:
        return SearchService._relative(path, repo_name)

    # ---------------- Symbol explorer ----------------

    @classmethod
    def symbol_details(cls, repo_name: str, name: str) -> dict:
        """Definitions + references for a symbol name."""

        analysis = AnalysisService.get_analysis(repo_name)
        relative = lambda p: cls._relative(p, repo_name)  # noqa: E731

        definitions = []

        for fn in analysis["functions"]:
            if fn.name == name:
                definitions.append(
                    {
                        "kind": "function",
                        "file": relative(fn.file_path),
                        "line": fn.start_line,
                        "end_line": fn.end_line,
                        "class_name": fn.class_name,
                        "parameters": fn.parameters,
                        "return_type": fn.return_type,
                        "is_async": fn.is_async,
                        "docstring": fn.docstring,
                    }
                )

        for cls_entity in analysis["classes"]:
            if cls_entity.name == name:
                definitions.append(
                    {
                        "kind": "class",
                        "file": relative(cls_entity.file_path),
                        "line": cls_entity.start_line,
                        "end_line": cls_entity.end_line,
                        "bases": cls_entity.bases,
                        "is_enum": cls_entity.is_enum,
                        "docstring": cls_entity.docstring,
                    }
                )

        if not definitions:
            raise SymbolNotFound(
                f"No function or class named '{name}' was found."
            )

        references = [
            {
                "kind": "call",
                "file": relative(call.file_path),
                "caller": call.caller,
            }
            for call in analysis["calls"]
            if call.callee == name or call.callee.endswith(f".{name}")
        ]

        imports = [
            {
                "file": relative(imp.file_path),
                "module": imp.module,
                "symbol": imp.symbol,
            }
            for imp in analysis["imports"]
            if imp.symbol == name or imp.module.split(".")[-1] == name
        ]

        return {
            "symbol": name,
            "definitions": definitions,
            "references": references,
            "imported_in": imports,
        }

    # ---------------- Call explorer ----------------

    @classmethod
    def call_info(cls, repo_name: str, function_name: str) -> dict:
        """Who calls this function, and what does it call?"""

        analysis = AnalysisService.get_analysis(repo_name)
        relative = lambda p: cls._relative(p, repo_name)  # noqa: E731

        called_by = [
            {"caller": call.caller, "file": relative(call.file_path)}
            for call in analysis["calls"]
            if call.callee == function_name
            or call.callee.endswith(f".{function_name}")
        ]

        calls_out = [
            {"callee": call.callee, "file": relative(call.file_path)}
            for call in analysis["calls"]
            if call.caller == function_name
        ]

        return {
            "function": function_name,
            "called_by": called_by,
            "calls": calls_out,
        }

    # ---------------- Dependency explorer ----------------

    @classmethod
    def module_dependencies(cls, repo_name: str, module: str) -> dict:
        """Which files import this module?"""

        analysis = AnalysisService.get_analysis(repo_name)
        relative = lambda p: cls._relative(p, repo_name)  # noqa: E731

        importers = [
            {
                "file": relative(imp.file_path),
                "module": imp.module,
                "symbol": imp.symbol,
            }
            for imp in analysis["imports"]
            if imp.module == module
            or imp.module.split(".")[-1] == module
            or imp.module.startswith(f"{module}.")
        ]

        return {
            "module": module,
            "imported_by": importers,
            "total": len(importers),
        }

    # ---------------- Inheritance explorer ----------------

    @classmethod
    def inheritance_info(cls, repo_name: str, class_name: str) -> dict:
        """Parent and child classes of a class."""

        analysis = AnalysisService.get_analysis(repo_name)
        relative = lambda p: cls._relative(p, repo_name)  # noqa: E731

        parents = []
        children = []
        found = False

        for cls_entity in analysis["classes"]:
            if cls_entity.name == class_name:
                found = True
                for base in cls_entity.bases:
                    parents.append(
                        {
                            "class": base,
                            "file": relative(cls_entity.file_path),
                        }
                    )

            if class_name in [b.split(".")[-1] for b in cls_entity.bases]:
                children.append(
                    {
                        "class": cls_entity.name,
                        "file": relative(cls_entity.file_path),
                        "line": cls_entity.start_line,
                    }
                )

        if not found and not children:
            raise SymbolNotFound(f"No class named '{class_name}' was found.")

        return {
            "class": class_name,
            "parents": parents,
            "children": children,
        }
