"""Tests for repository-level language detection (Phase 1)."""

from app.services.repo_language_service import detect_repository_language


def test_python_repository(tmp_path):
    (tmp_path / "main.py").write_text("x = 1")
    (tmp_path / "util.py").write_text("y = 2")

    info = detect_repository_language(tmp_path)

    assert info["supported"] is True
    assert info["language"] == "Python"
    assert info["breakdown"]["python"] == 2


def test_java_repository_unsupported(tmp_path):
    (tmp_path / "Main.java").write_text("class Main {}")
    (tmp_path / "Util.java").write_text("class Util {}")
    (tmp_path / "setup.py").write_text("x = 1")

    info = detect_repository_language(tmp_path)

    assert info["supported"] is False
    assert info["language"] == "Java"
    assert "coming soon" in info["message"]


def test_go_repository_unsupported(tmp_path):
    (tmp_path / "main.go").write_text("package main")
    (tmp_path / "util.go").write_text("package main")

    info = detect_repository_language(tmp_path)

    assert info["supported"] is False
    assert info["language"] == "Go"
    assert info["message"] == "Go support is coming soon."


def test_rust_repository_unsupported(tmp_path):
    (tmp_path / "main.rs").write_text("fn main() {}")

    info = detect_repository_language(tmp_path)

    assert info["supported"] is False
    assert info["message"] == "Rust support is coming soon."


def test_exotic_language_still_named(tmp_path):
    """Languages we can't parse should still be identified by name."""

    (tmp_path / "app.dart").write_text("void main() {}")

    info = detect_repository_language(tmp_path)

    assert info["supported"] is False
    assert info["language"] == "Dart"
    assert info["message"] == "Dart support is coming soon."


def test_mixed_repo_majority_wins(tmp_path):
    """A repo with more TypeScript than Python is a TypeScript repo."""

    (tmp_path / "a.ts").write_text("let x = 1")
    (tmp_path / "b.ts").write_text("let y = 2")
    (tmp_path / "c.ts").write_text("let z = 3")
    (tmp_path / "script.py").write_text("x = 1")

    info = detect_repository_language(tmp_path)

    assert info["supported"] is False
    assert info["language"] == "TypeScript"
    assert info["breakdown"] == {"typescript": 3, "python": 1}


def test_empty_repository(tmp_path):
    (tmp_path / "README.md").write_text("# hi")

    info = detect_repository_language(tmp_path)

    assert info["supported"] is False
    assert info["language"] is None


def test_ignores_vendored_directories(tmp_path):
    vendor = tmp_path / "node_modules" / "pkg"
    vendor.mkdir(parents=True)
    (vendor / "index.js").write_text("var x = 1")
    (tmp_path / "app.py").write_text("x = 1")

    info = detect_repository_language(tmp_path)

    assert info["language"] == "Python"
