from dataclasses import dataclass


@dataclass
class GraphNode:
    id: str
    type: str
    data: object


@dataclass
class GraphEdge:
    source: str
    target: str
    relation: str


class RepositoryGraph:

    def __init__(self):
        self.nodes = {}
        self.edges = []

    def add_node(self, node: GraphNode):
        self.nodes[node.id] = node

    def add_edge(self, edge: GraphEdge):
        self.edges.append(edge)

    def get_node(self, node_id: str):
        return self.nodes.get(node_id)

    def get_nodes_by_type(self, node_type: str):
        return [
            node
            for node in self.nodes.values()
            if node.type == node_type
        ]