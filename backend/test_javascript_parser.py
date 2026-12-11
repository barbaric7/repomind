
from pathlib import Path

from app.parsers.javascript.parser import JavaScriptParser


def test_javascript_parser():
    parser = JavaScriptParser()

    test_file = Path("test_sample.js")

    test_file.write_text(
        """
import React from 'react';
import { useState as state, useEffect } from 'react';
import './styles.css';

function greet(name) {
    return 'Hello ' + name;
}

const sayHello = (name) => {
    return `Hello ${name}`;
};

const add = (a, b) => a + b;

function calculate(a, b) {
    return add(a, b);
}

const processUser = (name) => {
    greet(name);
};

class UserService {
    login(username, password) {}
}

class Animal {}

class Dog extends Animal {}
""",
        encoding="utf-8",
    )

    try:
        tree = parser.parse(test_file)

        # Extract entities
        functions = parser.extract_functions(tree, test_file)
        classes = parser.extract_classes(tree, test_file)
        imports = parser.extract_imports(tree, test_file)
        calls = parser.extract_calls(tree, test_file)

        # Function extraction
        print("\nFunctions:")

        for function in functions:
            print(
                function.name,
                "Parameters:", function.parameters,
                "Class:", function.class_name,
            )

        assert any(f.name == "greet" for f in functions)
        assert any(f.name == "login" for f in functions)
        assert any(f.name == "sayHello" for f in functions)
        assert any(f.name == "add" for f in functions)
        assert any(f.name == "calculate" for f in functions)
        assert any(f.name == "processUser" for f in functions)

        # Function parameters and class association
        login = next(f for f in functions if f.name == "login")

        assert login.parameters == ["username", "password"]
        assert login.class_name == "UserService"

        say_hello = next(f for f in functions if f.name == "sayHello")
        add = next(f for f in functions if f.name == "add")

        assert say_hello.parameters == ["name"]
        assert add.parameters == ["a", "b"]

        # Class extraction
        print("\nClasses:", [c.name for c in classes])

        assert any(c.name == "UserService" for c in classes)
        assert any(c.name == "Animal" for c in classes)
        assert any(c.name == "Dog" for c in classes)

        # Inheritance
        dog = next(c for c in classes if c.name == "Dog")

        print("Dog inherits from:", dog.bases)

        assert dog.bases == ["Animal"]

        # Import extraction
        print("\nImports:")

        for item in imports:
            print(
                "Module:", item.module,
                "Symbol:", item.symbol,
                "Alias:", item.alias,
            )

        assert any(i.module == "react" for i in imports)
        assert any(i.module == "./styles.css" for i in imports)

        assert any(
            i.module == "react" and i.symbol == "useState"
            and i.alias == "state"
            for i in imports
        )

        assert any(
            i.module == "react" and i.symbol == "useEffect"
            for i in imports
        )

        # Function-call extraction
        print("\nFunction Calls:")

        for call in calls:
            print(f"{call.caller} -> {call.callee}")

        assert any(
            c.caller == "calculate" and c.callee == "add"
            for c in calls
        )

        assert any(
            c.caller == "processUser" and c.callee == "greet"
            for c in calls
        )

        print("\nAll JavaScript parser tests passed!")

    finally:
        test_file.unlink(missing_ok=True)
