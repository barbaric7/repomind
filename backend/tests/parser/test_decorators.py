from pathlib import Path

from app.parsers.python.parser import PythonParser

parser = PythonParser()

tree = parser.parse(
    Path("sample.py")
)

decorators = parser.extract_decorators(
    tree,
    "sample.py",
)

print("Decorators:", len(decorators))
print()

for decorator in decorators:
    print(decorator)