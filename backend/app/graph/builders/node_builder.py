from pathlib import Path

from app.graph.graph import GraphNode


class NodeBuilder:

    @staticmethod
    def file(file_path: str):

        return GraphNode(
            id=file_path,
            type="File",
            data=Path(file_path).name,
        )

    @staticmethod
    def function(entity):

        return GraphNode(
            id=entity.id,
            type="Function",
            data=entity,
        )

    @staticmethod
    def cls(entity):

        return GraphNode(
            id=entity.id,
            type="Class",
            data=entity,
        )

    @staticmethod
    def attribute(entity):

        return GraphNode(
            id=entity.id,
            type="Attribute",
            data=entity,
        )

    @staticmethod
    def imp(entity):

        return GraphNode(
            id=entity.id,
            type="Import",
            data={
                "module": entity.module,
                "symbol": entity.symbol,
                "alias": entity.alias,
                "relative": entity.is_relative,
                "level": entity.level,
            },
        )
