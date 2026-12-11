
from pathlib import Path

from tree_sitter import Node

from app.entities.attribute_entity import AttributeEntity
from app.entities.call_entity import CallEntity
from app.entities.class_entity import ClassEntity
from app.entities.function_entity import FunctionEntity
from app.entities.import_entity import ImportEntity
from app.entities.variable_entity import VariableEntity
from app.entities.decorator_entity import DecoratorEntity


ENUM_BASES = {"Enum", "IntEnum", "StrEnum", "IntFlag", "Flag", "enum.Enum"}


def _string_node_text(string_node: Node) -> str | None:
    """Extract the inner text of a Tree-sitter Python string node."""

    contents = [
        child.text.decode("utf-8", errors="replace")
        for child in string_node.children
        if child.type == "string_content"
    ]

    if contents:
        return "".join(contents).strip()

    text = string_node.text.decode("utf-8", errors="replace")

    for quote in ('"""', "'''", '"', "'"):
        start = text.find(quote)

        if start != -1 and text.endswith(quote) and len(text) > 2 * len(quote):
            return text[start + len(quote):-len(quote)].strip()

    return text.strip() or None


def _extract_docstring(body_node: Node | None) -> str | None:
    """Return the docstring of a function or class body, if present."""

    if body_node is None or body_node.named_child_count == 0:
        return None

    first = body_node.named_children[0]

    if first.type == "string":
        return _string_node_text(first)

    if first.type == "expression_statement" and first.named_child_count > 0:
        expr = first.named_children[0]

        if expr.type == "string":
            return _string_node_text(expr)

    return None


def _extract_class_bases(class_node: Node) -> list[str]:
    """Extract JavaScript/TypeScript class inheritance."""

    bases = []

    # Both grammars represent inheritance using class_heritage.
    # JavaScript commonly has a direct identifier child.
    # TypeScript commonly wraps the base in an extends_clause.
    heritage_node = next(
        (
            child
            for child in class_node.named_children
            if child.type == "class_heritage"
        ),
        None,
    )

    if heritage_node is None:
        return bases

    for child in heritage_node.named_children:

        if child.type == "extends_clause":
            value_node = child.child_by_field_name("value")

            if value_node is not None:
                bases.append(
                    value_node.text.decode("utf-8", errors="replace")
                )
            else:
                # Fallback for grammar variants.
                for descendant in child.named_children:
                    if descendant.type in (
                        "identifier",
                        "type_identifier",
                        "member_expression",
                        "nested_type_identifier",
                        "generic_type",
                    ):
                        bases.append(
                            descendant.text.decode("utf-8", errors="replace")
                        )
                        break

        elif child.type in (
            "identifier",
            "type_identifier",
            "member_expression",
            "nested_type_identifier",
        ):
            bases.append(
                child.text.decode("utf-8", errors="replace")
            )

    return bases


