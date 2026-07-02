from app.services.analysis_service import AnalysisService

summary = AnalysisService.get_summary(
    "flask",
)

print(summary)

graph = AnalysisService.get_graph(
    "flask",
)

print()

print("Nodes:", len(graph.nodes))
print("Edges:", len(graph.edges))