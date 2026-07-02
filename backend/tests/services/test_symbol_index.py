from app.services.analysis_service import AnalysisService
from app.services.symbol_service import SymbolService

analysis = AnalysisService.get_analysis(
    "flask"
)

index = SymbolService.build_index(
    analysis
)

print()

print("Flask")

for cls in index.find_class("Flask"):
    print(cls.file_path)

print()

print("run")

for fn in index.find_function("run"):
    print(fn.file_path)