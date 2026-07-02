from pathlib import Path

from app.graph.graph_builder import GraphBuilder
from app.services.repository_analyzer import RepositoryAnalyzer

result = RepositoryAnalyzer.analyze_python_repository(
    Path("repos/flask")
)

graph = GraphBuilder.build(result)

relations = {}

for edge in graph.edges:
    relations[edge.relation] = relations.get(edge.relation, 0) + 1

print("Nodes:", len(graph.nodes))
print("Edges:", len(graph.edges))
print()

for relation, count in sorted(relations.items()):
    print(f"{relation}: {count}")