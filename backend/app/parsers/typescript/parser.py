
from pathlib import Path

from tree_sitter import Parser
from tree_sitter_language_pack import get_language

from app.entities.import_entity import ImportEntity
from app.builders.entity_builder import EntityBuilder
from app.parsers.base.base_parser import BaseParser


class TypeScriptParser(BaseParser):

    def __init__(self):
        self.language = get_language("typescript")
        self.parser = Parser()
        self.parser.language = self.language

    def parse(self, file_path: Path):
        source = file_path.read_bytes()
        return self.parser.parse(source)

    # --------------------------------------------------
    # FUNCTIONS
    # --------------------------------------------------

    def extract_functions(self, tree, file_path: Path):
        functions = []

        def visit(node):
            if node.type in (
                "function_declaration",
                "method_definition",
            ):
                name_node = node.child_by_field_name("name")

                if name_node is not None:
                    functions.append(
                        EntityBuilder.build_function(
                            node=name_node,
                            language="typescript",
                            file_path=file_path,
                            function_node=node,
                        )
                    )

            elif node.type == "variable_declarator":
                name_node = node.child_by_field_name("name")
                value_node = node.child_by_field_name("value")

                if (
                    name_node is not None
                    and value_node is not None
                    and value_node.type == "arrow_function"
                ):
                    functions.append(
                        EntityBuilder.build_function(
                            node=name_node,
                            language="typescript",
                            file_path=file_path,
                            function_node=value_node,
                        )
                    )

            for child in node.named_children:
                visit(child)

        visit(tree.root_node)
        return functions

    # --------------------------------------------------
    # CLASSES
    # --------------------------------------------------

    def extract_classes(self, tree, file_path: Path):
        classes = []

        def visit(node):
            if node.type == "class_declaration":
                name_node = node.child_by_field_name("name")

                if name_node is not None:
                    classes.append(
                        EntityBuilder.build_class(
                            node=name_node,
                            language="typescript",
                            file_path=file_path,
                        )
                    )

            for child in node.named_children:
                visit(child)

        visit(tree.root_node)
        return classes

    # --------------------------------------------------
    # IMPORTS
    # --------------------------------------------------

    def extract_imports(self, tree, file_path: Path):
        imports = []

        def add_import(module, symbol=None, alias=None):
            imports.append(
                ImportEntity(
                    id=ImportEntity.generate_id(),
                    module=module,
                    symbol=symbol,
                    alias=alias,
                    is_relative=module.startswith("."),
                    level=0,
                    file_path=str(file_path),
                )
            )

        def visit(node):
            if node.type == "import_statement":
                source = node.child_by_field_name("source")

                if source is not None:
                    module = source.text.decode(
                        "utf-8"
                    ).strip("'\"")

                    import_clause = next(
                        (
                            child
                            for child in node.named_children
                            if child.type == "import_clause"
                        ),
                        None,
                    )

                    if import_clause is None:
                        add_import(module)
                    else:
                        for specifier in import_clause.named_children:

                            # Default import
                            if specifier.type == "identifier":
                                add_import(
                                    module,
                                    symbol="default",
                                    alias=specifier.text.decode("utf-8"),
                                )

                            # Namespace import
                            elif specifier.type == "namespace_import":
                                alias_node = next(
                                    (
                                        child
                                        for child in specifier.named_children
                                        if child.type == "identifier"
                                    ),
                                    None,
                                )

                                if alias_node is not None:
                                    add_import(
                                        module,
                                        symbol="*",
                                        alias=alias_node.text.decode("utf-8"),
                                    )

                            # Named imports
                            elif specifier.type == "named_imports":
                                for item in specifier.named_children:
                                    if item.type != "import_specifier":
                                        continue

                                    name_node = item.child_by_field_name("name")
                                    alias_node = item.child_by_field_name("alias")

                                    if name_node is not None:
                                        add_import(
                                            module,
                                            symbol=name_node.text.decode("utf-8"),
                                            alias=(
                                                alias_node.text.decode("utf-8")
                                                if alias_node is not None
                                                else None
                                            ),
                                        )

            for child in node.named_children:
                visit(child)

        visit(tree.root_node)
        return imports

    # --------------------------------------------------
    # FUNCTION CALLS
    # --------------------------------------------------

    def extract_calls(self, tree, file_path: Path):
        calls = []

        def visit(node, current_function=None):

            if node.type in (
                "function_declaration",
                "method_definition",
            ):
                name_node = node.child_by_field_name("name")

                if name_node is not None:
                    current_function = name_node.text.decode("utf-8")

            elif node.type == "variable_declarator":
                name_node = node.child_by_field_name("name")
                value_node = node.child_by_field_name("value")

                if (
                    name_node is not None
                    and value_node is not None
                    and value_node.type == "arrow_function"
                ):
                    current_function = name_node.text.decode("utf-8")

            elif node.type == "call_expression" and current_function:
                function_node = node.child_by_field_name("function")

                if function_node is not None:
                    calls.append(
                        EntityBuilder.build_call(
                            caller=current_function,
                            callee=function_node.text.decode("utf-8"),
                            file_path=file_path,
                        )
                    )

            for child in node.named_children:
                visit(child, current_function)

        visit(tree.root_node)
        return calls
