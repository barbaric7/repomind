"""Tests for Phase 2 parser upgrades: inheritance, docstrings,
async, enums, attributes, module docstrings."""

import textwrap

import pytest

from app.parsers.python.parser import PythonParser


@pytest.fixture()
def parser():
    return PythonParser()


def parse_source(parser, tmp_path, source: str):
    file_path = tmp_path / "sample.py"
    file_path.write_text(textwrap.dedent(source), encoding="utf-8")
    tree = parser.parse(file_path)
    return tree, file_path


def test_class_inheritance_bases(parser, tmp_path):
    tree, path = parse_source(
        parser,
        tmp_path,
        """
        class Person:
            pass

        class User(Person):
            pass
        """,
    )

    classes = {c.name: c for c in parser.extract_classes(tree, path)}

    assert classes["Person"].bases == []
    assert classes["User"].bases == ["Person"]


def test_enum_detection(parser, tmp_path):
    tree, path = parse_source(
        parser,
        tmp_path,
        """
        from enum import Enum

        class Color(Enum):
            RED = 1

        class Plain:
            pass
        """,
    )

    classes = {c.name: c for c in parser.extract_classes(tree, path)}

    assert classes["Color"].is_enum is True
    assert classes["Plain"].is_enum is False


def test_function_docstring_and_async(parser, tmp_path):
    tree, path = parse_source(
        parser,
        tmp_path,
        '''
        async def fetch(url):
            """Fetches a URL."""
            return url

        def plain():
            return 1
        ''',
    )

    functions = {f.name: f for f in parser.extract_functions(tree, path)}

    assert functions["fetch"].is_async is True
    assert functions["fetch"].docstring == "Fetches a URL."
    assert functions["plain"].is_async is False
    assert functions["plain"].docstring is None


def test_class_docstring(parser, tmp_path):
    tree, path = parse_source(
        parser,
        tmp_path,
        '''
        class User:
            """A user of the system."""
            pass
        ''',
    )

    classes = parser.extract_classes(tree, path)

    assert classes[0].docstring == "A user of the system."


def test_self_attributes(parser, tmp_path):
    tree, path = parse_source(
        parser,
        tmp_path,
        """
        class User:
            def __init__(self, name):
                self.name = name
                self.age = 0

        User.count = 0
        """,
    )

    attributes = parser.extract_attributes(tree, path)
    names = {(a.class_name, a.name) for a in attributes}

    assert ("User", "name") in names
    assert ("User", "age") in names
    assert ("User", "count") in names


def test_module_docstring(parser, tmp_path):
    tree, _ = parse_source(
        parser,
        tmp_path,
        '''
        """Module level docs."""

        x = 1
        ''',
    )

    assert parser.extract_module_docstring(tree) == "Module level docs."
