"""Tests for Phase 3 graph upgrades: INHERITS + HAS_ATTRIBUTE edges."""

import textwrap

from app.graph.graph_builder import GraphBuilder
from app.parsers.python.parser import PythonParser


def analyze_source(tmp_path, source: str):
    file_path = tmp_path / "mod.py"
    file_path.write_text(textwrap.dedent(source), encoding="utf-8")

    parser = PythonParser()
    tree = parser.parse(file_path)

    return {
        "functions": parser.extract_functions(tree, file_path),
        "classes": parser.extract_classes(tree, file_path),
        "imports": parser.extract_imports(tree, file_path),
        "calls": parser.extract_calls(tree, file_path),
        "variables": parser.extract_variables(tree, file_path),
        "decorators": parser.extract_decorators(tree, file_path),
        "attributes": parser.extract_attributes(tree, file_path),
        "files": [],
    }


def test_inherits_edge(tmp_path):
    analysis = analyze_source(
        tmp_path,
        """
        class Person:
            pass

        class User(Person):
            pass
        """,
    )

    graph = GraphBuilder.build(analysis)
    relations = {e.relation for e in graph.edges}

    assert "INHERITS" in relations

    inherits = [e for e in graph.edges if e.relation == "INHERITS"]
    assert len(inherits) == 1

    child = graph.get_node(inherits[0].source)
    parent = graph.get_node(inherits[0].target)

    assert child.data.name == "User"
    assert parent.data.name == "Person"


def test_has_attribute_edge(tmp_path):
    analysis = analyze_source(
        tmp_path,
        """
        class User:
            def __init__(self):
                self.name = "x"
        """,
    )

    graph = GraphBuilder.build(analysis)

    has_attr = [e for e in graph.edges if e.relation == "HAS_ATTRIBUTE"]
    assert len(has_attr) == 1

    attribute_node = graph.get_node(has_attr[0].target)
    assert attribute_node.type == "Attribute"
    assert attribute_node.data.name == "name"


def test_no_self_inheritance(tmp_path):
    analysis = analyze_source(
        tmp_path,
        """
        class Base:
            pass
        """,
    )

    graph = GraphBuilder.build(analysis)

    assert all(e.relation != "INHERITS" for e in graph.edges)
