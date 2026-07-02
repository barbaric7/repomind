from app.resolver.symbol_resolver import SymbolResolver
from app.services.analysis_service import AnalysisService

analysis = AnalysisService.get_analysis(
    "flask",
)

functions = SymbolResolver.resolve_function(
    analysis,
    "run",
)

print("Functions:", len(functions))

for fn in functions:
    print(fn.file_path)

print()

classes = SymbolResolver.resolve_class(
    analysis,
    "Flask",
)

print("Classes:", len(classes))

for cls in classes:
    print(cls.file_path)