class EntityBuilder:

    @staticmethod
    def build_function(
        node: Node,
        language: str,
        file_path: str | Path,
        function_node: Node | None = None,
    ) -> FunctionEntity:

        parameters = []
        class_name = None
        return_type = None

        function_node = function_node or node.parent

        if function_node is not None:

            parameters_node = function_node.child_by_field_name("parameters")

            if parameters_node is not None:
                for child in parameters_node.named_children:

                    if child.type in (
                        "identifier",
                        "shorthand_property_identifier_pattern",
                    ):
                        parameters.append(child.text.decode("utf-8"))

                    elif child.type == "typed_parameter":
                        name_node = child.child_by_field_name("name")

                        if name_node is not None:
                            parameters.append(name_node.text.decode("utf-8"))

                    elif child.type == "required_parameter":
                        pattern = child.child_by_field_name("pattern")

                        if pattern is not None:
                            parameters.append(pattern.text.decode("utf-8"))

            return_node = function_node.child_by_field_name("return_type")

            if return_node is not None:
                return_type = return_node.text.decode("utf-8")

        parent = function_node

        while parent is not None:

            if parent.type in ("class_definition", "class_declaration"):
                class_name_node = parent.child_by_field_name("name")

                if class_name_node is not None:
                    class_name = class_name_node.text.decode("utf-8")

                break

            parent = parent.parent

        docstring = None
        is_async = False

        if function_node is not None:

            if language == "python":
                docstring = _extract_docstring(
                    function_node.child_by_field_name("body")
                )

            first_child = function_node.child(0)

            if first_child is not None and first_child.type == "async":
                is_async = True

        return FunctionEntity(
            id=FunctionEntity.generate_id(),
            name=node.text.decode("utf-8"),
            language=language,
            file_path=str(file_path),
            start_line=node.start_point.row + 1,
            end_line=node.end_point.row + 1,
            parameters=parameters,
            class_name=class_name,
            return_type=return_type,
            docstring=docstring,
            is_async=is_async,
        )

    @staticmethod
    def build_class(
        node: Node,
        language: str,
        file_path: str | Path,
    ) -> ClassEntity:

        bases: list[str] = []
        docstring = None

        # Find the actual class declaration.
        class_node = node

        while class_node is not None and class_node.type not in (
            "class_definition",
            "class_declaration",
        ):
            class_node = class_node.parent

        if class_node is not None:

            if language == "python":
                superclasses = class_node.child_by_field_name("superclasses")

                if superclasses is not None:
                    for child in superclasses.named_children:

                        if child.type in ("identifier", "attribute"):
                            bases.append(
                                child.text.decode("utf-8", errors="replace")
                            )

                docstring = _extract_docstring(
                    class_node.child_by_field_name("body")
                )

            elif language in ("javascript", "typescript"):
                bases = _extract_class_bases(class_node)

        is_enum = any(
            base in ENUM_BASES or base.split(".")[-1] in ENUM_BASES
            for base in bases
        )

        return ClassEntity(
            id=ClassEntity.generate_id(),
            name=node.text.decode("utf-8"),
            language=language,
            file_path=str(file_path),
            start_line=node.start_point.row + 1,
            end_line=node.end_point.row + 1,
            bases=bases,
            docstring=docstring,
            is_enum=is_enum,
        )

    @staticmethod
    def build_attribute(
        name: str,
        class_name: str | None,
        node: Node,
        file_path: str | Path,
    ) -> AttributeEntity:

        return AttributeEntity(
            id=AttributeEntity.generate_id(),
            name=name,
            class_name=class_name,
            file_path=str(file_path),
            start_line=node.start_point.row + 1,
            end_line=node.end_point.row + 1,
        )

    @staticmethod
    def build_import(
        node: Node,
        file_path: str | Path,
        symbol: str | None = None,
    ) -> ImportEntity:

        return ImportEntity(
            id=ImportEntity.generate_id(),
            module=node.text.decode("utf-8"),
            symbol=symbol,
            alias=None,
            is_relative=False,
            level=0,
            file_path=str(file_path),
        )

    @staticmethod
    def build_call(
        caller: str,
        callee: str,
        file_path: str | Path,
    ) -> CallEntity:

        return CallEntity(
            id=CallEntity.generate_id(),
            caller=caller,
            callee=callee,
            file_path=str(file_path),
        )

    @staticmethod
    def build_variable(
        node: Node,
        scope: str,
        file_path: str | Path,
    ) -> VariableEntity:

        return VariableEntity(
            id=VariableEntity.generate_id(),
            name=node.text.decode("utf-8"),
            scope=scope,
            file_path=str(file_path),
            start_line=node.start_point.row + 1,
            end_line=node.end_point.row + 1,
        )

    @staticmethod
    def build_decorator(
        node: Node,
        target: str,
        file_path: str | Path,
    ) -> DecoratorEntity:

        return DecoratorEntity(
            id=DecoratorEntity.generate_id(),
            name=node.text.decode("utf-8"),
            target=target,
            file_path=str(file_path),
            start_line=node.start_point.row + 1,
            end_line=node.end_point.row + 1,
        )
