"""Repository statistics computed from the cached analysis + graph."""

from collections import Counter
from pathlib import Path

from app.services.analysis_service import AnalysisService
from app.services.search_service import SearchService


class StatisticsService:

    @classmethod
    def get_statistics(cls, repo_name: str) -> dict:

        analysis = AnalysisService.get_analysis(repo_name)
        graph = AnalysisService.get_graph(repo_name)
        language = AnalysisService.get_language(repo_name)

        relative = lambda p: SearchService._relative(p, repo_name)  # noqa: E731

        # Largest files by LOC
        largest_files = sorted(
            (
                {"file": relative(f["path"]), "loc": f["loc"]}
                for f in analysis["files"]
            ),
            key=lambda item: item["loc"],
            reverse=True,
        )[:10]

        # Most imported modules
        import_counts = Counter(
            imp.module for imp in analysis["imports"] if imp.module
        )
        most_imported = [
            {"module": module, "count": count}
            for module, count in import_counts.most_common(10)
        ]

        # Most called functions
        call_counts = Counter(
            call.callee for call in analysis["calls"] if call.callee
        )
        most_called = [
            {"function": name, "count": count}
            for name, count in call_counts.most_common(10)
        ]

        # Node / relationship distribution straight from the graph
        node_distribution = Counter(
            node.type for node in graph.nodes.values()
        )
        edge_distribution = Counter(edge.relation for edge in graph.edges)

        inheritance_count = edge_distribution.get("INHERITS", 0)

        folders = {
            str(Path(relative(f["path"])).parent)
            for f in analysis["files"]
        }

        return {
            "repository": repo_name,
            "language": language["language"],
            "metrics": {
                "files": len(analysis["files"]),
                "folders": len(folders),
                "functions": len(analysis["functions"]),
                "classes": len(analysis["classes"]),
                "imports": len(analysis["imports"]),
                "calls": len(analysis["calls"]),
                "variables": len(analysis["variables"]),
                "attributes": len(analysis.get("attributes", [])),
                "decorators": len(analysis["decorators"]),
                "inheritance": inheritance_count,
                "lines_of_code": sum(f["loc"] for f in analysis["files"]),
                "async_functions": sum(
                    1 for fn in analysis["functions"] if fn.is_async
                ),
                "enums": sum(1 for c in analysis["classes"] if c.is_enum),
            },
            "charts": {
                "node_distribution": dict(node_distribution),
                "relationship_distribution": dict(edge_distribution),
                "largest_files": largest_files,
                "most_imported_modules": most_imported,
                "most_called_functions": most_called,
            },
        }
