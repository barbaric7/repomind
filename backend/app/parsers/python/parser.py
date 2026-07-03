from pathlib import Path

from tree_sitter import Parser
from tree_sitter_language_pack import get_language

from app.builders.entity_builder import EntityBuilder
from app.parsers.base.base_parser import BaseParser
from app.query_engine.query_executor import QueryExecutor
from app.query_engine.query_loader import QueryLoader


class PythonParser(BaseParser):

    def __init__(self):
        self.language = get_language("python")

        self.parser = Parser()
        self.parser.language = self.language

    def parse(self, file_path: Path):
        source = file_path.read_bytes()
        return self.parser.parse(source)

    def extract_functions(self, tree, file_path: Path):

        query = QueryLoader.load("python", "functions")

        captures = QueryExecutor.execute(
            self.language,
            tree,
            query,
        )

        functions = []

        for node in captures.get("function.name", []):
            functions.append(
                EntityBuilder.build_function(
                    node=node,
                    language="python",
                    file_path=file_path,
                )
            )

        return functions

    def extract_classes(self, tree, file_path: Path):

        query = QueryLoader.load("python", "classes")

        captures = QueryExecutor.execute(
            self.language,
            tree,
            query,
        )

        classes = []

        for node in captures.get("class.name", []):
            classes.append(
                EntityBuilder.build_class(
                    node=node,
                    language="python",
                    file_path=file_path,
                )
            )

        return classes

    def extract_imports(self, tree, file_path: Path):

        imports = []

        for node in tree.root_node.named_children:

            if node.type == "import_statement":

                module = node.child_by_field_name("name")

                if module is not None:

                    imports.append(
                        EntityBuilder.build_import(
                            node=module,
                            file_path=file_path,
                        )
                    )

            elif node.type == "import_from_statement":

                module = node.child_by_field_name("module_name")

                if module is None:
                    continue

                for child in node.named_children:

                    if child == module:
                        continue

                    if child.type == "dotted_name":

                        imports.append(
                            EntityBuilder.build_import(
                                node=module,
                                file_path=file_path,
                                symbol=child.text.decode("utf-8"),
                            )
                        )

        return imports
        
    def extract_calls(self, tree, file_path: Path):

        calls = []

        def visit(node, current_function=None):

            if node.type == "function_definition":

                name_node = node.child_by_field_name("name")

                if name_node is not None:
                    current_function = name_node.text.decode("utf-8")

            elif node.type == "call" and current_function is not None:

                function = node.child_by_field_name("function")

                if function is not None:

                    calls.append(
                        EntityBuilder.build_call(
                            caller=current_function,
                            callee=function.text.decode("utf-8"),
                            file_path=file_path,
                        )
                    )

            for child in node.named_children:
                visit(child, current_function)

        visit(tree.root_node)

        return calls
    

    def extract_variables(self, tree, file_path: Path):

        query = QueryLoader.load(
            "python",
            "variables",
        )

        captures = QueryExecutor.execute(
            self.language,
            tree,
            query,
        )

        variables = []

        for node in captures.get(
            "variable.name",
            [],
        ):

            scope = "global"

            parent = node.parent

            while parent is not None:

                if parent.type == "function_definition":
                    scope = "local"
                    break

                if parent.type == "class_definition":
                    scope = "class"
                    break

                parent = parent.parent

            variables.append(
                EntityBuilder.build_variable(
                    node=node,
                    scope=scope,
                    file_path=file_path,
                )
            )

        return variables
    
    def extract_decorators(self, tree, file_path: Path):

        decorators = []

        def visit(node):

            if node.type == "decorated_definition":

                target = "unknown"
                decorator_node = None

                for child in node.named_children:

                    if child.type == "decorator":

                        if child.named_children:

                            first = child.named_children[0]

                            if first.type == "identifier":
                                decorator_node = first

                            elif first.type == "call":

                                function = first.child_by_field_name(
                                    "function"
                                )

                                if function is not None:
                                    decorator_node = function

                    elif child.type == "function_definition":

                        name = child.child_by_field_name("name")

                        if name is not None:
                            target = name.text.decode("utf-8")

                if decorator_node is not None:

                    decorators.append(
                        EntityBuilder.build_decorator(
                            node=decorator_node,
                            target=target,
                            file_path=file_path,
                        )
                    )

            for child in node.named_children:
                visit(child)

        visit(tree.root_node)

        return decorators

    def extract_attributes(self, tree, file_path: Path):
        """Extracts class attributes: self.x assignments and Class.attr."""

        attributes = []
        seen = set()

        def enclosing_class(node):
            parent = node.parent
            while parent is not None:
                if parent.type == "class_definition":
                    name = parent.child_by_field_name("name")
                    if name is not None:
                        return name.text.decode("utf-8")
                parent = parent.parent
            return None

        def visit(node):

            if node.type == "assignment":

                left = node.child_by_field_name("left")

                if left is not None and left.type == "attribute":

                    obj = left.child_by_field_name("object")
                    attr = left.child_by_field_name("attribute")

                    if obj is not None and attr is not None:

                        obj_text = obj.text.decode("utf-8", errors="replace")
                        attr_name = attr.text.decode("utf-8", errors="replace")

                        if obj_text == "self":
                            class_name = enclosing_class(node)
                        elif obj_text[:1].isupper():
                            # Class-level access like User.count
                            class_name = obj_text
                        else:
                            class_name = None

                        if class_name is not None:
                            key = (str(file_path), class_name, attr_name)
                            if key not in seen:
                                seen.add(key)
                                attributes.append(
                                    EntityBuilder.build_attribute(
                                        name=attr_name,
                                        class_name=class_name,
                                        node=attr,
                                        file_path=file_path,
                                    )
                                )

            for child in node.named_children:
                visit(child)

        visit(tree.root_node)

        return attributes

    def extract_module_docstring(self, tree) -> str | None:
        """Returns the module-level docstring, if present."""

        from app.builders.entity_builder import _extract_docstring

        return _extract_docstring(tree.root_node)