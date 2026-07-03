from app.graph.graph import RepositoryGraph
from app.graph.builders.node_builder import NodeBuilder
from app.graph.builders.edge_builder import EdgeBuilder


class GraphBuilder:

    @staticmethod
    def build(result):

        graph = RepositoryGraph()

        class_nodes = {}
        function_nodes = {}
        import_nodes = {}
        files = {}

        def get_file_node(file_path: str):

            if file_path not in files:

                node = NodeBuilder.file(file_path)

                files[file_path] = node

                graph.add_node(node)

            return files[file_path]

        # Classes

        for cls in result["classes"]:

            file_node = get_file_node(cls.file_path)

            class_node = NodeBuilder.cls(cls)

            graph.add_node(class_node)

            graph.add_edge(
                EdgeBuilder.contains(
                    file_node,
                    cls,
                )
            )

            class_nodes[(cls.file_path, cls.name)] = class_node

        # Functions

        for function in result["functions"]:

            file_node = get_file_node(function.file_path)

            function_node = NodeBuilder.function(function)

            graph.add_node(function_node)

            function_nodes[(function.file_path, function.name)] = function_node

            graph.add_edge(
                EdgeBuilder.contains(
                    file_node,
                    function,
                )
            )

            if function.class_name is not None:

                class_node = class_nodes.get(
                    (
                        function.file_path,
                        function.class_name,
                    )
                )

                if class_node is not None:

                    graph.add_edge(
                        EdgeBuilder.declares(
                            class_node,
                            function,
                        )
                    )

        # Imports

        for imp in result["imports"]:

            file_node = get_file_node(imp.file_path)

            import_node = NodeBuilder.imp(imp)

            graph.add_node(import_node)

            import_nodes[imp.id] = import_node

            graph.add_edge(
                EdgeBuilder.imports(
                    file_node,
                    imp,
                )
            )

        # Temporary import -> class resolution

                # Function call graph

        for call in result["calls"]:

            caller_node = function_nodes.get(
                (
                    call.file_path,
                    call.caller,
                )
            )

            callee_node = function_nodes.get(
                (
                    call.file_path,
                    call.callee,
                )
            )

            if caller_node and callee_node:

                graph.add_edge(
                    EdgeBuilder.calls(
                        caller_node,
                        callee_node,
                    )
                )

        for imp in result["imports"]:

            import_node = import_nodes[imp.id]

            module = imp.module.split(".")[-1]

            for (_, class_name), class_node in class_nodes.items():

                if class_name == module:

                    graph.add_edge(
                        EdgeBuilder.resolves_to(
                            import_node,
                            class_node,
                        )
                    )

        # Inheritance — class -> INHERITS -> base class

        classes_by_name = {}

        for (file_path, class_name), class_node in class_nodes.items():
            classes_by_name.setdefault(class_name, []).append(
                (file_path, class_node)
            )

        for cls in result["classes"]:

            child_node = class_nodes.get((cls.file_path, cls.name))

            if child_node is None:
                continue

            for base in getattr(cls, "bases", []) or []:

                base_name = base.split(".")[-1]

                candidates = classes_by_name.get(base_name, [])

                # Prefer a base declared in the same file, else first match.
                parent_node = None

                for candidate_path, candidate_node in candidates:
                    if candidate_path == cls.file_path:
                        parent_node = candidate_node
                        break

                if parent_node is None and candidates:
                    parent_node = candidates[0][1]

                if parent_node is not None and parent_node is not child_node:
                    graph.add_edge(
                        EdgeBuilder.inherits(
                            child_node,
                            parent_node,
                        )
                    )

        # Attributes — class -> HAS_ATTRIBUTE -> attribute

        for attribute in result.get("attributes", []):

            class_node = class_nodes.get(
                (attribute.file_path, attribute.class_name)
            )

            if class_node is None:
                continue

            attribute_node = NodeBuilder.attribute(attribute)

            graph.add_node(attribute_node)

            graph.add_edge(
                EdgeBuilder.has_attribute(
                    class_node,
                    attribute_node,
                )
            )

        return graph