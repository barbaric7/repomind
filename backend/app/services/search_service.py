"""Global symbol search over the cached repository analysis.

Every result includes symbol type, file, line number — enough for the
frontend to jump straight to source.
"""

from pathlib import Path

from app.services.analysis_service import AnalysisService

VALID_TYPES = {
    "function", "class", "variable", "import", "decorator", "file", "attribute",
}


class SearchService:

    @staticmethod
    def _relative(file_path: str, repo_name: str) -> str:
        """Converts '.../repos/<repo_name>/pkg/mod.py' to 'pkg/mod.py'.

        Anchors on the 'repos/<repo_name>' clone directory, so it works
        even when the analyzed repo shares its name with the project
        folder or contains a package named after itself.
        """

        parts = Path(file_path).parts

        for index in range(len(parts) - 1):
            if parts[index] == "repos" and parts[index + 1] == repo_name:
                remainder = parts[index + 2 :]
                if remainder:
                    return str(Path(*remainder))
                return file_path

        # Fallback: first occurrence of repo_name.
        if repo_name in parts:
            index = parts.index(repo_name)
            if index + 1 < len(parts):
                return str(Path(*parts[index + 1 :]))

        return file_path

    @classmethod
    def search(
        cls,
        repo_name: str,
        query: str,
        symbol_type: str | None = None,
        limit: int = 50,
    ) -> dict:

        analysis = AnalysisService.get_analysis(repo_name)

        needle = query.strip().lower()
        type_filter = symbol_type.lower() if symbol_type else None

        results = []

        def matches(name: str) -> bool:
            return needle in name.lower() if needle else True

        def add(kind, name, file_path, line, extra=None):
            entry = {
                "type": kind,
                "name": name,
                "file": cls._relative(file_path, repo_name),
                "line": line,
            }
            if extra:
                entry.update(extra)
            results.append(entry)

        if type_filter in (None, "function"):
            for fn in analysis["functions"]:
                if matches(fn.name):
                    add(
                        "function", fn.name, fn.file_path, fn.start_line,
                        {
                            "class_name": fn.class_name,
                            "is_async": fn.is_async,
                            "parameters": fn.parameters,
                        },
                    )

        if type_filter in (None, "class"):
            for cls_entity in analysis["classes"]:
                if matches(cls_entity.name):
                    add(
                        "class", cls_entity.name,
                        cls_entity.file_path, cls_entity.start_line,
                        {
                            "bases": cls_entity.bases,
                            "is_enum": cls_entity.is_enum,
                        },
                    )

        if type_filter in (None, "variable"):
            for var in analysis["variables"]:
                if matches(var.name):
                    add(
                        "variable", var.name, var.file_path, var.start_line,
                        {"scope": var.scope},
                    )

        if type_filter in (None, "import"):
            for imp in analysis["imports"]:
                label = imp.symbol or imp.module
                if matches(label) or matches(imp.module):
                    add(
                        "import", label, imp.file_path, 1,
                        {"module": imp.module, "symbol": imp.symbol},
                    )

        if type_filter in (None, "decorator"):
            for dec in analysis["decorators"]:
                if matches(dec.name):
                    add(
                        "decorator", dec.name, dec.file_path, dec.start_line,
                        {"target": dec.target},
                    )

        if type_filter in (None, "attribute"):
            for attr in analysis.get("attributes", []):
                if matches(attr.name):
                    add(
                        "attribute", attr.name,
                        attr.file_path, attr.start_line,
                        {"class_name": attr.class_name},
                    )

        if type_filter in (None, "file"):
            for file_info in analysis["files"]:
                name = Path(file_info["path"]).name
                if matches(name):
                    add("file", name, file_info["path"], 1,
                        {"loc": file_info["loc"]})

        return {
            "query": query,
            "type": type_filter,
            "total": len(results),
            "results": results[:limit],
        }
