from app.graph.graph_builder import GraphBuilder
from app.services.repository_analyzer import RepositoryAnalyzer


class AnalysisService:

    @staticmethod
    def get_analysis(repo_name: str):

        return RepositoryAnalyzer.analyze_python_repository(
            f"repos/{repo_name}"
        )

    @staticmethod
    def get_summary(repo_name: str):

        analysis = AnalysisService.get_analysis(repo_name)

        return {
            "functions": len(analysis["functions"]),
            "classes": len(analysis["classes"]),
            "imports": len(analysis["imports"]),
            "calls": len(analysis["calls"]),
        }

    @staticmethod
    def get_graph(repo_name: str):

        analysis = AnalysisService.get_analysis(repo_name)

        return GraphBuilder.build(analysis)