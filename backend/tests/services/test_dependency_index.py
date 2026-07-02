from app.services.analysis_service import (
    AnalysisService,
)

from app.services.dependency_service import (
    DependencyService,
)

analysis = AnalysisService.get_analysis(
    "flask",
)

index = DependencyService.build_index(
    analysis,
)

print(
    "flask:",
    len(index.find("flask")),
)

print(
    "typing:",
    len(index.find("typing")),
)

print(
    "pathlib:",
    len(index.find("pathlib")),
)