from app.services.repository_analyzer import RepositoryAnalyzer

result = RepositoryAnalyzer.analyze_python_repository(
    "repos/flask"
)

print("Functions:", len(result["functions"]))
print("Classes:", len(result["classes"]))
print("Imports:", len(result["imports"]))