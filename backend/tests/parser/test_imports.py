from pathlib import Path

from app.parsers.python_parser import PythonParser

parser = PythonParser()

tree = parser.parse(Path("sample.py"))

imports = parser.extract_imports(
    tree,
    Path("sample.py"),
)

for imp in imports:
    print(imp)