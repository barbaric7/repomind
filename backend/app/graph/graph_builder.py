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

        return graph