from pathlib import Path

from tree_sitter import Node

from app.entities.call_entity import CallEntity
from app.entities.class_entity import ClassEntity
from app.entities.function_entity import FunctionEntity
from app.entities.import_entity import ImportEntity
from app.entities.variable_entity import VariableEntity
from app.entities.decorator_entity import DecoratorEntity


class EntityBuilder:

    @staticmethod
    def build_function(
        node: Node,
        language: str,
        file_path: str | Path,
    ) -> FunctionEntity:

        parameters = []
        class_name = None
        return_type = None

        function_node = node.parent

        if function_node is not None:

            parameters_node = function_node.child_by_field_name("parameters")

            if parameters_node is not None:
                for child in parameters_node.named_children:

                    if child.type == "identifier":
                        parameters.append(child.text.decode("utf-8"))

                    elif child.type == "typed_parameter":

                        name_node = child.child_by_field_name("name")

                        if name_node is not None:
                            parameters.append(name_node.text.decode("utf-8"))

            return_node = function_node.child_by_field_name("return_type")

            if return_node is not None:
                return_type = return_node.text.decode("utf-8")

        parent = function_node

        while parent is not None:

            if parent.type == "class_definition":

                class_node = parent.child_by_field_name("name")

                if class_node is not None:
                    class_name = class_node.text.decode("utf-8")

                break

            parent = parent.parent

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
        )

    @staticmethod
    def build_class(
        node: Node,
        language: str,
        file_path: str | Path,
    ) -> ClassEntity:

        return ClassEntity(
            id=ClassEntity.generate_id(),
            name=node.text.decode("utf-8"),
            language=language,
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
    ):

        return DecoratorEntity(
            id=DecoratorEntity.generate_id(),
            name=node.text.decode("utf-8"),
            target=target,
            file_path=str(file_path),
            start_line=node.start_point.row + 1,
            end_line=node.end_point.row + 1,
        )