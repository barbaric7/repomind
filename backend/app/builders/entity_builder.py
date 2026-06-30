from pathlib import Path

from tree_sitter import Node

from app.entities.class_entity import ClassEntity
from app.entities.function_entity import FunctionEntity
from app.entities.import_entity import ImportEntity


class EntityBuilder:

    @staticmethod
    def build_function(
        node: Node,
        language: str,
        file_path: str | Path,
    ) -> FunctionEntity:

        return FunctionEntity(
            id=FunctionEntity.generate_id(),
            name=node.text.decode("utf-8"),
            language=language,
            file_path=str(file_path),
            start_line=node.start_point.row + 1,
            end_line=node.end_point.row + 1,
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
    ) -> ImportEntity:

        return ImportEntity(
            id=ImportEntity.generate_id(),
            module=node.text.decode("utf-8"),
            alias=None,
            file_path=str(file_path),
        )