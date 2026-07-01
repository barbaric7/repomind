from app.services.cache_service import CacheService
from app.services.repository_analyzer import RepositoryAnalyzer


class AnalysisService:

    @staticmethod
    def analyze(repo_name: str):

        cached = CacheService.get(repo_name)

        if cached is not None:
            return cached

        result = RepositoryAnalyzer.analyze_python_repository(
            f"repos/{repo_name}"
        )

        summary = {
            "functions": len(result["functions"]),
            "classes": len(result["classes"]),
            "imports": len(result["imports"]),
        }

        CacheService.save(
            repo_name,
            summary,
        )

        return summary