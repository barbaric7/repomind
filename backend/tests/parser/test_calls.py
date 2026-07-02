from pathlib import Path

from app.parsers.python.parser import PythonParser

parser = PythonParser()

tree = parser.parse(Path("sample.py"))

calls = parser.extract_calls(
    tree,
    Path("sample.py"),
)

for call in calls:
    print(f"{call.caller} -> {call.callee}")