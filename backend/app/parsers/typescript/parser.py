from pathlib import Path

from app.parsers.base.base_parser import BaseParser

class TypeScriptParser(BaseParser):

    def parse(self, file_path: Path):
        pass

    def extract_functions(self, tree):
        pass

    def extract_classes(self, tree):
        pass

    def extract_imports(self, tree):
        pass