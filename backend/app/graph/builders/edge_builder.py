from app.graph.graph import GraphEdge


class EdgeBuilder:

    @staticmethod
    def contains(file_node, entity):

        return GraphEdge(
            source=file_node.id,
            target=entity.id,
            relation="CONTAINS",
        )

    @staticmethod
    def imports(file_node, entity):

        return GraphEdge(
            source=file_node.id,
            target=entity.id,
            relation="IMPORTS",
        )

    @staticmethod
    def declares(class_node, function):

        return GraphEdge(
            source=class_node.id,
            target=function.id,
            relation="DECLARES",
        )
    
    @staticmethod
    def resolves_to(import_node, target_node):

        return GraphEdge(
            source=import_node.id,
            target=target_node.id,
            relation="RESOLVES_TO",
        )
    
    @staticmethod
    def calls(caller_node, callee_node):

        return GraphEdge(
            source=caller_node.id,
            target=callee_node.id,
            relation="CALLS",
        )