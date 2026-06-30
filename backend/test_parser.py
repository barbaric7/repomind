from pathlib import Path

from app.parsers.python_parser import PythonParser

parser = PythonParser()

tree = parser.parse(Path("sample.py"))

print(tree.root_node)