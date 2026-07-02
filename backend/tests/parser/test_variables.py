from pathlib import Path

from app.parsers.python.parser import PythonParser

parser = PythonParser()

tree = parser.parse(
    Path("sample.py")
)

variables = parser.extract_variables(
    tree,
    "sample.py",
)

print("Variables:", len(variables))
print()

for variable in variables:
    print(variable)