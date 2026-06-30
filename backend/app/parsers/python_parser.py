from pathlib import Path

from tree_sitter import Parser
from tree_sitter_language_pack import get_language

from app.builders.entity_builder import EntityBuilder
from app.parsers.base_parser import BaseParser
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

        query = QueryLoader.load("python", "imports")

        captures = QueryExecutor.execute(
            self.language,
            tree,
            query,
        )

        imports = []

        for node in captures.get("import.name", []):
            imports.append(
                EntityBuilder.build_import(
                    node=node,
                    file_path=file_path,
                )
            )

        return imports