
from pathlib import Path

from app.parsers.typescript.parser import TypeScriptParser


def test_typescript_parser(tmp_path):
    test_file = tmp_path / "sample.ts"

    test_file.write_text(
        """
        import React from 'react';
        import { useState as state } from 'react';
        import './styles.css';

        function greet(name: string): string {
            return name;
        }

        const add = (a: number, b: number): number => a + b;

        function calculate(a: number, b: number) {
            return add(a, b);
        }

        const processUser = (name: string) => {
            greet(name);
        };

        class Animal {}

        class Dog extends Animal {
            login(username: string, password: string): boolean {
                return true;
            }
        }
        """,
        encoding="utf-8",
    )

    parser = TypeScriptParser()
    tree = parser.parse(test_file)
    print("\n--- TYPESCRIPT CLASS AST ---")

    def print_class_nodes(node):
        if node.type == "class_declaration":
            print(node)

        for child in node.named_children:
            print_class_nodes(child)

    print_class_nodes(tree.root_node)

    functions = parser.extract_functions(tree, test_file)
    classes = parser.extract_classes(tree, test_file)
    imports = parser.extract_imports(tree, test_file)
    calls = parser.extract_calls(tree, test_file)

    function_names = {f.name for f in functions}

    assert {
        "greet",
        "add",
        "calculate",
        "processUser",
        "login",
    }.issubset(function_names)

    add = next(f for f in functions if f.name == "add")
    assert add.parameters == ["a", "b"]

    login = next(f for f in functions if f.name == "login")
    assert login.parameters == ["username", "password"]
    assert login.class_name == "Dog"

    class_names = {c.name for c in classes}
    assert {"Animal", "Dog"}.issubset(class_names)

    dog = next(c for c in classes if c.name == "Dog")
    assert "Animal" in dog.bases

    assert len(imports) == 3

    call_pairs = {
        (call.caller, call.callee)
        for call in calls
    }

    assert ("calculate", "add") in call_pairs
    assert ("processUser", "greet") in call_pairs

    print("All TypeScript parser tests passed!")
