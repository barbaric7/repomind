"""Orchestrates repository analysis with an in-memory cache.

Analysis is expensive (full tree-sitter parse), so results are cached
per repository and reused by the graph/search/statistics endpoints.
"""

from app.core.exceptions import AnalysisFailed, UnsupportedLanguage
from app.graph.graph_builder import GraphBuilder
from app.services.github_service import repository_path
from app.services.repo_language_service import detect_repository_language
from app.services.repository_analyzer import RepositoryAnalyzer


class AnalysisService:

    _analysis_cache: dict = {}
    _graph_cache: dict = {}
    _language_cache: dict = {}

    @classmethod
    def invalidate(cls, repo_name: str):
        cls._analysis_cache.pop(repo_name, None)
        cls._graph_cache.pop(repo_name, None)
        cls._language_cache.pop(repo_name, None)

    @classmethod
    def get_language(cls, repo_name: str) -> dict:
        if repo_name not in cls._language_cache:
            path = repository_path(repo_name)
            cls._language_cache[repo_name] = detect_repository_language(path)
        return cls._language_cache[repo_name]

    @classmethod
    def ensure_supported(cls, repo_name: str) -> dict:
        """Raises UnsupportedLanguage unless the repository language is supported."""

        info = cls.get_language(repo_name)

        if not info["supported"]:
            raise UnsupportedLanguage(
                info["message"],
                language=info["language"],
            )

        return info

    @classmethod
    def get_analysis(cls, repo_name: str):
        cls.ensure_supported(repo_name)

        if repo_name not in cls._analysis_cache:
            path = repository_path(repo_name)
            try:
                cls._analysis_cache[repo_name] = (
                    RepositoryAnalyzer.analyze_repository(path)
                )
            except Exception as exc:
                raise AnalysisFailed(
                    f"Analysis of '{repo_name}' failed: {exc}"
                ) from exc

        return cls._analysis_cache[repo_name]

    @classmethod
    def get_graph(cls, repo_name: str):
        if repo_name not in cls._graph_cache:
            analysis = cls.get_analysis(repo_name)
            cls._graph_cache[repo_name] = GraphBuilder.build(analysis)
        return cls._graph_cache[repo_name]

    @classmethod
    def get_summary(cls, repo_name: str) -> dict:
        analysis = cls.get_analysis(repo_name)
        language = cls.get_language(repo_name)

        return {
            "repository": repo_name,
            "language": language["language"],
            "supported": True,
            "files": len(analysis["files"]),
            "functions": len(analysis["functions"]),
            "classes": len(analysis["classes"]),
            "imports": len(analysis["imports"]),
            "calls": len(analysis["calls"]),
            "variables": len(analysis["variables"]),
            "decorators": len(analysis["decorators"]),
            "attributes": len(analysis.get("attributes", [])),
            "lines_of_code": sum(f["loc"] for f in analysis["files"]),
        }

    @classmethod
    def serialize_graph(cls, repo_name: str) -> dict:
        """Graph as JSON with readable names + rich metadata per node."""

        graph = cls.get_graph(repo_name)

        def node_payload(node):
            data = node.data
            payload = {"id": node.id, "type": node.type, "name": None}

            if isinstance(data, str):
                payload["name"] = data

            elif isinstance(data, dict):
                payload["name"] = (
                    data.get("symbol") or data.get("module") or data.get("name")
                )
                payload["meta"] = data

            else:
                payload["name"] = getattr(data, "name", None)
                meta = {}
                for attr in (
                    "file_path", "start_line", "end_line", "class_name",
                    "parameters", "return_type", "bases", "docstring",
                    "is_async", "is_enum", "scope",
                ):
                    value = getattr(data, attr, None)
                    if value not in (None, [], ""):
                        meta[attr] = value
                if meta:
                    payload["meta"] = meta

            return payload

        return {
            "nodes": [node_payload(n) for n in graph.nodes.values()],
            "edges": [
                {
                    "source": e.source,
                    "target": e.target,
                    "relation": e.relation,
                }
                for e in graph.edges
            ],
        }
