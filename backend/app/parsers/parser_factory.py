from pathlib import Path

from app.services.language_service import detect_language

from app.parsers.python_parser import PythonParser
from app.parsers.javascript_parser import JavaScriptParser
from app.parsers.typescript_parser import TypeScriptParser
from app.parsers.java_parser import JavaParser
from app.parsers.cpp_parser import CppParser


class ParserFactory:

    @staticmethod
    def get_parser(file_path: Path):

        language = detect_language(file_path)

        parsers = {
            "python": PythonParser,
            "javascript": JavaScriptParser,
            "typescript": TypeScriptParser,
            "java": JavaParser,
            "cpp": CppParser,
        }

        parser = parsers.get(language)

        if parser is None:
            return None

        return parser()