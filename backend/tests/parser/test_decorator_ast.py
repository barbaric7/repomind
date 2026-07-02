from pathlib import Path

from app.parsers.python.parser import PythonParser


parser = PythonParser()

tree = parser.parse(
    Path("sample.py")
)


def walk(node, indent=0):

    print(" " * indent + node.type)

    for child in node.named_children:
        walk(child, indent + 2)


walk(tree.root_node)