
from app.services.repository_analyzer import RepositoryAnalyzer


def test_javascript_repository_analysis(tmp_path):
    (tmp_path / "index.js").write_text(
        """
        import React from 'react';

        function greet(name) {
            return name;
        }

        const add = (a, b) => a + b;

        class Animal {}
        class Dog extends Animal {}
        """,
        encoding="utf-8",
    )

    result = RepositoryAnalyzer.analyze_repository(tmp_path)

    assert len(result["files"]) == 1

    function_names = {
        function.name for function in result["functions"]
    }

    assert "greet" in function_names
    assert "add" in function_names

    class_names = {
        cls.name for cls in result["classes"]
    }

    assert "Animal" in class_names
    assert "Dog" in class_names

    dog = next(cls for cls in result["classes"] if cls.name == "Dog")
    assert dog.bases == ["Animal"]

    assert len(result["imports"]) == 1

    print("JavaScript repository analysis passed!")


def test_typescript_repository_analysis(tmp_path):
    (tmp_path / "index.ts").write_text(
        """
        import React from 'react';

        function greet(name: string): string {
            return name;
        }

        const add = (a: number, b: number): number => a + b;

        class Animal {}

        class Dog extends Animal {
            login(username: string, password: string): boolean {
                return true;
            }
        }
        """,
        encoding="utf-8",
    )

    result = RepositoryAnalyzer.analyze_repository(tmp_path)

    assert len(result["files"]) == 1

    function_names = {
        function.name for function in result["functions"]
    }

    assert "greet" in function_names
    assert "add" in function_names
    assert "login" in function_names

    class_names = {
        cls.name for cls in result["classes"]
    }

    assert "Animal" in class_names
    assert "Dog" in class_names

    dog = next(cls for cls in result["classes"] if cls.name == "Dog")
    assert dog.bases == ["Animal"]

    assert len(result["imports"]) == 1

    print("TypeScript repository analysis passed!")
